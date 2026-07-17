# main.py
from onitama_game import OnitamaGame
from onitama_agent import get_local_agent_move

from utility import setup_logger
import logging

def play_game():
    game = OnitamaGame()
    
    while game.winner is None:
        game.display_board()
        legal_moves = game.get_legal_moves(game.turn)
        
        if not legal_moves:
            break
            
        if game.turn == 'blue':
            print("--- YOUR TURN (BLUE) ---")
            for idx, m in enumerate(legal_moves):
                print(f"ID {idx}: Move {m['piece']} from {m['from']} to {m['to']} using {m['card']}")
            choice = int(input("\nEnter chosen ID: "))
            chosen_move = legal_moves[choice]
        else:
            # AI player
            print("🤖 Agent (Red) is thinking...")
            board_text = game.get_text_representation()
            
            # Call the agent module
            ai_result = get_local_agent_move(board_text, legal_moves, game.red_cards+game.blue_cards+[game.table_card], True)
            
            print("\n--- 🤖 AI Agent Reasoning ---")
            print(ai_result["reasoning"])
            print(f"Selected Move ID {ai_result['move_id']}: {ai_result['chosen_move']['piece']} -> {ai_result['chosen_move']['to']}")
            print("-----------------------------\n") 
            chosen_move = ai_result["chosen_move"]   
        game.make_move(chosen_move)
        
    print(f"Game Over! Winner: {game.winner}")

if __name__ == "__main__":
    setup_logger()  # Starts the log engine
    logging.info("Game started via CLI environment.")
    play_game()