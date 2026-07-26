import random

from constants import (
    BLUE_THRONE,
    CARD_DATABASE,
    COLOR_BLUE_BOLD,
    COLOR_MUTED,
    COLOR_RED_BOLD,
    COLOR_RESET,
    EMPTY,
    RED_THRONE,
)


class OnitamaGame:
    def __init__(self):
        '''
        Piece representation: 
        'RM' = Red Master, 'RS' = Red Student
        'BM' = Blue Master, 'BS' = Blue Student
        ' .' = Empty Space
        '''

        # 1. Set up the initial board state with pieces in their starting positions
        self.board = [
            ['RS', 'RS', 'RM', 'RS', 'RS'],
            [EMPTY,  EMPTY,  EMPTY,  EMPTY,  EMPTY],
            [EMPTY,  EMPTY,  EMPTY,  EMPTY,  EMPTY],
            [EMPTY,  EMPTY,  EMPTY,  EMPTY,  EMPTY],
            ['BS', 'BS', 'BM', 'BS', 'BS']
        ]

        # 2. Select 5 random cards from the database
        all_card_names = list(CARD_DATABASE.keys())
        chosen_cards = random.sample(all_card_names, 5)


        # 3. Assign 2 cards to each player, and 1 to the table
        self.blue_cards = [chosen_cards[0], chosen_cards[1]]
        self.red_cards = [chosen_cards[2], chosen_cards[3]]
        self.table_card = chosen_cards[4]  # The 5th card in the middle

        # 4. Starting player is determined by the color stamp of the table card
        self.turn = CARD_DATABASE[self.table_card]["color"]

        # Dynamic intro message to verify the setup works
        print("==============================")
        print("       GAME INITIALIZED       ")
        print("==============================")
        print(f"Blue Cards: {self.blue_cards}")
        print(f"Red Cards:  {self.red_cards}")
        print(f"Table Card: {self.table_card} (Starts: {self.turn.upper()})")
        print("==============================\n")

        self.winner = None

    def display_board(self):
        """Prints a human-readable text-based snapshot of the board state."""
        print("    0   1   2   3   4 ")
        print("  " + "---" * 7)
        for r_id, row in enumerate(self.board):
            row_str = str(r_id) + ' |'
            for cell in row:
                colored_cell = self.get_colored_piece(cell)
                row_str += colored_cell + " |"
            print(row_str)
        print("  " + "---" * 7)
        print(f"Blue Hand: {self.blue_cards} | Red Hand: {self.red_cards}")
        print(f"Side Card (Neutral): {self.table_card} | Turn: {self.turn.upper()}\n")

    def get_legal_moves(self, player):
        """
        Calculates all legal moves for 'blue' or 'red'.
        Returns a list of dicts representing valid moves.
        """
        legal_moves = []
        hand = self.blue_cards if player == 'blue' else self.red_cards
        # Define who we are looking for
        prefix = 'B' if player == 'blue' else 'R'
        # Multiplier to invert movement offsets for Red (since they face down)
        direction = -1 if player == 'blue' else 1
        counter = 1
        for r in range(5):
            for c in range(5):
                piece = self.board[r][c]
                if piece.startswith(prefix):
                    for card in hand:
                        offsets = CARD_DATABASE[card]["offsets"]
                        for dr, dc in offsets:
                            target_r = r + (direction * dr)
                            target_c = c + (direction * dc)

                            # Check boundaries
                            if 0 <= target_r <= 4 and 0 <= target_c <= 4:
                                target_piece = self.board[target_r][target_c]
                                if not target_piece.startswith(prefix):
                                    legal_moves.append({
                                        "id" : counter,
                                        "card" : card,
                                        "from" : (r, c),
                                        "to" : (target_r, target_c),
                                        "piece" :   piece
                                    })
                                    counter += 1
                                    
        return legal_moves
    
    def make_move(self, move):
        """
        Executes a valid move on the board state, shifts the card cycle,
        checks for win conditions, and swaps active turns.
        """
        r_from, c_from = move["from"]
        r_to, c_to = move["to"]
        card_used = move["card"]
        piece = move["piece"]
        target_piece = self.board[r_to][c_to]

        self.board[r_from][c_from] = EMPTY
        self.board[r_to][c_to] = piece

        if target_piece == "BM":
            self.winner = 'red'
        elif target_piece == "RM":
            self.winner = 'blue'
        
        if piece == "RM" and move["to"] == BLUE_THRONE:
            self.winner = 'red'
        elif piece == "BM" and move["to"] == RED_THRONE:
            self.winner = 'blue'

        if self.turn == 'blue':
            self.blue_cards.remove(card_used)
            self.blue_cards.append(self.table_card)
            self.turn = 'red'
        else:
            self.red_cards.remove(card_used)
            self.red_cards.append(self.table_card)
            self.turn = 'blue'
        self.table_card = card_used

    def get_text_representation(self) -> str:
        """Returns a clean text/markdown representation of the board state for the LLM."""
        lines = []
        lines.append("Board State (5x5 Grid):")
        for r_idx, row in enumerate(self.board):
            # Format rows like: "| RS | .  | RM | .  | RS |"
            row_str = " | ".join(f"{piece:2}" for piece in row)
            lines.append(f"Row {r_idx}: | {row_str} |")
        
        # Add active hands and cards to the context
        lines.append(f"\nBlue Hand (Active): {self.blue_cards}")
        lines.append(f"Red Hand: {self.red_cards}")
        lines.append(f"Side Card (Neutral): {self.table_card}")
        lines.append(f"Current Active Turn: {self.turn.upper()}")
        
        return "\n".join(lines)

    def get_colored_piece(self,piece: str) -> str:
        """Wraps the pieces in color tags depending on their team."""
        if not piece or piece == "." or piece == " .":
            return f"{COLOR_MUTED}{EMPTY}{COLOR_RESET}"
            
        if piece.startswith("R"):  # Red Pieces: RS, RM
            return f"{COLOR_RED_BOLD}{piece}{COLOR_RESET}"
        elif piece.startswith("B"):  # Blue Pieces: BS, BM
            return f"{COLOR_BLUE_BOLD}{piece}{COLOR_RESET}"
            
        return piece

    def render_card_grid_visual(card_name: str) -> str:
        """
        Generates a 5x5 visual ASCII matrix showing where a piece can move.
        'X' represents target squares, 'O' is the starting position in the center.
        """
        card_data = CARD_DATABASE.get(card_name)
        if not card_data:
            return "Unknown Card"

        offsets = card_data["offsets"]
        
        # Initialize a 5x5 empty grid
        grid = [["·" for _ in range(5)] for _ in range(5)]
        center_r, center_c = 2, 2
        grid[center_r][center_c] = f"{COLOR_YELLOW}O{COLOR_RESET}"  # The active piece

        # Apply the offsets (offsets are stored from Blue's perspective)
        for r_offset, c_offset in offsets:
            target_r = center_r + r_offset
            target_c = center_c + c_offset
            if 0 <= target_r < 5 and 0 <= target_c < 5:
                grid[target_r][target_c] = f"{COLOR_GREEN}X{COLOR_RESET}"

        # Format the grid into a string with spacing
        lines = []
        lines.append(f"  --- {card_name.upper()} ---")
        for row in grid:
            lines.append("   " + " ".join(row))
        lines.append("  -----------------")
        return "\n".join(lines)

if __name__ == "__main__":
    game = OnitamaGame()
    game.display_board()
    moves = game.get_legal_moves('blue')

    print(f"Moves for blue: {moves} ")

    print("Make move: 1")
    game.make_move(moves[0])

    print("Move made")
    game.display_board()