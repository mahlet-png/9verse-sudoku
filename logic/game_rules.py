def _is_valid_board(board):
    if not isinstance(board, list) or len(board) != 9:
        return False

    for row in board:
        if not isinstance(row, list) or len(row) != 9:
            return False
        if any(type(value) is not int or not 0 <= value <= 9
               for value in row):
            return False
        values = [value for value in row if value != 0]
        if len(values) != len(set(values)):
            return False

    for col in range(9):
        values = [board[row][col] for row in range(9)
                  if board[row][col] != 0]
        if len(values) != len(set(values)):
            return False

    for box_row in range(0, 9, 3):
        for box_col in range(0, 9, 3):
            values = [
                board[row][col]
                for row in range(box_row, box_row + 3)
                for col in range(box_col, box_col + 3)
                if board[row][col] != 0
            ]
            if len(values) != len(set(values)):
                return False

    return True


def is_safe(board, row, col, number):
    if number in board[row]:
        return False

    if any(board[r][col] == number for r in range(9)):
        return False

    box_row = (row // 3) * 3
    box_col = (col // 3) * 3
    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            if board[r][c] == number:
                return False

    return True


def _find_empty(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                return row, col
    return None


def _backtrack(board):
    empty = _find_empty(board)
    if empty is None:
        return True

    row, col = empty
    for number in range(1, 10):
        if is_safe(board, row, col, number):
            board[row][col] = number
            if _backtrack(board):
                return True
            board[row][col] = 0

    return False


def solve_sudoku(board):
    if not _is_valid_board(board):
        return None

    solution = [row[:] for row in board]
    if _backtrack(solution):
        return solution
    return None


class SudokuGame:
    def __init__(self, initial_board, solution=None):
        self.check_count = 0
        self.load_puzzle(initial_board, solution)

    def is_given(self, row, col):
        return self.initial_board[row][col] != 0

    def set_cell(self, row, col, value):
        if not (0 <= row < 9 and 0 <= col < 9):
            return False

        if self.is_given(row, col):
            return False

        if type(value) is not int or not 0 <= value <= 9:
            return False

        self.board[row][col] = value
        return True

    def find_conflicts(self, row, col):
        if not (0 <= row < 9 and 0 <= col < 9):
            return []

        value = self.board[row][col]
        if value == 0:
            return []

        conflicts = set()

        for other_col in range(9):
            if other_col != col and self.board[row][other_col] == value:
                conflicts.add((row, other_col))

        for other_row in range(9):
            if other_row != row and self.board[other_row][col] == value:
                conflicts.add((other_row, col))

        box_row = (row // 3) * 3
        box_col = (col // 3) * 3
        for other_row in range(box_row, box_row + 3):
            for other_col in range(box_col, box_col + 3):
                if ((other_row, other_col) != (row, col)
                        and self.board[other_row][other_col] == value):
                    conflicts.add((other_row, other_col))

        return sorted(conflicts)

    def is_valid_board(self):
        return _is_valid_board(self.board)

    def is_won(self):
        return self.board == self.solution and self.is_valid_board()

    def check(self):
        # Compte le nombre de vérifications effectuées par le joueur.
        self.check_count += 1

        return [
            (row, col)
            for row in range(9)
            for col in range(9)
            if self.board[row][col] != 0
            and self.board[row][col] != self.solution[row][col]
        ]

    def restart(self):
        self.board = [row[:] for row in self.initial_board]
        self.check_count = 0

    def load_puzzle(self, new_board, solution=None):
        if not _is_valid_board(new_board):
            raise ValueError("Puzzle must be a valid 9x9 Sudoku board")

        initial = [row[:] for row in new_board]
        if solution is None:
            solution = solve_sudoku(initial)

        if (solution is None
                or not _is_valid_board(solution)
                or any(value == 0 for row in solution for value in row)):
            raise ValueError("Puzzle must have a valid solution")

        if any(
            initial[row][col] != 0
            and initial[row][col] != solution[row][col]
            for row in range(9)
            for col in range(9)
        ):
            raise ValueError("Solution does not match the puzzle")

        self.initial_board = initial
        self.board = [row[:] for row in initial]
        self.solution = [row[:] for row in solution]
        self.check_count = 0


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

