# Onitama Terminal Game & AI Agent

### ⚠️ THIS PROJECT IS A WORK IN PROGRESS!! ⚠️

*Features, UI components, and prompt structures are under active development and subject to change.*

----

![Onitama TUI Gameplay](Assets/Onitama.gif)

An elegant, terminal-based implementation of the abstract strategy board game Onitama, featuring both a classic Command Line Interface (CLI) and an asynchronous Terminal User Interface (TUI). The game is powered by a **local** AI agent using a local LLM (such as Qwen 2.5) to analyze board positions, select moves, and explain its strategic reasoning in real time.

## 🚀 Features

* Dual Interface Modes: Play in a lightweight, sequential CLI loop or a rich, dynamic dashboard TUI built with the `textual` framework.

* Local LLM Integration: Uses a decoupled local AI agent module that talks to local OpenAI-compatible completion endpoints (like Ollama, Llamafile, or custom Go-based servers).

* Explainable AI: The AI agent doesn't just make a move—it returns structured JSON containing both its chosen `move_id` and its natural language `reasoning`.

* Modern Configuration: Fully customizable environment variables, logging parameters, and AI thresholds managed via a clean, standardized `config.toml` file.

* P vs. P & AI vs. AI: Can be used for both hot seat play and head to head AI.

## 🛠️ Coding Choices & Strategies
This codebase was structured with specific architectural decisions designed to balance performance, UI responsiveness, and code maintainability:
### 1. Decoupled, Environment-Agnostic Agent
Instead of tying the AI agent to terminal print statements or visual UI components, `onitama_agent.py` acts as a pure, environment-agnostic data utility.
* The Strategy: The agent takes raw game state parameters, queries the API, parses the response, and returns a unified dictionary containing the validated move object and the reasoning text.

* The Benefit: The exact same agent function is called by both the CLI and the TUI. The calling application retains absolute control over how to format, print, or log that data.

### 2. Async Event Loop & Thread Offloading (TUI)
Querying a local LLM can take anywhere from a few hundred milliseconds to several seconds depending on your hardware. In a single-threaded GUI/TUI, this would freeze the interface entirely.

* The Strategy: The TUI utilizes Textual's async event loop. To prevent blockages, the heavy synchronous HTTP requests made to the local API are offloaded to a background thread pool:

```Python
await loop.run_in_executor(executor, get_local_agent_move, ...)
```
* The Benefit: The TUI remains active, smooth, and completely responsive (allowing for log scrolls, animations, and menu interactions) while the AI thinks in the background.

### 3. Zero-Dependency Configuration Management
Using custom parser files or bloated packages is avoided by utilizing Python's built-in capabilities.

* The Strategy: The application uses `config.toml` to manage API endpoints, timeout limits, and logging levels. It utilizes Python 3.11's standard library `tomllib` to parse the configuration file without requiring third-party dependencies like `pyyaml`.

* The Benefit: Keeps the project setup lightweight, fast, and secure.

### 4. Cross-Platform Terminal Board Grid Alignment
Terminal emulators often handle spacing, padding, and font metrics differently, which can easily warp visual ASCII game boards.

* The Strategy: To ensure the grid stays perfectly aligned regardless of whether empty spaces (`.`) or multi-character game pieces (`RS`, `BM`, `RM`) are active, the rendering logic forces strict character-width budgets:

```Python
cell_str = f"{piece:^3}"
```  
* The Benefit: Every single cell on the board evaluates to exactly 4 characters wide inside the | dividers, preventing visual board drift across operating systems and layouts.

### 5. Out-of-Band Debug Logging
TUIs take complete control of the standard output (`stdout`) stream to paint terminal layouts, meaning standard `print()` statements will corrupt the visual grid or go completely unseen.

* The Strategy: A centralized `utility.py` initializes a global logger pointing to a dedicated file (`onitama_debug.log`).

* The Benefit: Raw API requests, JSON parsing failures, and engine exceptions are caught silently behind the scenes. Developers can safely monitor execution in real time by tailing the file in a separate terminal window:

```Bash
tail -f onitama_debug.log
```

## ⚙️ Configuration (config.toml)
Customize your server endpoint, model selection, logging depth, and resource bounds.
```toml 
[api]
url = "http://127.0.0.1:8080/v1/chat/completions"
model_name = "qwen2.5-7b-instruct"
timeout = 30
temperature = 0.1

[logging]
log_file = "onitama_debug.log"
log_level = "DEBUG"
log_file_mode = "w"
tui_max_lines = 200

[system]
max_worker_threads = 4
```

## 🏃 Setup & Execution
1. Clone the git repository
2. Create a venv
3. Install Dependencies:
```Bash
pip install -r requirements.txt
```
4. Run the CLI Version:
```
python main.py
```
5. Run the TUI Version:
```
python main_tui.py
```

Note: For both versions the default remains P vs. AI. <br>
To run either as P vs. P or AI vs. AI, use the --mode flag:
```
python main.py --mode pvp
python main_tui.py --mode aivai
```


## 📝 TODO / Ideas List
### 🛑 High Priority (Bug Fixes & Core Engine)
[ ] Implement a custom validation layer to catch LLM array-index hallucinations (e.g., when the agent suggests an out-of-bounds move_id).

[ ] Add a robust fallback engine to play a random legal move if the LLM completely fails to respond or breaks JSON parsing.

### 🎨 TUI Enhancements
[ ] Upgrade the text-based grid from simple ASCII (+---+) to styled Rich borders (╭───╮ using unicode box-drawing elements).

[ ] Build a separate layout container to visually show the Active Cards for both sides and the Table Card dynamically instead of relying purely on log lines.

[ ] Add clickable grid cells using Textual mouse event bindings so human players can select and click moves instead of typing terminal inputs.

### 🧠 Agent & Prompt Engineering
[ ] Implement Few-Shot Prompting inside onitama_agent.py to give the local LLM strict coordinate examples, reducing hallucinated board movements.

[ ] Test and optimize system prompt variations for reasoning depth vs. speed tradeoffs using smaller quantized models (e.g., 1.5B/3B variants).

[ ] Track win/loss metrics over automated agent-vs-agent loops to benchmark different system prompts or local LLM backends.
