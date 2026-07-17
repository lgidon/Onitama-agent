import logging
import sys

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

def load_config(config_path="config.toml"):
    """Loads and parses the TOML configuration file."""
    try:
        with open(config_path, "rb") as f:
            return tomllib.load(f)
    except FileNotFoundError:
        # Fallback to defaults if config.toml doesn't exist
        return {
            "api": {
                "url": "http://127.0.0.1:8080/v1/chat/completions",
                "model_name": "qwen2.5-7b-instruct",
                "timeout": 45,
                "temperature": 0.1,
                "top_p": 0.9
            },
            "logging": {
                "log_file": "onitama_debug.log",
                "log_level": "DEBUG",
                "log_file_mode": "w",
                "tui_max_lines": 200
            },
            "system": {
                "max_worker_threads": 4
            }
        }

# Load the configuration globally so any file can import it
config = load_config()

def setup_logger():
    """Initializes a shared global log file for debugging."""
    log_settings = config["logging"]
    logging.basicConfig(
        filename=log_settings["log_file"],
        level=getattr(logging, log_settings["log_level"].upper(), logging.DEBUG),
        format="%(asctime)s [%(levelname)s] %(message)s",
        filemode=log_settings["log_file_mode"]  # 'w' clears the file every fresh launch; use 'a' to keep history
    )
    # Return the logger instance just in case a file wants an explicit reference
    return logging.getLogger("OnitamaLogger")