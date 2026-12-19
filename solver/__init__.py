"""Public API for the Sudoku solver package."""

from .solver import (
    count_solutions,
    find_empty,
    is_safe,
    is_valid_board,
    solve,
    solve_copy,
)

solve_sudoku = solve_copy

__all__ = [
    "count_solutions",
    "find_empty",
    "is_safe",
    "is_valid_board",
    "solve",
    "solve_copy",
    "solve_sudoku",
]
