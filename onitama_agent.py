import json
import requests

# Point this to the port your Go TUI / llamafile is listening on
LOCAL_API_URL = "http://127.0.0.1:8080/v1/chat/completions"

def get_local_agent_move(board_text: str, legal_moves: list) -> dict:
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

    # 2. Define the System Prompt optimized for a local 3B model
    system_prompt = """You are an elite Onitama grandmaster.
Analyze the current board state and choose the absolute best move from the list of legal moves.

You MUST respond strictly with a single JSON block containing two keys:
{
  "reasoning": "A concise, 1-sentence strategic explanation of your tactical choice.",
  "move_id": <the integer ID of your chosen move>
}

Do not include any conversational filler, intro, or markdown fences outside the JSON.
"""

    # 3. Assemble the user prompt
    user_prompt = f"""Current Onitama Board State:
{board_text}

Here are your legally valid moves for this turn:
{formatted_moves}

Analyze the options and select the best 'move_id'. Respond ONLY with the raw JSON object.
"""

    # 4. Query your local llamafile server
    payload = {
        "model": "qwen2.5-coder-3b-instruct", # The name doesn't strictly matter for local llamafiles, but good practice
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.1,  # Keep the model's choices highly logical and stable
        "max_tokens": 300
    }

    try:
        response = requests.post(LOCAL_API_URL, json=payload, timeout=10)
        response.raise_for_status()
        result = response.json()
        raw_content = result['choices'][0]['message']['content'].strip()
        
        # Clean potential markdown fences (like ```json ... ```) if the model adds them
        if raw_content.startswith("```"):
            lines = raw_content.split("\n")
            # Remove the first line (```json) and the last line (```)
            raw_content = "\n".join(lines[1:-1]) if lines[-1].startswith("```") else "\n".join(lines[1:])
            raw_content = raw_content.strip()

        # 5. Parse the JSON response
        data = json.loads(raw_content)
        chosen_id = int(data.get("move_id"))
        reasoning = data.get("reasoning", "No reasoning provided.")

        # 6. Safety validation: Did the LLM pick an ID that actually exists?
        if 0 <= chosen_id < len(legal_moves):
            print(f"🤖 Agent's Tactical Thought: {reasoning}")
            return legal_moves[chosen_id]
        else:
            print(f"⚠️ Agent chose an out-of-bounds move ID ({chosen_id}). Falling back to ID 0.")
            return legal_moves[0]

    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to connect to local LLM server: {e}")
        print("Falling back to first legal move.")
        return legal_moves[0]
        
    except (json.JSONDecodeError, ValueError) as e:
        print(f"⚠️ Failed to parse LLM response. Raw output was:\n{raw_content}")
        print("Falling back to first legal move.")
        return legal_moves[0]