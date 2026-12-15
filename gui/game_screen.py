

"""
game_screen.py - the main playing screen (grid, 1-9 pad, timer, buttons,
menu pop-up and win pop-up).

THE GUI <-> LOGIC CONTRACT
--------------------------
The GUI never decides what is legal; it asks a `game` object (written by the
logic/solver/puzzle teammates).  The `game` passed to GameScreen must offer:

    get_value(row, col)  -> int      0 = empty cell, otherwise 1..9
    is_given(row, col)   -> bool     True for locked, pre-filled cells
    get_notes(row, col)  -> set[int] pencil marks of a cell (may be empty)
    set_digit(row, col, d)           put digit d (1..9); replaces any digit
    erase(row, col)                  clear the digit (and notes) of a cell
    toggle_note(row, col, d)         add/remove pencil mark d
    conflicts()          -> set[(row, col)]  cells that duplicate a digit in
                                     their row/column/box (S5)
    check()              -> set[(row, col)]  player's cells that differ from
                                     the solution (S7)
    hint(row, col)       -> bool     fill the correct digit; False if refused
    undo()               -> bool     undo the last move; False if none
    restart()                        back to the givens only (S11)
    is_solved()          -> bool     board full and valid (S8)
    hints_used           -> int      attribute, shown under the Hint button

Rows and columns are 0-based.  The timer lives here (display only): it starts
with the first digit entered, pauses while the menu is open, stops on the win.
"""
import pygame

from .buttons import (WIDTH, HEIGHT, COLORS, TEXT, LEVELS, Button, load_image,
                      gradient_background, get_font, get_title_font, draw_text,
                      draw_panel)
from .grid import SudokuGrid

# ---- layout (pixels, 1280 x 720) ---------------------------------------
GRID_X, GRID_Y, CELL = 207, 64, 71            # 9 * 71 = 639 px board
PAD_X, PAD_Y, PAD_W, PAD_H = 74, GRID_Y, 72, 70
TIME_BOX = (912, 74, 286, 145)

# map keyboard keys to digits (top row and numeric keypad)
DIGIT_KEYS = {}
for _d in range(1, 10):
    DIGIT_KEYS[getattr(pygame, "K_%d" % _d)] = _d
    DIGIT_KEYS[getattr(pygame, "K_KP%d" % _d)] = _d
ERASE_KEYS = (pygame.K_BACKSPACE, pygame.K_DELETE, pygame.K_0, pygame.K_KP0)
ARROWS = {pygame.K_UP: (-1, 0), pygame.K_DOWN: (1, 0),
          pygame.K_LEFT: (0, -1), pygame.K_RIGHT: (0, 1)}


def format_time(ms):
    seconds = ms // 1000
    return "%02d:%02d" % divmod(seconds, 60)


class GameScreen:
    def __init__(self, app, level, game):
        self.app = app
        self.level = level                       # "easy" / "medium" / "hard"
        self.game = game
        self.background = load_image("background.png", (WIDTH, HEIGHT),
                                     alpha=False) or gradient_background()
        self.grid = SudokuGrid(GRID_X, GRID_Y, CELL)

        self.selected = None                     # (row, col) or None
        self.note_mode = False
        self.wrong = set()                       # cells marked by Check
        self.conflicts = set()
        self.elapsed_ms = 0
        self.timer_running = False
        self.finished = False
        self.overlay = None                      # None / "menu" / "win"

        self._build_buttons()

    def _build_buttons(self):
        self.pad_buttons = []
        for digit in range(1, 10):
            rect = (PAD_X, PAD_Y + (digit - 1) * CELL, PAD_W, PAD_H)
            self.pad_buttons.append(
                Button(rect, str(digit), lambda d=digit: self._enter_digit(d),
                       font_size=34, accent_color=COLORS["accent"]))

        right_x = 912
        actions = [
            ("Erase", 235, lambda: self._erase()),
            ("Hint", 305, lambda: self._hint()),
            ("Undo", 375, lambda: self.game.undo()),
            ("Check", 445, lambda: self._check()),
            ("Restart", 515, lambda: self._restart()),
        ]
        self.action_buttons = [
            Button((right_x, y, 286, 52), label, callback, font_size=24,
                   accent_color=COLORS["accent"])
            for label, y, callback in actions
        ]
        self.menu_button = Button((1138, 14, 100, 44), "Menu",
                                  lambda: self._open_overlay("menu"), font_size=20,
                                  accent_color=COLORS["accent"])

        self.menu_buttons = [
            Button((490, 330, 300, 64), "Resume",
                   lambda: self._open_overlay(None), font_size=28,
                   accent_color=COLORS["accent"]),
            Button((490, 410, 300, 64), "Back to levels",
                   lambda: self.app.goto("levels"), font_size=28,
                   accent_color=COLORS["accent"]),
        ]
        self.win_buttons = [
            Button((490, 390, 300, 64), "Play again",
                   lambda: self.app.start_game(self.level), font_size=28,
                   accent_color=COLORS["accent"]),
            Button((490, 470, 300, 64), "Choose level",
                   lambda: self.app.goto("levels"), font_size=28,
                   accent_color=COLORS["accent"]),
        ]

    def _open_overlay(self, overlay):
        self.overlay = overlay
        self.timer_running = (overlay is None and not self.finished
                              and self.elapsed_ms > 0)

    def _selected_editable(self):
        if self.selected is None:
            return False
        row, col = self.selected
        return not self.game.is_given(row, col)

    def _enter_digit(self, digit):
        if self.overlay is not None or not self._selected_editable():
            return
        row, col = self.selected
        if self.note_mode:
            self.game.toggle_note(row, col, digit)
        else:
            self.game.set_digit(row, col, digit)
        self.timer_running = True
        self.wrong = set()
        self.conflicts = set()
        self._finish_if_solved()

    def _erase(self):
        if self.overlay is None and self._selected_editable():
            row, col = self.selected
            self.game.erase(row, col)
            self.wrong = set()
            self.conflicts = set()

    def _toggle_note_mode(self):
        self.note_mode = not self.note_mode

    def _hint(self):
        if self.overlay is None and self.selected is not None:
            self.game.hint(*self.selected)
            self.timer_running = True
            self._finish_if_solved()

    def _check(self):
        if hasattr(self.game, "check"):
            self.wrong = set(self.game.check())
        self.conflicts = set(self.game.conflicts())

    def _restart(self):
        self.game.restart()
        self.selected = None
        self.wrong = set()
        self.conflicts = set()
        self.elapsed_ms = 0
        self.timer_running = False
        self.finished = False
        self.overlay = None

    def _finish_if_solved(self):
        if self.game.is_solved():
            self.finished = True
            self.timer_running = False
            self.overlay = "win"

    def handle_event(self, event):
        if self.overlay == "menu":
            for button in self.menu_buttons:
                if button.handle_event(event):
                    return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self._open_overlay(None)
            return

        if self.overlay == "win":
            for button in self.win_buttons:
                if button.handle_event(event):
                    return
            return

        if self.menu_button.handle_event(event):
            return
        for button in self.action_buttons:
            if button.handle_event(event):
                return
        for button in self.pad_buttons:
            if button.handle_event(event):
                return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            cell = self.grid.cell_at(event.pos)
            if cell is not None:
                self.selected = cell
                self.timer_running = True

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._open_overlay("menu")
                return
            if event.key in DIGIT_KEYS:
                self._enter_digit(DIGIT_KEYS[event.key])
            elif event.key in ERASE_KEYS:
                self._erase()
            elif event.key in ARROWS:
                dr, dc = ARROWS[event.key]
                row, col = self.selected or (0, 0)
                self.selected = ((row + dr) % 9, (col + dc) % 9)
            elif event.key in (pygame.K_n, pygame.K_N):
                self._toggle_note_mode()

    def update(self, dt):
        if self.timer_running:
            self.elapsed_ms += dt

    def draw(self, surf):
        surf.blit(self.background, (0, 0))
        pygame.draw.rect(surf, COLORS["navy_dark"], (912, 74, 286, 145),
                         border_radius=18)
        draw_text(surf, TEXT["time"], get_font(24), COLORS["button_active"],
                  center=(1055, 105))
        draw_text(surf, format_time(self.elapsed_ms), get_font(52),
                  COLORS["white"], center=(1055, 160))

        self.grid.draw(surf, self.game, self.selected, self.wrong,
                       self.conflicts)
        self.menu_button.draw(surf)
        for button in self.pad_buttons:
            button.draw(surf)
        for button in self.action_buttons:
            button.draw(surf)

        if getattr(self.game, "hints_used", 0):
            draw_text(surf, "Hints: %d" % self.game.hints_used,
                      get_font(18), COLORS["button_active"], center=(1055, 690))

        if self.overlay == "menu":
            self._draw_overlay(surf, TEXT["menu_title"], self.menu_buttons)
        elif self.overlay == "win":
            self._draw_win_overlay(surf)

    def _draw_overlay(self, surf, title, buttons):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(COLORS["dim"])
        surf.blit(overlay, (0, 0))
        draw_panel(surf, (420, 220, 440, 320), COLORS["navy_dark"], 235, 24)
        draw_text(surf, title, get_title_font(48), COLORS["white"],
                  center=(640, 275))
        for button in buttons:
            button.draw(surf)

    def _draw_win_overlay(self, surf):
        self._draw_overlay(surf, TEXT["win_title"], self.win_buttons)
        draw_text(surf, TEXT["win_time"].format(time=format_time(self.elapsed_ms)),
                  get_font(24), COLORS["button_active"], center=(640, 350))