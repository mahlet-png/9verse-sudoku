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

