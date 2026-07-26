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
        "description": "Highly aggressive vertical leaps. 2 spaces forward, 1 space backward."
    },
    "Dragon": {
        "offsets": [(1, -2), (-1, 2), (-1, -1), (-1, 1)],
        "color": "red",
        "description": "Wide forward diagonal sweeps and tight backward diagonal escapes."
    },
    "Crab": {
        "offsets": [(1, 0), (0, -2), (0, 2)],
        "color": "blue",
        "description": "Heavy horizontal movements. 2 spaces left or right, 1 space forward."
    },
    "Elephant": {
        "offsets": [(1, -1), (1, 1), (0, -1), (0, 1)],
        "color": "red",
        "description": "Sturdy diagonal steps and tight lateral movements. Highly defensive."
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
        "description": "Leaps aggressively to the left, retreats diagonally backward-right."
    },
    "Rabbit": {
        "offsets": [(-1, 1), (0, 2), (1, -1)],
        "color": "blue",
        "description": "Leaps aggressively to the right, retreats diagonally backward-left."
    },
    "Mantis": {
        "offsets": [(1, -1), (1, 1), (-1, 0)],
        "color": "red",
        "description": "Strikes forward diagonally, but slips straight backward."
    },
    "Horse": {
        "offsets": [(-1, 0), (0, -1), (1, 0)],
        "color": "red",
        "description": "Linear vertical maneuvers with a slight bias to step left."
    },
    "Ox": {
        "offsets": [(-1, 0), (0, 1), (1, 0)],
        "color": "blue",
        "description": "Linear vertical maneuvers with a slight bias to step right."
    },
    "Crane": {
        "offsets": [(1, 0), (1, -1), (1, 1)],
        "color": "blue",
        "description": "Advances straight forward, retreats along clean backward diagonals."
    },
    "Goose": {
        "offsets": [(1, -1), (0, -1), (0, 1), (1, 1)],
        "color": "blue",
        "description": "Splays out to the left, with lateral and backward-right options."
    },
    "Rooster": {
        "offsets": [(1, 1), (0, 1), (0, -1), (-1, -1)],
        "color": "red",
        "description": "Splays out to the right, with lateral and backward-left options."
    },
    "Eel": {
        "offsets": [(-1, -1), (0, 1), (1, -1)],
        "color": "blue",
        "description": "Asymmetric, left-heavy forward steps with a quick right sidestep."
    },
    "Cobra": {
        "offsets": [(-1, 1), (0, -1), (1, 1)],
        "color": "red",
        "description": "Asymmetric, right-heavy forward steps with a quick left sidestep."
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