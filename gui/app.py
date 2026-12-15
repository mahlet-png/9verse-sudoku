import pygame

from .buttons import FPS, HEIGHT, TEXT, WIDTH
from .game_screen import GameScreen
from .level_screen import LevelScreen
from .welcome_screen import WelcomeScreen


class DemoGame:
    """Minimal playable game used until the logic/puzzle team is connected."""

    PUZZLE = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ]

    SOLUTION = [
        [5, 3, 4, 6, 7, 8, 9, 1, 2],
        [6, 7, 2, 1, 9, 5, 3, 4, 8],
        [1, 9, 8, 3, 4, 2, 5, 6, 7],
        [8, 5, 9, 7, 6, 1, 4, 2, 3],
        [4, 2, 6, 8, 5, 3, 7, 9, 1],
        [7, 1, 3, 9, 2, 4, 8, 5, 6],
        [9, 6, 1, 5, 3, 7, 2, 8, 4],
        [2, 8, 7, 4, 1, 9, 6, 3, 5],
        [3, 4, 5, 2, 8, 6, 1, 7, 9],
    ]

    def __init__(self):
        self.board = [row[:] for row in self.PUZZLE]
        self.given = [[value != 0 for value in row] for row in self.PUZZLE]
        self.notes = [[set() for _ in range(9)] for _ in range(9)]
        self.history = []
        self.hints_used = 0

    def get_value(self, row, col):
        return self.board[row][col]

    def is_given(self, row, col):
        return self.given[row][col]

    def get_notes(self, row, col):
        return self.notes[row][col]

    def set_digit(self, row, col, digit):
        if self.given[row][col]:
            return
        self.history.append((row, col, self.board[row][col], set(self.notes[row][col])))
        self.board[row][col] = digit
        self.notes[row][col].clear()

    def erase(self, row, col):
        if self.given[row][col]:
            return
        self.history.append((row, col, self.board[row][col], set(self.notes[row][col])))
        self.board[row][col] = 0
        self.notes[row][col].clear()

    def toggle_note(self, row, col, digit):
        if self.given[row][col]:
            return
        if digit in self.notes[row][col]:
            self.notes[row][col].remove(digit)
        else:
            self.notes[row][col].add(digit)

    def conflicts(self):
        found = set()
        for row in range(9):
            found.update(self._duplicates([(row, col) for col in range(9)]))
        for col in range(9):
            found.update(self._duplicates([(row, col) for row in range(9)]))
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                found.update(self._duplicates([
                    (row, col)
                    for row in range(box_row, box_row + 3)
                    for col in range(box_col, box_col + 3)
                ]))
        return found

    def _duplicates(self, cells):
        values = {}
        for row, col in cells:
            value = self.board[row][col]
            if value:
                values.setdefault(value, []).append((row, col))
        return {cell for cells_for_value in values.values()
                if len(cells_for_value) > 1 for cell in cells_for_value}

    def check(self):
        return {(row, col) for row in range(9) for col in range(9)
                if not self.given[row][col] and self.board[row][col]
                and self.board[row][col] != self.SOLUTION[row][col]}

    def hint(self, row, col):
        if self.given[row][col]:
            return False
        self.history.append((row, col, self.board[row][col], set(self.notes[row][col])))
        self.board[row][col] = self.SOLUTION[row][col]
        self.notes[row][col].clear()
        self.hints_used += 1
        return True

    def undo(self):
        if not self.history:
            return False
        row, col, value, notes = self.history.pop()
        self.board[row][col] = value
        self.notes[row][col] = notes
        return True

    def restart(self):
        self.board = [row[:] for row in self.PUZZLE]
        self.notes = [[set() for _ in range(9)] for _ in range(9)]
        self.history = []
        self.hints_used = 0

    def is_solved(self):
        return all(self.board[row][col] == self.SOLUTION[row][col]
                   for row in range(9) for col in range(9))


class SudokuApp:
    def __init__(self, game_factory=None):
        pygame.init()
        pygame.display.set_caption(TEXT["window_title"])
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.game_factory = game_factory or (lambda level: DemoGame())
        self.screen_name = "welcome"
        self.current = WelcomeScreen(self)
        self.running = True

    def goto(self, name):
        self.screen_name = name
        if name == "welcome":
            self.current = WelcomeScreen(self)
        elif name == "levels":
            self.current = LevelScreen(self)

    def start_game(self, level):
        game = self.game_factory(level)
        self.screen_name = "game"
        self.current = GameScreen(self, level, game)

    def quit(self):
        self.running = False

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.quit()
                else:
                    self.current.handle_event(event)
            self.current.update(dt)
            self.current.draw(self.screen)
            pygame.display.flip()
        pygame.quit()
