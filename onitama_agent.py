import json
import logging
import re

import requests

from constants import CARD_DATABASE
from utility import config

# Point this to the port your Go TUI / llamafile is listening on
LOCAL_API_URL = config["api"]["url"]  # e.g., "http://

def get_local_agent_move(board_text: str, legal_moves: list, cards_in_play: list, color: str = "red", verbose: bool = False) -> dict:
    """
    Sends the board state and legal moves to the local Qwen model
    and parses its decision.
    """
    if not legal_moves:
        return None

    # 1. Format the legal moves list into a clean text block for the LLM
    formatted_moves = ""
    for idx, move in enumerate(legal_moves):
        # Assuming your move dict has keys: 'piece', 'from', 'to', 'card'
        formatted_moves += (
            f"ID {idx}: Move {move['piece']} from {move['from']} "
            f"to {move['to']} using the {move['card']} card.\n"
        )

    card_rules = get_card_cheat_sheet(cards_in_play)

    # 2. Define the System Prompt optimized for a local 3B model
    system_prompt = f"""You are a Grandmaster AI playing the board game Onitama. You are playing as the {color.upper()} player, therefore you may only move {color.upper()} pieces and can capture the opponent's pieces.
On your turn, you may move a signle piece of your color according to the movement rules of only one of your two cards. After you move, the card you used will be given to your opponent, and you will receive the neutral table card in exchange.
Your goal is to win using one of the two standard Win Conditions:
1. **Way of the Stone**: Capture the opponent's Master piece ('RM' if you are Blue, 'BM' if you are Red).
2. **Way of the Stream**: Move your own Master piece to the opponent's starting temple arch (col 2 of their home row).

### Tactical Heuristics to follow:
- **Priority 1 (Instawin):** If any legal move immediately captures the opponent's Master or lands your Master on their temple arch, you MUST choose it.
- **Priority 2 (Self-Preservation):** Avoid moves that leave your Master open to immediate capture on the opponent's next turn.
- **Priority 3 (Card Denial):** Remember that the card you use will be given to the opponent in 1 turn. Avoid giving them powerful cards (like Tiger or Dragon) if they are in a position to use them maliciously.
- **Priority 4 (Positioning):** Protect your home temple arch from oncoming enemy Masters.

You will receive the current board state and a list of validated legal moves.
Analyze the threats, the cards you have, your opponent has and on the table, choose the best move, and respond ONLY in this JSON format:
{{
  "reasoning": "A concise, 1-sentence tactical justification explaining how this move blocks a threat, sets up a win, or secures positional advantage.",
  "move_id": <int>
}}
"""

    # 3. Assemble the user prompt
    user_prompt = f"""Current Onitama Board State:
{board_text}

{card_rules}

Here are your legally valid moves for this turn:
{formatted_moves}

Analyze the options and select the best 'move_id'. Respond ONLY with the raw JSON object.
"""

    # 4. Query your local llamafile server
    payload = {
        "model": config["api"]["model_name"], # The name doesn't strictly matter for local llamafiles, but good practice
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": config["api"]["temperature"],  # Keep the model's choices highly logical and stable
        "max_tokens": 300
    }

    try:
        response = requests.post(LOCAL_API_URL, json=payload, timeout=config["api"]["timeout"])
        response.raise_for_status()
        result = response.json()
        raw_content = result['choices'][0]['message']['content'].strip()

        cleaned_content = parse_llm_json(raw_content)

        if verbose:
            logging.debug("\n--- [VERBOSE] RAW LLM OUTPUT START ---")
            logging.debug(raw_content)
            logging.debug("--- [VERBOSE] RAW LLM OUTPUT END ---\n")
            
        # Clean potential markdown fences (like ```json ... ```) if the model adds them
        if cleaned_content.startswith("```"):
            lines = cleaned_content.split("\n")
            # Remove the first line (```json) and the last line (```)
            cleaned_content = "\n".join(lines[1:-1]) if lines[-1].startswith("```") else "\n".join(lines[1:])
            cleaned_content = cleaned_content.strip()

        # 5. Parse the JSON response
        data = json.loads(cleaned_content)
        chosen_id = int(data.get("move_id"))
        reasoning = data.get("reasoning", "No reasoning provided.")

        # 6. Safety validation: Did the LLM pick an ID that actually exists?
        if 0 <= chosen_id < len(legal_moves):
            chosen_move = legal_moves[chosen_id]
            reason_response = f"🤖 Agent's Tactical Thought: {reasoning}"
            # print(f"🤖 Agent's Tactical Thought: {reasoning}")
            # return legal_moves[chosen_id]
        else:
            chosen_move = legal_moves[0]
            reason_response = f"⚠️ Agent chose an out-of-bounds move ID ({chosen_id}). Falling back to the first legal move."
            # print(f"⚠️ Agent chose an out-of-bounds move ID ({chosen_id}). Falling back to ID 0.")
            # return legal_moves[0]
        return {
            "chosen_move": chosen_move,
            "move_id": chosen_id,
            "reasoning": reason_response,
            "raw_llm_output": raw_content
        }

    except requests.exceptions.RequestException as e:
        # print(f"❌ Failed to connect to local LLM server: {e}")
        # print("Falling back to first legal move.")
        # return legal_moves[0]
        chosen_move = legal_moves[0]
        reason_response = f"❌ Failed to connect to local LLM server: {e}. Falling back to the first legal move."
        return {
            "chosen_move": chosen_move,
            "move_id": 0,
            "reasoning": reason_response,
            "raw_llm_output": None  
        }
        
    except (json.JSONDecodeError, ValueError) as e:
        # print(f"⚠️ Failed to parse LLM response. Raw output was:\n{raw_content}")
        # print("Falling back to first legal move.")
        # return legal_moves[0]
        chosen_move = legal_moves[0]
        reason_response = f"⚠️ Failed to parse LLM response. Error: {e}. Falling back to the first legal move."
        return {
            "chosen_move": chosen_move,
            "move_id": 0,
            "reasoning": reason_response,
            "raw_llm_output": raw_content
        }

def get_card_cheat_sheet(cards_in_play: list) -> str:
    """
    Generates a clean text cheat sheet explaining only the cards currently on the table.
    """
    sheet = ["### Movement Dictionary for Active Cards:"]
    for card in cards_in_play:
        card_data = CARD_DATABASE.get(card)
        if card_data:
            desc = card_data.get("description", "Standard movement card.")
            sheet.append(f"- {card}: {desc}")
        else:
            sheet.append(f"- {card}: Standard movement card.")
            
    return "\n".join(sheet)

def parse_llm_json(raw_response_text: str) -> dict:
    """Strips <think> tags and extracts valid JSON payload."""
    # 1. Remove anything inside <think>...</think> tags (including multiline)
    cleaned_text = re.sub(r'<think>.*?</think>', '', raw_response_text, flags=re.DOTALL).strip()
    
    # 2. Extract the JSON block (in case there's markdown code fencing like ```json ... ```)
    json_match = re.search(r'\{.*\}', cleaned_text, flags=re.DOTALL)
    if json_match:
        cleaned_text = json_match.group(0)

    # 3. Parse and return
    return json.loads(cleaned_text)