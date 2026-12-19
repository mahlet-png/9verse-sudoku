"""Difficulty settings for the Sudoku game."""

from .puzzle import get_difficulties, get_random_puzzle


DIFFICULTY_DESCRIPTIONS = {
    "easy": "Introductory navigation training",
    "medium": "Intermediate flight-systems calibration",
    "hard": "Advanced deep-space command challenge"
}


def get_difficulty_description(level):
    """Return a description of the selected difficulty."""

    if level not in DIFFICULTY_DESCRIPTIONS:
        raise ValueError("Unknown difficulty level")

    return DIFFICULTY_DESCRIPTIONS[level]


def get_puzzle_by_difficulty(level):
    """Return a puzzle based on its difficulty level."""

    if level not in get_difficulties():
        raise ValueError("Unknown difficulty level")

    return get_random_puzzle(level)


def get_all_difficulties():
    """Return all difficulty levels with their descriptions."""

    result = {}

    for level in get_difficulties():
        result[level] = DIFFICULTY_DESCRIPTIONS[level]

    return result 