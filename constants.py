# constants.py

# ==========================================
# 1. BOARD CONSTANTS
# ==========================================
BOARD_SIZE = 5
RED_THRONE = (0, 2)
BLUE_THRONE = (4, 2)

EMPTY = " ."

# ==========================================
# 2. THE COMPLETE ONITAMA CARD DATABASE
# ==========================================
# Offsets are defined from Blue's perspective (Forward is negative row index)
CARD_DATABASE = {
    "Tiger": {
        "offsets": [(2, 0), (-1, 0)],
        "color": "blue",
        "description": "Highly aggressive vertical leaps. 2 spaces forward, 1 space backward. Can be used to quickly advance or retreat but has no flexibility."
    },
    "Dragon": {
        "offsets": [(1, -2), (-1, 2), (-1, -1), (-1, 1)],
        "color": "red",
        "description": "Wide forward diagonal sweeps and tight backward diagonal escapes. One forward and two to the left or right, or one backward and one to the left or right. Very flexible and can be used to control the board and to escape from threats."
    },
    "Crab": {
        "offsets": [(1, 0), (0, -2), (0, 2)],
        "color": "blue",
        "description": "Heavy horizontal movements. 2 spaces left or right, 1 space forward. Can be used for suprise moves and to control the board."
    },
    "Elephant": {
        "offsets": [(1, -1), (1, 1), (0, -1), (0, 1)],
        "color": "red",
        "description": "All front and side movements except directly ahead. Highly defensive."
    },
    "Monkey": {
        "offsets": [(-1, -1), (-1, 1), (1, -1), (1, 1)],
        "color": "blue",
        "description": "Perfect diagonal agility. Can step 1 space diagonally in any direction."
    },
    "Boar": {
        "offsets": [(1, 0), (0, -1), (0, 1)],
        "color": "red",
        "description": "Tight forward-focused movement. 1 space forward, left, or right."
    },
    "Frog": {
        "offsets": [(1, -1), (0, -2), (-1, 1)],
        "color": "red",
        "description": "Leaps aggressively diagonally left and forward, but can also jump 2 spaces to the left. In addition it has the option to retreat diagonally backward-right. An aggresive card that can be used to control the board."
    },
    "Rabbit": {
        "offsets": [(-1, 1), (0, 2), (1, -1)],
        "color": "blue",
        "description": "Leaps aggressively diagonally right and forward, but can also jump 2 spaces to the right. In addition it has the option to retreat diagonally backward-left. An aggresive card that can be used to control the board."
    },
    "Mantis": {
        "offsets": [(1, -1), (1, 1), (-1, 0)],
        "color": "red",
        "description": "Strikes forward diagonally, or slips straight backward."
    },
    "Horse": {
        "offsets": [(-1, 0), (0, -1), (1, 0)],
        "color": "red",
        "description": "Can move forward, backward, or left. A versatile and balanced card."
    },
    "Ox": {
        "offsets": [(-1, 0), (0, 1), (1, 0)],
        "color": "blue",
        "description": "Can move forward, backward, or right. A versatile and balanced card."
    },
    "Crane": {
        "offsets": [(1, 0), (1, -1), (1, 1)],
        "color": "blue",
        "description": "Advances straight forward, retreats along backward diagonals. Simple and effective for advancing while maintaining a defensive posture."
    },
    "Goose": {
        "offsets": [(1, -1), (0, -1), (0, 1), (1, 1)],
        "color": "blue",
        "description": "Offensively splayed to the left and defensively splayed to the right."
    },
    "Rooster": {
        "offsets": [(1, 1), (0, 1), (0, -1), (-1, -1)],
        "color": "red",
        "description": "Offensively splayed to the right and defensively splayed to the left."
    },
    "Eel": {
        "offsets": [(-1, -1), (0, 1), (1, -1)],
        "color": "blue",
        "description": "Asymmetric, left-heavy forward and backward steps with a quick right sidestep."
    },
    "Cobra": {
        "offsets": [(-1, 1), (0, -1), (1, 1)],
        "color": "red",
        "description": "Asymmetric, right-heavy forward and backward steps with a quick left sidestep."
    }
}

# Color ANSI codes
COLOR_RESET = "\033[0m"
COLOR_RED_BOLD = "\033[1;31m"
COLOR_BLUE_BOLD = "\033[1;34m"
COLOR_YELLOW = "\033[1;33m"
COLOR_GREEN = "\033[0;32m"
COLOR_MUTED = "\033[90m"  # Dark gray for grid boundaries

CONTROLLERS = {
    "pvai":  {"red": "ai",    "blue": "human"},
    "pvp":   {"red": "human", "blue": "human"},
    "aivai": {"red": "ai",    "blue": "ai"}
}

DEFAULT_MODE = "pvai"