class SudokuGame:
   
    def __init__(self, initial_board):
        self.initial_board = [row[:] for row in initial_board]
        self.board = [row[:] for row in initial_board]
        self.solution = None
        self.check_count = 0


def is_given(self, row, col):
    return self.initial_board[row][col] != 0


def set_cell(self, row, col, value):
        if not (0 <= row < 9 and 0 <= col < 9):
            return False

        if self.is_given(row, col):
            return False

       
        if value not in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9):
            return False

        
        self.board[row][col] = value
        return True


def find_conflicts(self, row, col):
    if not (0 <= row < 9 and 0 <= col < 9):
        return []

val = self.board[row][col]
if val == 0:
    return []

conflicts = []

for c in range(9):
    if c != col and self.board[row][c] == val:
        conflicts.append((row, c))


for r in range(9):
    if r != row and self.board[r][col] == val:
        if (r, col) not in conflicts:
            conflicts.append((r, col))

 
box_row_start = (row // 3) * 3
box_col_start = (col // 3) * 3
for r in range(box_row_start, box_row_start + 3):
    for c in range(box_col_start, box_col_start + 3):
        if (r, c) != (row, col) and self.board[r][c] == val:
            if (r, c) not in conflicts:
                conflicts.append((r, c))

return conflicts



def is_valid_board(self):
    for r in range(9):
        for c in range(9):
            if self.find_conflicts(r, c):
                    return False
        return True


def is_won(self):

        for r in range(9):
            for c in range(9):
                
                if self.board[r][c] == 0:
                    return False

        
        return self.is_valid_board()



self.solution = [row[:] for row in solution] if solution else None
        self.check_count = 0
# I added a count that shows how many times the user has checked their solution.
# This is used to tell the user how much aid he needed to complete the puzzle.
# It also helps to prevent the user from checking their solution too many times, wich could be considerated as cheating.


def check(self):
       
        self.check_count += 1

        if self.solution is None:
            return []

        wrong_cells = []

        for r in range(9):
            for c in range(9):
                val = self.board[r][c]
                if val != 0 and val != self.solution[r][c]:
                    wrong_cells.append((r, c))

        return wrong_cells


def is_safe(board, row, col, num):

    for c in range(9):
        if board[row][c] == num:
            return False

    for r in range(9):
        if board[r][col] == num:
            return False

    box_row_start = (row // 3) * 3
    box_col_start = (col // 3) * 3
    for r in range(box_row_start, box_row_start + 3):
        for c in range(box_col_start, box_col_start + 3):
            if board[r][c] == num:
                return False

    return True


def _find_empty(board):
   
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                return (r, c)
    return None


def _backtrack(board):
    
    empty = _find_empty(board)
    
    if empty is None:
        return True

    row, col = empty

    for num in range(1, 10):
        if is_safe(board, row, col, num):
            board[row][col] = num  

            if _backtrack(board):  
                return True

            board[row][col] = 0   

    return False  


def solve_sudoku(board):
   
    grid = [row[:] for row in board]

    
    for r in range(9):
        for c in range(9):
            val = grid[r][c]
            if val != 0:
                grid[r][c] = 0  
                if not is_safe(grid, r, c, val):
                    return None
                grid[r][c] = val

    if _backtrack(grid):
        return grid
    return None

def restart(self):
       
        self.board = [row[:] for row in self.initial_board]
        self.check_count = 0

def load_puzzle(self, new_board, solution=None):
       
        self.initial_board = [row[:] for row in new_board]
        self.board = [row[:] for row in new_board]

        if solution is not None:
            self.solution = [row[:] for row in solution]
        else:
            self.solution = solve_sudoku(new_board)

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

