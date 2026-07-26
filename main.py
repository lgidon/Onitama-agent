# main.py
import argparse
import logging
import time

from constants import CONTROLLERS, DEFAULT_MODE
from onitama_agent import get_local_agent_move
from onitama_game import OnitamaGame
from utility import setup_logger


def human_move(color:str, legal_moves: list[str]) -> str:
    print(f"--- YOUR TURN ({color.upper()}) ---")
    for idx, m in enumerate(legal_moves):
        print(f"ID {idx}: Move {m['piece']} from {m['from']} to {m['to']} using {m['card']}")
    choice = int(input("\nEnter chosen ID: "))
    chosen_move = legal_moves[choice]
    return chosen_move

def ai_move(color:str, legal_moves: list[str], game:OnitamaGame) -> str:
    # AI player
    print(f"🤖 Agent ({color.upper()}) is thinking...")
    board_text = game.get_text_representation()
    
    # Call the agent module
    ai_result = get_local_agent_move(board_text, legal_moves, game.red_cards+game.blue_cards+[game.table_card], color,True)
    
    print("\n--- 🤖 AI Agent Reasoning ---")
    print(ai_result["reasoning"])
    print(f"Selected Move ID {ai_result['move_id']}: {ai_result['chosen_move']['piece']} -> {ai_result['chosen_move']['to']}")
    print("-----------------------------\n") 
    chosen_move = ai_result["chosen_move"]   
    return chosen_move

def main():
    logging.info("Game started via CLI environment.")  # noqa: LOG015
    # 1. Parse command-line argument (e.g., `python main.py --mode aivai`)
    parser = argparse.ArgumentParser(description="Onitama Terminal Game")
    parser.add_argument(
        "--mode", 
        choices=CONTROLLERS.keys(), 
        default=DEFAULT_MODE,
        help="Choose game mode: pvai (Player vs AI), pvp (Hotseat), aivai (AI vs AI)"
    )
    args = parser.parse_args()
    
    # 2. Assign controllers based on chosen mode
    controllers = CONTROLLERS[args.mode]
    print(f"🎮 Starting game mode: {args.mode.upper()} (Red: {controllers['red']}, Blue: {controllers['blue']})\n")




    game = OnitamaGame()
    
    while game.winner is None:
        game.display_board()
        legal_moves = game.get_legal_moves(game.turn)
        
        if not legal_moves:
            break

        if controllers[game.turn] == "ai":
            chosen_move = ai_move(game.turn, legal_moves, game)
            time.sleep(1.5)
        else:
            chosen_move = human_move(game.turn, legal_moves)
 
        game.make_move(chosen_move)
        
    print(f"Game Over! Winner: {game.winner}")

if __name__ == "__main__":
    setup_logger()  # Starts the log engine
    main()