"""Sudoku solver for 9x9 boards, using backtracking and MRV.

Board format: a list of nine lists, containing integers 0 to 9.
Zero means an empty cell. No third-party libraries are required.
"""


def find_empty(board):
    """Return (row, col) of the first empty cell, or None."""
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                return row, col
    return None


def is_safe(board, row, col, number):
    """Check whether number (1-9) can be placed in an EMPTY cell."""
    if number in board[row]:
        return False

    for r in range(9):
        if board[r][col] == number:
            return False

    box_row = (row // 3) * 3
    box_col = (col // 3) * 3

    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            if board[r][c] == number:
                return False

    return True


def is_valid_board(board):
    """Check the board's format and existing Sudoku conflicts."""
    if not isinstance(board, list) or len(board) != 9:
        return False

    for row in board:
        if not isinstance(row, list) or len(row) != 9:
            return False
        for number in row:
            if type(number) is not int or not 0 <= number <= 9:
                return False

    # Check existing numbers on a copy, never on the player's board.
    working_board = [row[:] for row in board]
    for r in range(9):
        for c in range(9):
            number = working_board[r][c]
            if number == 0:
                continue

            # Temporarily remove the number to avoid checking it against itself.
            working_board[r][c] = 0
            valid = is_safe(working_board, r, c, number)
            working_board[r][c] = number
            if not valid:
                return False

    return True


def _select_cell(board):
    """Choose the empty cell with the fewest legal numbers (MRV).

    Return (row, col, candidates), or None if the board is full.
    """
    best = None

    for row in range(9):
        for col in range(9):
            if board[row][col] != 0:
                continue

            candidates = []
            for number in range(1, 10):
                if is_safe(board, row, col, number):
                    candidates.append(number)

            # A cell with zero candidates means this branch is impossible.
            if not candidates:
                return row, col, candidates

            if best is None or len(candidates) < len(best[2]):
                best = (row, col, candidates)

    return best


def _backtrack(board):
    """Solve a working board recursively; return True or False."""
    cell = _select_cell(board)

    # No empty cells remain.
    if cell is None:
        return True

    row, col, candidates = cell

    for number in candidates:
        board[row][col] = number

        if _backtrack(board):
            return True

        # Wrong choice: undo it and try the next number.
        board[row][col] = 0

    return False


def solve_copy(board):
    """Return a solved copy of board, or None if invalid/unsolvable.

    Never modify the original board. Use this for hints or previews.
    """
    if not is_valid_board(board):
        return None

    working_board = [row[:] for row in board]

    if _backtrack(working_board):
        return working_board

    return None


def solve(board):
    """Solve board in place and return True on success, False on failure.

    Compatible with the team's original reference. Search takes place on
    a copy. The original board is updated only after a solution is found.
    The outer list keeps its identity; its rows are replaced.
    """
    solution = solve_copy(board)

    if solution is None:
        return False

    board[:] = solution
    return True


def _count_solutions(board, limit):
    """Count solutions recursively, stopping as soon as limit is reached."""
    cell = _select_cell(board)

    if cell is None:
        return 1

    row, col, candidates = cell
    total = 0

    for number in candidates:
        board[row][col] = number
        total += _count_solutions(board, limit - total)
        board[row][col] = 0

        if total >= limit:
            break

    return total


def count_solutions(board, limit=2):
    """Return the number of solutions, capped at limit.

    With limit=2: 0 = no solution, 1 = unique, 2 = two or more.
    Invalid boards or invalid limits return 0. Never changes board.
    """
    if type(limit) is not int or limit < 1:
        return 0

    if not is_valid_board(board):
        return 0

    working_board = [row[:] for row in board]
    return _count_solutions(working_board, limit)
