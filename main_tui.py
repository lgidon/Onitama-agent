# main_tui.py
import argparse
import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
import traceback

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Input, RichLog, Static

from constants import CARD_DATABASE, CONTROLLERS, DEFAULT_MODE
from onitama_agent import get_local_agent_move

# Import your existing modules
from onitama_game import OnitamaGame
from utility import config, setup_logger

executor = ThreadPoolExecutor(max_workers=config["system"]["max_worker_threads"])

STYLE_RED = "bold red"
STYLE_BLUE = "bold blue"
STYLE_YELLOW = "bold yellow"
STYLE_MUTED = "dim gray"

class OnitamaTUI(App):
    """An advanced interactive cross-platform TUI for Onitama."""
    
    TITLE = "Onitama: Tactical Grid Arena"
    SUB_TITLE = "Local LLM Integration Edition"
    
    CSS = """
    Screen {
        layout: grid;
        grid-size: 2 1;
        grid-columns: 36 1fr;
        background: #111;
    }

    #left-pane {
        width: 100%;
        height: 100%;
        border-right: tall gray;
        background: #181818;
        padding: 1;
        layout: vertical;
    }

    #game-board-widget {
        height: 14; /* Fixed height to perfectly fit the board matrix */
        margin-bottom: 1;
    }

    #human-controls-section {
        background: #141414;
        border: round blue;
        padding: 1;
        height: 1fr;
        layout: vertical; /* Keep vertical flow for the outer structure */
    }

    /* 
    New scroll container for the moves list. 
    Takes all available space minus what the input needs.
    */
    #moves-list-container {
        height: 1fr;
        overflow-y: scroll;
        margin-bottom: 1;
    }

    #moves-list-widget {
        width: 100%;
        height: auto;
    }

    /* Keep the interaction field anchored without margin pushes */
    Input {
        border: round yellow;
        height: 3;
    }

    #right-pane {
        width: 100%;
        height: 100%;
        padding: 1;
        layout: grid;
        grid-size: 1 2;
        grid-rows: 1fr 15; /* Top section flexes, log box is fixed at bottom */
    }

    #card-section {
        background: #1e1e1e;
        border: round green;
        padding: 1;
        layout: grid;
        grid-size: 2 1; /* Split horizontally into 2 equal columns */
        grid-columns: 1fr 1fr;
    }

    .card-column {
        width: 100%;
        height: 100%;
        padding: 0 1;
    }

    #your-cards-pane {
        border-right: solid gray;
    }

    #game-log {
        background: #0d0d0d;
        border: solid gray;
        padding: 0 1;
        margin-top: 1;
    }

    Input {
        margin-top: 1;
        border: round yellow;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit Game"),
        ("r", "restart", "Restart Game"),
    ]

    def __init__(self, mode=DEFAULT_MODE):
        super().__init__()
        self.mode = mode
        self.log_msg(f"Mode = {mode}", level="info")
        self.controllers = CONTROLLERS[mode]  # e.g. {"red": "ai", "blue": "ai"}
        self.log_msg(f"Controllers = {self.controllers}", level="info")
        self.game = OnitamaGame()

    def log_msg(self, message: str, level: str = "info") -> None:
            """Logs to both the file and the TUI RichLog widget."""
            # 1. Write to file
            log_func = getattr(logging, level.lower(), logging.info)
            log_func(message)

            # 2. Write to TUI widget
            try:
                log_widget = self.query_one("#log-view", RichLog)
                log_widget.write(message)
            except Exception:
                pass  # Fallback if widget isn't mounted yet

    def on_mount(self) -> None:
        """Called when the TUI app starts up."""
        # self.game = OnitamaGame()
        # self.log_message("Welcome to [bold yellow]Onitama[/]!")
        # self.log_message(f"Starting player is: [yellow]{self.game.turn.upper()}[/] (determined by {self.game.table_card})")
        
        self.update_ui()
        
        # if self.game.turn == "red":
        #     self.run_worker(self.trigger_ai_turn())
        self.log_message(f"[bold cyan]Game Mode Loaded:[/] {self.mode.upper()}")
        # Kick off the first turn loop
        self.process_turn()

    def process_turn(self) -> None:
        """Determines if the next action should wait for human UI input or trigger an AI worker."""
        if self.game.winner:
            self.log_message(f"[bold green]🎉 Game Over! Winner: {self.game.winner.upper()}[/]")
            return

        active_player = self.game.turn
        controller = self.controllers[active_player]

        self.log_msg(f"Active Player: {active_player} ({controller})")

        if controller == "human":
            self.log_message(f"[yellow]Waiting for {active_player.upper()} (Human) selection...[/]")
            # Do nothing here! The TUI's UI event handlers (e.g., clicking board/card buttons)
            # will handle the human's selection and eventually call self.execute_move(move)

        elif controller == "ai":
            self.log_message(f"[cyan]🤖 {active_player.upper()} (AI) is thinking...[/]")
            # Trigger non-blocking AI worker task in background
            # asyncio.create_task(self.run_ai_turn(active_player))
            # Maybe this instead:
            self.run_worker(self.trigger_ai_turn())

    def compose(self) -> ComposeResult:
        """Composes the visual layout panels."""
        yield Header()
        
        # Left Pane: Board on top half, Human controls on bottom half
        with Vertical(id="left-pane"):
            yield Static(id="game-board-widget")
            with Vertical(id="human-controls-section"):
                yield Static("[bold blue]=== YOUR VALID MOVES ===[/]", id="moves-header")
                
                # Scrollable viewport specifically for move overflows
                with Vertical(id="moves-list-container"):
                    yield Static(id="moves-list-widget")
                
                # Permanently docked actions
                yield Input(placeholder="Type Move ID and press Enter...", id="move-input")
                yield Button("Trigger AI Agent Turn", id="ai-trigger-btn", variant="primary")
            
        # Right Pane: Detailed active game deck display (2 columns) + live logs
        with Container(id="right-pane"):
            with Horizontal(id="card-section"):
                with Vertical(id="your-cards-pane", classes="card-column"):
                    yield Static(id="your-cards-widget")
                with Vertical(id="opponent-cards-pane", classes="card-column"):
                    yield Static(id="opponent-cards-widget")
            with Vertical(id="game-log"):
                yield RichLog(max_lines=config["logging"]["tui_max_lines"], highlight=True, id="log-view", markup=True)
                
        yield Footer()

    def log_message(self, text: str) -> None:
        """Writes structural rich-text logs to the dashboard view."""
        log_view = self.query_one("#log-view", RichLog)
        log_view.write(text)

    def get_styled_board(self) -> str:
        """Translates the backend matrix into a beautifully styled TUI display string."""
        board_str = []
        board_str.append("[bold gray]      0   1   2   3   4[/]")
        board_str.append("    +----+----+----+----+----+")
        for r_idx, row in enumerate(self.game.board):
            row_cells = []
            for col_idx, piece in enumerate(row):
                if piece == "." or piece == " .":
                    if (r_idx, col_idx) in [(0, 2), (4, 2)]:
                        row_cells.append("[bold yellow] Ω[/]")
                    else:
                        row_cells.append("[gray] .[/]")
                elif piece.startswith("R"):
                    row_cells.append(f"[{STYLE_RED}]{piece}[/]")
                elif piece.startswith("B"):
                    row_cells.append(f"[{STYLE_BLUE}]{piece}[/]")
                else:
                    row_cells.append(piece)
            
            middle_section = " | ".join(row_cells)
            board_str.append(f"  {r_idx} | {middle_section} |")
            board_str.append("    +----+----+----+----+----+")
        
        current_turn_color = STYLE_BLUE if self.game.turn == 'blue' else STYLE_RED
        board_str.append(f"\n TURN: [{current_turn_color}]{self.game.turn.upper()}[/]")
        return "\n".join(board_str)

    def render_card_grid(self, card_name: str, owner_label: str) -> str:
        """Helper to render a card's movement grid with rich formatting."""
        card_data = CARD_DATABASE.get(card_name)
        offsets = card_data["offsets"] if card_data else []
        desc = card_data["description"] if card_data else "No description available."
        
        grid = [["·" for _ in range(5)] for _ in range(5)]
        grid[2][2] = "[yellow]O[/]"
        for r_offset, c_offset in offsets:
            tr, tc = 2 + r_offset, 2 + c_offset
            if 0 <= tr < 5 and 0 <= tc < 5:
                grid[tr][tc] = "[green]X[/]"
        
        grid_lines = [" ".join(row) for row in grid]
        
        card_str = []
        card_str.append(f"[{STYLE_YELLOW}]{card_name.upper()}[/] ({owner_label})")
        card_str.append(f"[italic gray]'{desc}'[/]")
        for g_line in grid_lines:
            card_str.append(f"  {g_line}")
        card_str.append("")
        return "\n".join(card_str)

    def update_ui(self) -> None:
        """Pushes current state data to screens and changes control access properties."""
        self.query_one("#game-board-widget", Static).update(self.get_styled_board())
        
        # Column 1: Your Cards (Blue)

        if self.game.turn == "blue":
            your_cards_text = [
                "[bold cyan]=== YOUR CARDS ===[/]\n",
                self.render_card_grid(self.game.blue_cards[0], f"{self.game.turn.upper()} CARD 1"),
                self.render_card_grid(self.game.blue_cards[1], f"{self.game.turn.upper()} CARD 2")
            ]
            opp_cards_text = [
                "[bold red]=== OPPONENT & TABLE ===[/]\n",
                self.render_card_grid(self.game.red_cards[0], f"{self.game.turn.upper()} CARD 1"),
                self.render_card_grid(self.game.red_cards[1], f"{self.game.turn.upper()} CARD 2"),
                self.render_card_grid(self.game.table_card, "ON TABLE - EXCHANGE POOL")
        ]
        else:
            your_cards_text = [
                "[bold cyan]=== YOUR CARDS ===[/]\n",
                self.render_card_grid(self.game.red_cards[0], f"{self.game.turn.upper()} CARD 1"),
                self.render_card_grid(self.game.red_cards[1], f"{self.game.turn.upper()} CARD 2")
            ]
            opp_cards_text = [
                "[bold red]=== OPPONENT & TABLE ===[/]\n",
                self.render_card_grid(self.game.blue_cards[0], f"{self.game.turn.upper()} CARD 1"),
                self.render_card_grid(self.game.blue_cards[1], f"{self.game.turn.upper()} CARD 2"),
                self.render_card_grid(self.game.table_card, "ON TABLE - EXCHANGE POOL")
            ]
        self.query_one("#your-cards-widget", Static).update("\n".join(your_cards_text))

        # Column 2: Opponent Cards (Red) + Table Card

        self.query_one("#opponent-cards-widget", Static).update("\n".join(opp_cards_text))
        
        moves_widget = self.query_one("#moves-list-widget", Static)
        btn = self.query_one("#ai-trigger-btn", Button)
        input_box = self.query_one("#move-input", Input)
        
        if self.game.winner:
            moves_widget.update(f"[bold green]🏆 GAME OVER! Winner: {self.game.winner.upper()}![/]")
            btn.visible = False
            input_box.visible = False
            return
        
        self.log_msg(f"Updating UI for {self.game.turn.upper()} turn ({self.controllers[self.game.turn]})")
        if self.controllers[self.game.turn] == "human":
            self.current_legal_moves = self.game.get_legal_moves(self.game.turn)
            
            if not self.current_legal_moves:
                moves_widget.update("[bold red]No valid moves! Pass turn.[/]")
                input_box.disabled = True
            else:
                formatted_moves = []
                for idx, m in enumerate(self.current_legal_moves):
                    formatted_moves.append(f"ID [bold cyan]{idx}[/]: {m['piece']} ({m['from']}) -> {m['to']} via [yellow]{m['card']}[/]")
                
                moves_widget.update("\n".join(formatted_moves))
                input_box.disabled = False
                input_box.placeholder = f"Enter ID (0-{len(self.current_legal_moves)-1})..."
            
            btn.visible = False
            input_box.visible = True
        else:
            moves_widget.update("[bold red]AI agent turn context actively selected.[/]")
            btn.visible = False
            input_box.visible = False

    async def trigger_ai_turn(self) -> None:
        """Triggers the local LLM Agent's calculations in a separate thread."""
        try:
            btn = self.query_one("#ai-trigger-btn", Button)
            btn.disabled = True
            
            self.log_message("🤖 [red]AI Agent[/] is reasoning (fetching choices over local API endpoint)...")
            
            board_text = self.game.get_text_representation()
            legal_moves = self.game.get_legal_moves(self.game.turn)
            active_cards = self.game.blue_cards + self.game.red_cards + [self.game.table_card]
            
            if not legal_moves:
                self.log_message("⚠️ No legal moves for " + self.game.turn.upper() + "! Switching turns.")
                self.game.turn = "blue" if self.game.turn == "red" else "red"
                self.update_ui()
                return

            loop = asyncio.get_running_loop()
            try:
                # Fetch the parsed response dictionary straight from your agent module
                ai_response = await loop.run_in_executor(
                    executor, 
                    get_local_agent_move, 
                    board_text, 
                    legal_moves, 
                    active_cards,
                    self.game.turn,
                    True  # Verbose mode for debugging
                )
                
                # Since the logger proved it returns a clean dictionary structure:
                logging.debug(f"🤖 [VERBOSE] Parsed LLM response dictionary: {ai_response}")
                if isinstance(ai_response, dict) and "move_id" in ai_response:
                    raw_id = ai_response["move_id"]

                    # Check for that weird edge case exception where the LLM returns a list instead of an integer
                    if isinstance(raw_id, list) and len(raw_id) > 0:
                        move_id = int(raw_id[0].get("id", 0)) # Grab the first item's ID safely
                    else:
                        move_id = int(raw_id)
                    
                    # Verify bounds
                    if 0 <= move_id < len(legal_moves):
                        actual_move = legal_moves[move_id]
                        self.game.make_move(actual_move)
                        
                        reasoning = ai_response.get("reasoning", "No explanation provided.")
                        self.log_message(f"🤖 [red]AI Move Chosen[/]: ID {move_id} ({actual_move['piece']} -> {actual_move['to']})")
                        self.log_message(f"💡 [italic gray]Reasoning: {reasoning}[/]")
                    else:
                        self.log_message(f"❌ [bold red]LLM returned out-of-bounds Move ID:[/] {move_id}")
                        self.game.make_move(legal_moves[0])
                else:
                    self.log_message("❌ [bold red]Bad LLM payload formulation.[/]")
                    self.log_message(f"📄 [dim gray]Payload received was:[/] {chosen_response}")
                    self.game.make_move(legal_moves[0])
                    
            except Exception as e:
                self.log_message(f"❌ Core execution exception hit: [bold red]{str(e)}[/]")
            self.log_msg("✅ AI turn completed. Updating UI...")    
            self.update_ui()
            if not self.game.winner and self.controllers[self.game.turn] == "ai":
                    self.run_worker(self.trigger_ai_turn())
            
        except Exception as e:
            tb = traceback.format_exc()
            self.log_msg(f"[bold red]❌ ERROR IN AI TURN:[/] {e}", level="error")
            self.log_msg(f"[red]{tb}[/]", level="error")

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Fires automatically when the user hits Enter inside the move text input."""
        if self.controllers[self.game.turn] != "human" or self.game.winner:
            return

        user_input = event.value.strip()
        try:
            move_id = int(user_input)
            if 0 <= move_id < len(self.current_legal_moves):
                chosen_move = self.current_legal_moves[move_id]
                
                self.game.make_move(chosen_move)
                self.log_message(f"🔵 [blue]Player Move Executed[/]: {chosen_move['piece']} to {chosen_move['to']} using {chosen_move['card']}")
                
                input_box = self.query_one("#move-input", Input)
                input_box.value = ""
                
                self.update_ui()
                
                if not self.game.winner and self.controllers[self.game.turn] == "ai":
                    self.run_worker(self.trigger_ai_turn())
            else:
                self.log_message("[bold red]Error:[/] Invalid ID range choice.")
        except ValueError:
            self.log_message("[bold red]Error:[/] Please enter a numerical move ID.")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handles manual screen button executions."""
        if self.game.turn == "red" and not self.game.winner:
            self.run_worker(self.trigger_ai_turn())

    def action_restart(self) -> None:
        """Resets the core game cycle state engine configurations."""
        self.game = OnitamaGame()
        self.log_message("[yellow]🔄 Match structure re-initialized![/]")
        self.update_ui()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Onitama TUI Dashboard")
    parser.add_argument(
        "--mode", 
        choices=CONTROLLERS.keys(), 
        default=DEFAULT_MODE,
        help="Choose game mode: pvai (Player vs AI), pvp (Hotseat), aivai (AI vs AI)"
    )
    args = parser.parse_args()
    setup_logger()  # Starts the log engine
    logging.info("Game started via TUI environment.")
    app = OnitamaTUI(mode=args.mode)
    app.run()