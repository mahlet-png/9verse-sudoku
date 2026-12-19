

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

Rows and columns are 0-based. The 15-minute countdown starts with the first
board interaction, pauses while the menu is open, and stops on the win.
"""
import random

import pygame

from .buttons import (WIDTH, HEIGHT, COLORS, TEXT, LEVELS, Button, load_image,
                      gradient_background, get_font, get_title_font, draw_text,
                      draw_panel, draw_aircraft)
from .grid import SudokuGrid

# ---- layout (pixels, 1280 x 720) ---------------------------------------
GRID_X, GRID_Y, CELL = 207, 64, 71            # 9 * 71 = 639 px board
PAD_X, PAD_Y, PAD_W, PAD_H = 74, GRID_Y, 72, 70
TIME_BOX = (944, 70, 250, 118)
GAME_TIME_LIMIT_MS = 15 * 60 * 1000
CLASS_BREAK_MS = 45 * 60 * 1000
HINT_LIMITS = {"easy": 10, "medium": 5, "hard": 2}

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
        self.background = load_image("Theme/Background/BGImg.png", (WIDTH, HEIGHT),
                                     alpha=False) or gradient_background()
        self.grid = SudokuGrid(GRID_X, GRID_Y, CELL)

        self.selected = None                     # (row, col) or None
        self.note_mode = False
        self.wrong = set()                       # cells marked by Check
        self.conflicts = set()
        self.elapsed_ms = 0
        self.timer_running = False
        self.time_limit_reached = False
        self.class_break_remaining_ms = CLASS_BREAK_MS
        self.finished = False
        self.overlay = None                      # None / menu / win / almost
        self.confetti = []

        self._build_buttons()

    def _build_buttons(self):
        self.pad_buttons = []
        for digit in range(1, 10):
            rect = (PAD_X, PAD_Y + (digit - 1) * CELL, PAD_W, PAD_H)
            self.pad_buttons.append(
                Button(rect, str(digit), lambda d=digit: self._enter_digit(d),
                       font_size=32, accent_color=COLORS["accent"]))

        right_x = TIME_BOX[0]
        self.hint_button = Button(
            (right_x, 322, TIME_BOX[2], 46), "Hint", self._hint, font_size=22,
            enabled=self._hints_remaining() > 0,
            accent_color=COLORS["accent"])
        self.action_buttons = [
            Button((right_x, 210, TIME_BOX[2], 46), "Erase", self._erase,
                   font_size=22, accent_color=COLORS["accent"]),
            self.hint_button,
            Button((right_x, 266, TIME_BOX[2], 46), "Note", self._toggle_note_mode,
                   font_size=22, accent_color=COLORS["accent"]),
            Button((right_x, 378, TIME_BOX[2], 46), "Undo", self.game.undo,
                   font_size=22, accent_color=COLORS["accent"]),
            Button((right_x, 434, TIME_BOX[2], 46), "Check", self._check,
                   font_size=22, accent_color=COLORS["accent"]),
            Button((right_x, 490, TIME_BOX[2], 46), "Restart", self._restart,
                   font_size=22, accent_color=COLORS["accent"]),
            Button((right_x, 546, TIME_BOX[2], 46), "Complete", self._complete,
                   font_size=22, accent_color=COLORS["accent"]),
        ]
        self.menu_button = Button((1150, 14, 90, 42), "Menu",
                                  lambda: self._open_overlay("menu"), font_size=18,
                                  accent_color=COLORS["accent"])

        self.menu_buttons = [
            Button((505, 330, 270, 54), "Resume",
                   lambda: self._open_overlay(None), font_size=24,
                   accent_color=COLORS["accent"]),
            Button((505, 398, 270, 54), "Back to levels",
                   lambda: self.app.goto("levels"), font_size=24,
                   accent_color=COLORS["accent"]),
        ]
        win_actions = []
        level_keys = [key for key, _label in LEVELS]
        level_index = level_keys.index(self.level) if self.level in level_keys else -1
        if 0 <= level_index < len(level_keys) - 1:
            next_level = level_keys[level_index + 1]
            win_actions.append(
                (TEXT["next_level"],
                 lambda level=next_level: self.app.start_game(level)))
        win_actions.extend([
            ("Play again", lambda: self.app.start_game(self.level)),
            ("Choose level", lambda: self.app.goto("levels")),
        ])
        button_top = 550 if self.level == "hard" else 360
        self.win_buttons = [
            Button((480, button_top + index * 58, 320, 48), label, callback,
                   font_size=21, accent_color=COLORS["accent"])
            for index, (label, callback) in enumerate(win_actions)
        ]
        self.almost_buttons = [
            Button((500, 395, 280, 54), TEXT["try_again"],
                   lambda: self._open_overlay(None), font_size=24,
                   accent_color=COLORS["accent"]),
        ]
        self.class_buttons = [
            Button((460, 340, 360, 54), TEXT["skip_class"],
                   self._skip_class, font_size=19,
                   accent_color=COLORS["accent"]),
            Button((460, 410, 360, 54), TEXT["play_after_class"],
                   self._start_class_break, font_size=19,
                   accent_color=COLORS["accent"]),
        ]

    def _open_overlay(self, overlay):
        self.overlay = overlay
        self.timer_running = (overlay is None and not self.finished
                              and self.elapsed_ms > 0)

    def _skip_class(self):
        self.overlay = None
        self.timer_running = not self.finished

    def _start_class_break(self):
        self.class_break_remaining_ms = CLASS_BREAK_MS
        self.timer_running = False
        self.overlay = "class_break"

    def _hints_remaining(self):
        limit = HINT_LIMITS.get(self.level, 0)
        used = getattr(self.game, "hints_used", 0)
        return max(0, limit - used)

    def _update_hint_button(self):
        self.hint_button.enabled = self._hints_remaining() > 0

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

    def _erase(self):
        if self.overlay is None and self._selected_editable():
            row, col = self.selected
            self.game.erase(row, col)
            self.wrong = set()
            self.conflicts = set()

    def _toggle_note_mode(self):
        self.note_mode = not self.note_mode

    def _hint(self):
        if (self.overlay is None and self.selected is not None
                and self._hints_remaining() > 0):
            self.game.hint(*self.selected)
            self.timer_running = True
            self._update_hint_button()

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
        self.time_limit_reached = False
        self.class_break_remaining_ms = CLASS_BREAK_MS
        self.finished = False
        self.overlay = None
        self._update_hint_button()

    def _complete(self):
        if self.overlay is not None:
            return

        self.wrong = set(self.game.check())
        self.conflicts = set(self.game.conflicts())
        if self.game.is_solved() and not self.wrong and not self.conflicts:
            self.finished = True
            self.timer_running = False
            self.overlay = "win"
            self._start_confetti()
        else:
            self.timer_running = False
            self.overlay = "almost"

    def _start_confetti(self):
        colors = [
            (255, 215, 0), (255, 95, 109), (89, 218, 162),
            (113, 183, 255), COLORS["white"],
        ]
        self.confetti = [
            {
                "x": random.randrange(WIDTH),
                "y": random.randrange(-HEIGHT, HEIGHT),
                "speed": random.uniform(100, 260),
                "drift": random.uniform(-35, 35),
                "size": random.randint(4, 8),
                "color": random.choice(colors),
            }
            for _ in range(110)
        ]

    def _update_confetti(self, dt):
        for piece in self.confetti:
            piece["x"] += piece["drift"] * dt / 1000
            piece["y"] += piece["speed"] * dt / 1000
            if piece["y"] > HEIGHT:
                piece["x"] = random.randrange(WIDTH)
                piece["y"] = -random.randrange(10, 100)

    def handle_event(self, event):
        if self.app.mute_button.handle_event(event):
            return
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

        if self.overlay == "almost":
            for button in self.almost_buttons:
                if button.handle_event(event):
                    return
            return

        if self.overlay == "class":
            for button in self.class_buttons:
                if button.handle_event(event):
                    return
            return
        if self.overlay == "class_break":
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
            elif event.key == pygame.K_n:
                self._toggle_note_mode()

    def update(self, dt):
        if self.overlay == "win":
            self._update_confetti(dt)
        if self.overlay == "class_break":
            self.class_break_remaining_ms = max(
                0, self.class_break_remaining_ms - dt)
            if self.class_break_remaining_ms == 0:
                self.overlay = None
                self.timer_running = not self.finished
        elif self.timer_running:
            if self.time_limit_reached:
                self.elapsed_ms += dt
            else:
                self.elapsed_ms = min(self.elapsed_ms + dt, GAME_TIME_LIMIT_MS)
                if self.elapsed_ms >= GAME_TIME_LIMIT_MS:
                    self.time_limit_reached = True
                    self.timer_running = False
                    self.overlay = "class"

    def draw(self, surf):
        if self.overlay == "class_break":
            self._draw_class_break(surf)
            return

        surf.blit(self.background, (0, 0))
        draw_aircraft(surf)
        time_x, time_y, time_width, _ = TIME_BOX
        time_center = time_x + time_width // 2
        pygame.draw.rect(surf, COLORS["navy_dark"], TIME_BOX, border_radius=16)
        draw_text(surf, TEXT["time"], get_font(20), COLORS["button_active"],
                  center=(time_center, time_y + 27))
        shown_time_ms = (self.elapsed_ms if self.time_limit_reached
                         else GAME_TIME_LIMIT_MS - self.elapsed_ms)
        draw_text(surf, format_time(shown_time_ms), get_font(44),
                  COLORS["white"], center=(time_center, time_y + 76))

        self.grid.draw(surf, self.game, self.selected, self.wrong,
                       self.conflicts)
        self.app.mute_button.draw(surf)
        self.menu_button.draw(surf)
        for button in self.pad_buttons:
            button.draw(surf)
        for button in self.action_buttons:
            button.draw(surf)

        draw_text(surf, TEXT["hints_remaining"].format(
            n=self._hints_remaining()), get_font(16),
            COLORS["button_active"], center=(time_center, 610))

        if self.overlay == "menu":
            self._draw_overlay(surf, TEXT["menu_title"], self.menu_buttons)
        elif self.overlay == "win":
            self._draw_win_overlay(surf)
        elif self.overlay == "almost":
            self._draw_overlay(surf, TEXT["almost_title"],
                               self.almost_buttons)
        elif self.overlay == "class":
            self._draw_class_overlay(surf)

    def _draw_overlay(self, surf, title, buttons):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(COLORS["dim"])
        surf.blit(overlay, (0, 0))
        draw_panel(surf, (430, 220, 420, 290), COLORS["navy_dark"], 235, 22)
        draw_text(surf, title, get_title_font(44), COLORS["white"],
                  center=(640, 270))
        for button in buttons:
            button.draw(surf)

    def _draw_win_overlay(self, surf):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(COLORS["dim"])
        surf.blit(overlay, (0, 0))
        for piece in self.confetti:
            size = piece["size"]
            pygame.draw.rect(surf, piece["color"],
                             (round(piece["x"]), round(piece["y"]),
                              size, size * 2))

        if self.level == "hard":
            draw_panel(surf, (340, 80, 600, 600), COLORS["navy_dark"],
                       245, 24)
            draw_text(surf, TEXT["victory_title"], get_title_font(52),
                      COLORS["white"], center=(640, 135))
            draw_text(surf, TEXT["win_time"].format(
                time=format_time(self.elapsed_ms)), get_font(24),
                COLORS["button_active"], center=(640, 195))
            self._draw_trophy(surf)
            draw_text(surf, TEXT["issued_from"], get_font(22),
                      COLORS["white"], center=(640, 520))
        else:
            draw_panel(surf, (340, 125, 600, 470), COLORS["navy_dark"],
                       245, 24)
            draw_text(surf, TEXT["victory_title"], get_title_font(52),
                      COLORS["white"], center=(640, 205))
            draw_text(surf, TEXT["win_time"].format(
                time=format_time(self.elapsed_ms)), get_font(24),
                COLORS["button_active"], center=(640, 270))

        for button in self.win_buttons:
            button.draw(surf)

    def _draw_trophy(self, surf):
        gold = (246, 190, 54)
        pygame.draw.ellipse(surf, gold, (510, 250, 100, 112), 15)
        pygame.draw.ellipse(surf, gold, (670, 250, 100, 112), 15)
        pygame.draw.polygon(surf, gold, [
            (550, 235), (730, 235), (710, 350), (675, 390),
            (605, 390), (570, 350),
        ])
        pygame.draw.rect(surf, gold, (620, 390, 40, 55))
        pygame.draw.rect(surf, gold, (585, 435, 110, 18))
        pygame.draw.rect(surf, gold, (570, 453, 140, 20))
        draw_text(surf, TEXT["trophy_title"], get_font(22),
                  (123, 75, 15), center=(640, 314))
        draw_text(surf, TEXT["trophy_title"], get_font(22),
                  (255, 225, 145), center=(640, 312))

    def _draw_class_overlay(self, surf):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(COLORS["dim"])
        surf.blit(overlay, (0, 0))
        draw_panel(surf, (360, 165, 560, 390), COLORS["navy_dark"], 245, 24)
        draw_text(surf, TEXT["class_title"], get_title_font(48),
                  COLORS["white"], center=(640, 245))
        for button in self.class_buttons:
            button.draw(surf)

    def _draw_class_break(self, surf):
        surf.fill(COLORS["navy_dark"])
        draw_aircraft(surf)
        self.app.mute_button.draw(surf)
        draw_text(surf, TEXT["class_break_title"], get_title_font(50),
                  COLORS["white"], center=(WIDTH // 2, 190))
        draw_text(surf, format_time(self.class_break_remaining_ms),
                  get_font(96), COLORS["white"], center=(WIDTH // 2, 355))
        draw_text(surf, TEXT["class_break_message"], get_font(24),
                  COLORS["button_active"], center=(WIDTH // 2, 500))


class LevelScreen:
    """Choose a Sudoku level before starting a game."""

    def __init__(self, app):
        self.app = app
        self.background = load_image("Theme/Background/HSImg.png", (WIDTH, HEIGHT),
                                     alpha=False)
        if self.background is None:
            self.background = gradient_background()

        width, height, gap = 380, 96, 24
        left = (WIDTH - width) // 2
        top = 230
        self.level_buttons = []
        for i, (key, label) in enumerate(LEVELS):
            rect = (left, top + i * (height + gap), width, height)
            self.level_buttons.append(
                Button(rect, label, lambda k=key: self.app.start_game(k),
                       font_size=36, accent_color=COLORS["accent"]))
        self.back_button = Button((40, HEIGHT - 76, 136, 50), TEXT["back"],
                                  lambda: self.app.goto("welcome"), 24,
                                  accent_color=COLORS["accent"])
        self.buttons = self.level_buttons + [self.back_button]

    def handle_event(self, event):
        if self.app.mute_button.handle_event(event):
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.app.goto("welcome")
                return
            for i, key in enumerate((pygame.K_1, pygame.K_2, pygame.K_3)):
                if event.key in (key, pygame.K_KP1 + i):
                    self.app.start_game(LEVELS[i][0])
                    return
        for button in self.buttons:
            if button.handle_event(event):
                return

    def update(self, dt):
        pass

    def draw(self, surf):
        surf.blit(self.background, (0, 0))
        draw_aircraft(surf)
        self.app.mute_button.draw(surf)
        draw_panel(surf, (WIDTH // 2 - 300, 72, 600, 112), COLORS["navy_dark"],
                   alpha=200)
        draw_text(surf, TEXT["level_title"], get_title_font(52),
                  COLORS["white"], center=(WIDTH // 2, 112))
        draw_text(surf, TEXT["level_hint"], get_font(20), COLORS["button_active"],
                  center=(WIDTH // 2, 161))
        for button in self.buttons:
            button.draw(surf)