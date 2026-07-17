import logging

def setup_logger():
    """Initializes a shared global log file for debugging."""
    logging.basicConfig(
        filename="onitama_debug.log",
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(message)s",
        filemode="w"  # 'w' clears the file every fresh launch; use 'a' to keep history
    )
    # Return the logger instance just in case a file wants an explicit reference
    return logging.getLogger("OnitamaLogger")