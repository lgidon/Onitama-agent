# main_tui.py
import asyncio
from concurrent.futures import ThreadPoolExecutor

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Static, RichLog, Button

# Import your existing modules
from onitama_game import OnitamaGame
from onitama_agent import get_local_agent_move
from constants import CARD_DATABASE

# We use an executor to run synchronous requests (like HTTP calls to LLMs) 
# in the background without blocking the main TUI thread.
executor = ThreadPoolExecutor(max_workers=1)

# Text-based color styling configurations for the widgets
STYLE_RED = "bold red"
STYLE_BLUE = "bold blue"
STYLE_YELLOW = "bold yellow"
STYLE_MUTED = "dim gray"

class OnitamaTUI(App):
    """A beautiful, interactive, cross-platform TUI for Onitama."""
    
    TITLE = "Onitama: Tactical Grid Arena"
    SUB_TITLE = "Local LLM Integration Edition"
    
    # CSS Grid layout styling defined directly inside Python
    CSS = """
    Screen {
        layout: grid;
        grid-size: 2 1;
        grid-columns: 32 cells 1fr;
        background: #111;
    }

    #left-pane {
        width: 100%;
        height: 100%;
        border-right: tall gray;
        background: #181818;
        padding: 1;
    }

    #right-pane {
        width: 100%;
        height: 100%;
        padding: 1;
        layout: grid;
        grid-size: 1 3;
        grid-rows: 2fr 1fr 1fr;
    }

    #card-section {
        background: #1e1e1e;
        border: rounded $primary;
        padding: 1;
        margin-bottom: 1;
    }

    #move-panel {
        background: #222;
        border: double yellow;
        padding: 1;
        margin-bottom: 1;
    }

    #game-log {
        background: #0d0d0d;
        border: solid gray;
        padding: 0 1;
    }

    Button {
        width: 100%;
        margin-top: 1;
    }
    """

    # Binds hotkeys for easy interactions
    BINDINGS = [
        ("q", "quit", "Quit Game"),
        ("r", "restart", "Restart Game"),
    ]

    def on_mount(self) -> None:
        """Called when the TUI app starts up."""
        self.game = OnitamaGame()
        self.log_message("Welcome to [bold yellow]Onitama[/]!")
        self.log_message(f"Active cards: [red]{self.game.red_cards}[/] vs [blue]{self.game.blue_cards}[/]")
        self.log_message(f"Starting player is: [yellow]{self.game.turn.upper()}[/] (determined by {self.game.table_card})")
        
        self.update_ui()
        
        # If the local LLM is assigned Red and starts first, kick off its turn!
        if self.game.turn == "red":
            self.run_worker(self.trigger_ai_turn())

    def compose(self) -> ComposeResult:
        """Composes the visual widgets into their designated structural lanes."""
        yield Header()
        
        # Left Panel: Dedicated exclusively to the Game Board
        with Container(id="left-pane"):
            yield Static(id="game-board-widget")
            
        # Right Panel: Splits cards, interactive move prompts, and execution history
        with Container(id="right-pane"):
            with Vertical(id="card-section"):
                yield Static(id="cards-widget")
            with Vertical(id="move-panel"):
                yield Static(id="moves-list-widget")
                yield Button("Pass Turn to AI", id="ai-trigger-btn", variant="primary")
            with Vertical(id="game-log"):
                yield RichLog(max_lines=200, highlight=True, id="log-view")
                
        yield Footer()

    def log_message(self, text: str) -> None:
        """Writes clean rich-text messages into the scrolling log widget."""
        log_view = self.query_one("#log-view", RichLog)
        log_view.write(text)

    def get_styled_board(self) -> str:
        """Translates the backend matrix into a beautifully styled TUI display string."""
        board_str = []
        board_str.append("[bold gray]      0   1   2   3   4[/]")
        board_str.append("    +---+---+---+---+---+")
        for r_idx, row in enumerate(self.game.board):
            row_cells = []
            for col_idx, piece in enumerate(row):
                if piece == "." or piece == " .":
                    # Display the temple arches uniquely
                    if (r_idx, col_idx) in [(0, 2), (4, 2)]:
                        row_cells.append("[bold yellow]Ω[/]")
                    else:
                        row_cells.append("[gray].[/]")
                elif piece.startswith("R"):
                    row_cells.append(f"[{STYLE_RED}]{piece}[/]")
                elif piece.startswith("B"):
                    row_cells.append(f"[{STYLE_BLUE}]{piece}[/]")
                else:
                    row_cells.append(piece)
            
            middle_section = " | ".join(row_cells)
            board_str.append(f"  {r_idx} | {middle_section} |")
            board_str.append("    +---+---+---+---+---+")
        return "\n".join(board_str)

    def get_styled_cards(self) -> str:
        """Renders layout grids showing card movement abilities."""
        lines = []
        lines.append("[bold yellow]=== ACTIVE GAME DECK ===[/]\n")
        
        def render_card_row(card_name, owner_label):
            card_data = CARD_DATABASE.get(card_name)
            offsets = card_data["offsets"] if card_data else []
            desc = card_data["description"] if card_data else "No description available."
            
            # Formulate 5x5 subgrid representation
            grid = [["·" for _ in range(5)] for _ in range(5)]
            grid[2][2] = "[yellow]O[/]"
            for r_offset, c_offset in offsets:
                tr, tc = 2 + r_offset, 2 + c_offset
                if 0 <= tr < 5 and 0 <= tc < 5:
                    grid[tr][tc] = "[green]X[/]"
            
            # Stringify subgrid
            grid_lines = [" ".join(row) for row in grid]
            
            # Append card info to output
            lines.append(f"[{STYLE_YELLOW}]{card_name.upper()}[/] ({owner_label})")
            lines.append(f"[italic gray]'{desc}'[/]")
            for g_line in grid_lines:
                lines.append(f"  {g_line}")
            lines.append("")

        render_card_row(self.game.table_card, "ON TABLE")
        render_card_row(self.game.red_cards[0], "RED 1")
        render_card_row(self.game.red_cards[1], "RED 2")
        render_card_row(self.game.blue_cards[0], "BLUE 1")
        render_card_row(self.game.blue_cards[1], "BLUE 2")
        
        return "\n".join(lines)

    def update_ui(self) -> None:
        """Pushes current game data to the static GUI panels."""
        self.query_one("#game-board-widget", Static).update(self.get_styled_board())
        self.query_one("#cards-widget", Static).update(self.get_styled_cards())
        
        # Display current interactive control status
        moves_widget = self.query_one("#moves-list-widget", Static)
        btn = self.query_one("#ai-trigger-btn", Button)
        
        if self.game.winner:
            moves_widget.update(f"[bold green]🏆 GAME OVER! Winner: {self.game.winner.upper()}![/]")
            btn.visible = False
            return

        if self.game.turn == "blue":
            moves_widget.update("[bold blue]🔵 Your Turn! (Select your moves in standard console / GUI controls)[/]")
            btn.label = "Calculate Player Move"
            btn.disabled = False
        else:
            moves_widget.update("[bold red]🔴 AI is thinking or waiting...[/]")
            btn.label = "Trigger AI Agent Turn"
            btn.disabled = False

    async def trigger_ai_turn(self) -> None:
        """Asynchronously triggers the LLM Agent's move choice in the background."""
        btn = self.query_one("#ai-trigger-btn", Button)
        btn.disabled = True
        
        self.log_message("🤖 [red]AI Agent[/] is thinking (fetching moves via background thread)...")
        
        # Get board state data
        board_text = self.game.get_text_representation()
        legal_moves = self.game.get_legal_moves("red") # Adjust parameters to match your engine signature
        active_cards = self.game.blue_cards + self.game.red_cards + [self.game.table_card]
        
        if not legal_moves:
            self.log_message("⚠️ No legal moves for Red! Skipping.")
            self.game.turn = "blue"
            self.update_ui()
            return

        # Run the API HTTP request in an asynchronous threadpool so the TUI stays 100% responsive
        loop = asyncio.get_running_loop()
        try:
            chosen_response = await loop.run_in_executor(
                executor, 
                get_local_agent_move, 
                board_text, 
                legal_moves, 
                active_cards
            )
            
            if chosen_response and "move_id" in chosen_response:
                move_id = chosen_response["move_id"]
                reasoning = chosen_response.get("reasoning", "No explanation provided.")
                
                # Fetch actual move payload
                actual_move = legal_moves[move_id]
                
                # Apply move inside your game engine
                self.game.make_move("red", actual_move)
                
                self.log_message(f"🤖 [red]AI Move Chosen[/]: ID {move_id} ({actual_move['piece']} -> {actual_move['to']})")
                self.log_message(f"💡 [italic gray]Reasoning: {reasoning}[/]")
            else:
                self.log_message("❌ Failed to parse LLM response payload. Executing fallback default move.")
                # Fallback to first available move if LLM JSON format fails
                self.game.make_move("red", legal_moves[0])
                
        except Exception as e:
            self.log_message(f"❌ Error during agent execution: [bold red]{str(e)}[/]")
            
        self.update_ui()

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handles screen button clicks."""
        if self.game.turn == "red" and not self.game.winner:
            # Runs the asynchronous generator task safely in background
            self.run_worker(self.trigger_ai_turn())
        elif self.game.turn == "blue" and not self.game.winner:
            self.log_message("🔵 Human Turn trigger called. Enter terminal control commands or mock steps.")
            # Map human input actions here as desired!

    def action_restart(self) -> None:
        """Resets the board state."""
        self.game = OnitamaGame()
        self.log_message("[yellow]🔄 Game reset and restarted![/]")
        self.update_ui()

if __name__ == "__main__":
    app = OnitamaTUI()
    app.run()