"""9Verse Sudoku game state and rules.

The GUI calls SudokuGame methods. The solver module finds and validates
solutions. No Pygame or visual code belongs in this module.
"""

# is_safe and solve_sudoku also remain importable from this module
# for compatibility with the team's earlier standalone functions.
from solver import count_solutions, is_safe, is_valid_board as validate_board
from solver import solve_sudoku
from puzzle.puzzle import randomize_puzzle

# Keep these limits consistent with gui/game_screen.py.
HINT_LIMITS = {"easy": 10, "medium": 5, "hard": 2}


def _valid_cell(row, col):
    """Coordinates are zero-based integers from 0 to 8."""
    return (type(row) is int and type(col) is int
            and 0 <= row < 9 and 0 <= col < 9)


def _valid_digit(digit):
    return type(digit) is int and 1 <= digit <= 9


class SudokuGame:
    """Manage one puzzle, its player moves, and its unique solution."""

    def __init__(self, initial_board, solution=None, *, level=None):
        if level is not None and (type(level) is not str or level not in HINT_LIMITS):
            raise ValueError("Unknown difficulty level")
        self.level = level
        self.hint_limit = HINT_LIMITS.get(level)
        self.load_puzzle(initial_board, solution)

    def load_puzzle(self, new_board, solution=None):
        """Load a valid, uniquely solvable puzzle and reset game state.

        If a complete solution is supplied, it must agree with the clues.
        Invalid puzzles raise ValueError without replacing the current game.
        """
        if not validate_board(new_board):
            raise ValueError("Invalid Sudoku board")

        # The GUI's Check button compares against one solution. A puzzle
        # with multiple solutions would give misleading feedback.
        number_of_solutions = count_solutions(new_board, limit=2)
        if number_of_solutions == 0:
            raise ValueError("Sudoku puzzle has no solution")
        if number_of_solutions != 1:
            raise ValueError("Sudoku puzzle must have exactly one solution")

        if solution is None:
            solved = solve_sudoku(new_board)
        else:
            solved = solution

        if (not validate_board(solved)
                or any(0 in row for row in solved)
                or any(new_board[r][c] != 0
                       and new_board[r][c] != solved[r][c]
                       for r in range(9) for c in range(9))):
            raise ValueError("Invalid solution for this puzzle")

        # The original puzzle, player's board and solution are independent.
        self.initial_board = [row[:] for row in new_board]
        self.solution = [row[:] for row in solved]
        self.restart()

    def get_value(self, row, col):
        """Return a cell's current value (0 = empty)."""
        if not _valid_cell(row, col):
            raise IndexError("Cell is outside the board")
        return self.board[row][col]

    def is_given(self, row, col):
        """Return True for a locked, pre-filled cell."""
        return _valid_cell(row, col) and self.initial_board[row][col] != 0

    def get_notes(self, row, col):
        """Return a copy of the pencil marks for a cell."""
        if not _valid_cell(row, col):
            raise IndexError("Cell is outside the board")
        return self.notes[row][col].copy()

    def _remember(self, row, col):
        """Save the cell's old value and notes for Undo."""
        self.history.append((row, col, self.board[row][col],
                             self.notes[row][col].copy()))

    def set_cell(self, row, col, value):
        """Set an editable cell to 0-9. Return True if a change was made.

        Incorrect guesses are permitted: Check and conflicts report them.
        Locked cells and invalid coordinates or values are never changed.
        """
        if not _valid_cell(row, col) or self.is_given(row, col):
            return False
        if type(value) is not int or not 0 <= value <= 9:
            return False
        if self.board[row][col] == value and not self.notes[row][col]:
            return False

        self._remember(row, col)
        self.board[row][col] = value
        self.notes[row][col].clear()
        return True

    def set_digit(self, row, col, digit):
        """GUI adapter: enter a digit from 1 to 9."""
        if not _valid_digit(digit):
            return False
        return self.set_cell(row, col, digit)

    def erase(self, row, col):
        """Clear an editable cell and its pencil marks."""
        return self.set_cell(row, col, 0)

    def toggle_note(self, row, col, digit):
        """Add or remove a pencil mark from an empty, editable cell."""
        if (not _valid_cell(row, col) or not _valid_digit(digit)
                or self.is_given(row, col) or self.board[row][col] != 0):
            return False

        self._remember(row, col)
        if digit in self.notes[row][col]:
            self.notes[row][col].remove(digit)
        else:
            self.notes[row][col].add(digit)
        return True

    def find_conflicts(self, row, col):
        """Return other cells with the same digit in this row/column/box."""
        if not _valid_cell(row, col):
            return []
        value = self.board[row][col]
        if value == 0:
            return []

        found = set()
        for c in range(9):
            if c != col and self.board[row][c] == value:
                found.add((row, c))
        for r in range(9):
            if r != row and self.board[r][col] == value:
                found.add((r, col))

        start_row = (row // 3) * 3
        start_col = (col // 3) * 3
        for r in range(start_row, start_row + 3):
            for c in range(start_col, start_col + 3):
                if (r, c) != (row, col) and self.board[r][c] == value:
                    found.add((r, c))

        return sorted(found)

    def conflicts(self):
        """Return every cell involved in a duplicate, including givens."""
        found = set()
        for r in range(9):
            for c in range(9):
                peers = self.find_conflicts(r, c)
                if peers:
                    found.add((r, c))
                    found.update(peers)
        return found

    def check(self):
        """Return incorrect, nonempty player cells and count the check."""
        self.check_count += 1
        return {(r, c)
                for r in range(9) for c in range(9)
                if not self.is_given(r, c)
                and self.board[r][c] != 0
                and self.board[r][c] != self.solution[r][c]}

    def hint(self, row, col):
        """Fill the correct value if a hint is available and useful."""
        if not _valid_cell(row, col) or self.is_given(row, col):
            return False
        if self.hint_limit is not None and self.hints_used >= self.hint_limit:
            return False
        if self.board[row][col] == self.solution[row][col]:
            return False

        if self.set_digit(row, col, self.solution[row][col]):
            self.hints_used += 1
            return True
        return False

    def undo(self):
        """Restore the last edited cell, including its pencil marks.

        Hint usage and Check counts are not refunded by Undo.
        """
        if not self.history:
            return False

        row, col, old_value, old_notes = self.history.pop()
        self.board[row][col] = old_value
        self.notes[row][col] = old_notes
        return True

    def restart(self):
        """Restore original clues and reset moves, notes and counters."""
        self.board = [row[:] for row in self.initial_board]
        self.notes = [[set() for _ in range(9)] for _ in range(9)]
        self.history = []
        self.hints_used = 0
        self.check_count = 0

    def is_valid_board(self):
        """Check the board's shape, digits, conflicts and original clues."""
        return (validate_board(self.board)
                and all(not self.is_given(r, c)
                        or self.board[r][c] == self.initial_board[r][c]
                        for r in range(9) for c in range(9)))

    def is_won(self):
        """Return True only when the entire board is solved correctly."""
        return (self.is_valid_board()
                and all(0 not in row for row in self.board)
                and self.board == self.solution)

    def is_solved(self):
        """GUI-compatible alias for is_won."""
        return self.is_won()


# Original puzzle data from the team's logic branch, unchanged.
# Move it to puzzle.py later only when the puzzle teammate is ready.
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
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ],
    "medium": [
        [0, 2, 0, 6, 0, 8, 0, 0, 0],
        [5, 8, 0, 0, 0, 9, 7, 0, 0],
        [0, 0, 0, 0, 4, 0, 0, 0, 0],
        [3, 7, 0, 0, 0, 0, 5, 0, 0],
        [6, 0, 0, 0, 0, 0, 0, 0, 4],
        [0, 0, 8, 0, 0, 0, 0, 1, 3],
        [0, 0, 0, 0, 2, 0, 0, 0, 0],
        [0, 0, 9, 8, 0, 0, 0, 3, 6],
        [0, 0, 0, 3, 0, 6, 0, 9, 0],
    ],
    "hard": [
        [0, 0, 0, 0, 0, 0, 0, 1, 2],
        [0, 0, 0, 0, 3, 5, 0, 0, 0],
        [0, 0, 0, 6, 0, 0, 0, 7, 0],
        [7, 0, 0, 0, 0, 0, 3, 0, 0],
        [0, 0, 0, 4, 0, 0, 8, 0, 0],
        [1, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 2, 0, 0, 0, 0],
        [0, 8, 0, 0, 0, 0, 0, 4, 0],
        [0, 5, 0, 0, 0, 0, 6, 0, 0],
    ],
}



def create_game(level):
    """Create an independent game for SudokuApp's game_factory(level)."""
    if type(level) is not str or level not in PUZZLES:
        raise ValueError("Unknown difficulty level")
    return SudokuGame(randomize_puzzle(PUZZLES[level]), level=level)
