class SudokuGame:
   
    def __init__(self, initial_board):
        self.initial_board = [row[:] for row in initial_board]
        self.board = [row[:] for row in initial_board]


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
    """Retourne True si placer `num` en (row, col) est autorisé dans `board`."""
    # 1. Vérifier la ligne `row`
    for c in range(9):
        if board[row][c] == num:
            return False

    # 2. Vérifier la colonne `col`
    for r in range(9):
        if board[r][col] == num:
            return False

    # 3. Vérifier le bloc 3x3 correspondant
    box_row_start = (row // 3) * 3
    box_col_start = (col // 3) * 3
    for r in range(box_row_start, box_row_start + 3):
        for c in range(box_col_start, box_col_start + 3):
            if board[r][c] == num:
                return False

    return True