"""Sudoku puzzle data and validation functions."""

import random

# Zero represents an empty cell.

PUZZLES = {
    "easy": [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ],

    "medium": [
        [0, 0, 0, 2, 6, 0, 7, 0, 1],
        [6, 8, 0, 0, 7, 0, 0, 9, 0],
        [1, 9, 0, 0, 0, 4, 5, 0, 0],
        [8, 2, 0, 1, 0, 0, 0, 4, 0],
        [0, 0, 4, 6, 0, 2, 9, 0, 0],
        [0, 5, 0, 0, 0, 3, 0, 2, 8],
        [0, 0, 9, 3, 0, 0, 0, 7, 4],
        [0, 4, 0, 0, 5, 0, 0, 3, 6],
        [7, 0, 3, 0, 1, 8, 0, 0, 0]
    ],

    "hard": [
        [1, 0, 0, 0, 0, 7, 0, 9, 0],
        [0, 3, 0, 0, 2, 0, 0, 0, 8],
        [0, 0, 9, 6, 0, 0, 5, 0, 0],
        [0, 0, 5, 3, 0, 0, 9, 0, 0],
        [0, 1, 0, 0, 8, 0, 0, 0, 2],
        [6, 0, 0, 0, 0, 4, 0, 0, 0],
        [3, 0, 0, 0, 0, 0, 0, 1, 0],
        [0, 4, 0, 0, 0, 0, 0, 0, 7],
        [0, 0, 7, 0, 0, 0, 3, 0, 0]
    ]
}


def get_difficulties():
    """Return all available difficulty levels."""
    return list(PUZZLES.keys())


def parse_puzzle(level):
    """Return a separate copy of the selected puzzle."""
    if level not in PUZZLES:
        raise ValueError(f"Unknown difficulty: {level}")

    return [row[:] for row in PUZZLES[level]]


def remap_digits(board, offset):
    """Change digits while preserving the Sudoku structure."""
    mapping = {0: 0}

    for digit in range(1, 10):
        mapping[digit] = ((digit - 1 + offset) % 9) + 1

    return [
        [mapping[number] for number in row]
        for row in board
    ]


def randomize_puzzle(board, rng=None):
    """Return a randomized copy of a Sudoku board.

    Digit permutations and Sudoku-safe row/column changes preserve all
    Sudoku constraints, clues, and the puzzle's solution uniqueness.
    """
    if rng is None:
        rng = random

    randomized = [row[:] for row in board]

    if rng.randrange(2):
        randomized = [list(row) for row in zip(*randomized)]

    # Shuffle bands, then shuffle the rows within each band.
    bands = list(range(3))
    rng.shuffle(bands)
    row_indices = []
    for band in bands:
        rows = [band * 3 + offset for offset in range(3)]
        rng.shuffle(rows)
        row_indices.extend(rows)
    randomized = [randomized[row][:] for row in row_indices]

    # Shuffle stacks, then shuffle the columns within each stack.
    stacks = list(range(3))
    rng.shuffle(stacks)
    column_indices = []
    for stack in stacks:
        columns = [stack * 3 + offset for offset in range(3)]
        rng.shuffle(columns)
        column_indices.extend(columns)
    randomized = [
        [row[column] for column in column_indices]
        for row in randomized
    ]

    digits = list(range(1, 10))
    rng.shuffle(digits)
    mapping = {
        0: 0,
        **{
            digit: digits[index]
            for index, digit in enumerate(range(1, 10))
        }
    }

    return [
        [mapping[number] for number in row]
        for row in randomized
    ]


def get_random_puzzle(level, rng=None):
    """Return a randomized copy of a puzzle for the selected level."""
    return randomize_puzzle(parse_puzzle(level), rng=rng)


def validate_puzzle(board):
    """Check board dimensions, values and Sudoku rules."""

    if not isinstance(board, list) or len(board) != 9:
        return False

    for row in board:
        if not isinstance(row, list) or len(row) != 9:
            return False

        for number in row:
            if type(number) != int or number < 0 or number > 9:
                return False

        numbers = [number for number in row if number != 0]

        if len(numbers) != len(set(numbers)):
            return False

    # Check columns
    for column in range(9):
        numbers = [
            board[row][column]
            for row in range(9)
            if board[row][column] != 0
        ]

        if len(numbers) != len(set(numbers)):
            return False

    # Check 3x3 boxes
    for box_row in range(0, 9, 3):
        for box_column in range(0, 9, 3):

            numbers = []

            for row in range(box_row, box_row + 3):
                for column in range(box_column, box_column + 3):
                    number = board[row][column]

                    if number != 0:
                        numbers.append(number)

            if len(numbers) != len(set(numbers)):
                return False

    return True


def count_solutions(board, limit=2):
    """Count Sudoku solutions, stopping when the limit is reached."""

    if not validate_puzzle(board):
        return 0

    grid = [row[:] for row in board]
    solutions = 0

    def solve():
        nonlocal solutions

        if solutions >= limit:
            return

        best_cell = None
        best_candidates = None

        # Find an empty cell with the fewest possible values
        for row in range(9):
            for column in range(9):

                if grid[row][column] == 0:

                    candidates = []

                    for number in range(1, 10):
                        if is_valid_move(row, column, number):
                            candidates.append(number)

                    if not candidates:
                        return

                    if best_candidates is None or len(candidates) < len(best_candidates):
                        best_cell = (row, column)
                        best_candidates = candidates

        # No empty cells means a complete solution
        if best_cell is None:
            solutions += 1
            return

        row, column = best_cell

        for number in best_candidates:
            grid[row][column] = number
            solve()
            grid[row][column] = 0

            if solutions >= limit:
                return

    def is_valid_move(row, column, number):

        # Check row
        if number in grid[row]:
            return False

        # Check column
        for r in range(9):
            if grid[r][column] == number:
                return False

        # Check 3x3 box
        start_row = (row // 3) * 3
        start_column = (column // 3) * 3

        for r in range(start_row, start_row + 3):
            for c in range(start_column, start_column + 3):
                if grid[r][c] == number:
                    return False

        return True

    solve()
    return solutions


def has_unique_solution(board):
    """Return True if the puzzle has exactly one solution."""
    return count_solutions(board, limit=2) == 1