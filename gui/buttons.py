
"""
buttons.py - shared UI building blocks for every GUI screen.

Contains: window constants, the colour palette, UI texts, font/image helpers
and the reusable Button class.  No game rules live here (those belong to
logic.py / solver.py) - this file only knows how to draw and click things.
"""
import os
import random

import pygame

# ---------------------------------------------------------------- constants
WIDTH, HEIGHT = 1280, 720          # 16:9, same ratio as the design mock-ups
FPS = 60

# assets/ sits next to the gui/ folder:  9verse-sudoku/assets/...
_GUI_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.normpath(os.path.join(_GUI_DIR, "..", "assets"))

# (key used by the logic side, label shown on the button)
LEVELS = [
    ("easy", "Easy"),
    ("medium", "Medium"),
    ("hard", "Hard"),
]

# All visible wording lives here so the theme can be changed in one place.
TEXT = {
    "window_title": "9Verse Sudoku - Beihang",
    "welcome_prompt": "Click anywhere to begin your first semester",
    "level_title": "Choose your level",
    "level_hint": "Press 1, 2 or 3  -  Esc to go back",
    "back": "Back",
    "time": "TIME",
    "win_title": "Semester complete!",
    "win_time": "Solved in {time}",
    "win_hints": "Hints used: {n}",
    "menu_title": "Menu",
}

COLORS = {
    "navy": (54, 48, 128),            # normal empty cell / button fill
    "navy_dark": (36, 32, 98),        # given cells, panels
    "navy_light": (88, 82, 170),      # hover
    "peer": (68, 62, 144),            # row / column / box of the selection
    "selected": (112, 106, 214),
    "conflict": (192, 52, 84),        # duplicate digits (S5)
    "wrong": (226, 120, 32),          # cells marked by "Check" (S7)
    "white": (255, 255, 255),
    "gold": (255, 226, 128),          # player's own digits + highlights
    "text_dark": (36, 32, 98),
    "dim": (10, 8, 40, 175),          # translucent overlay behind pop-ups
    "purple": (196, 160, 255),
}


# ------------------------------------------------------------------- fonts
_font_cache = {}


def get_font(size, bold=False):
    """Clean, readable font used for digits and buttons."""
    key = ("ui", size, bold)
    if key not in _font_cache:
        custom = os.path.join(ASSET_DIR, "fonts", "ui.ttf")
        if os.path.isfile(custom):
            _font_cache[key] = pygame.font.Font(custom, size)
        else:
            _font_cache[key] = pygame.font.SysFont(
                "arial,helvetica,dejavusans", size, bold=bold)
    return _font_cache[key]


def get_title_font(size):
    """Hand-lettered looking font for titles (falls back to a normal one)."""
    key = ("title", size)
    if key not in _font_cache:
        custom = os.path.join(ASSET_DIR, "fonts", "title.ttf")
        if os.path.isfile(custom):
            _font_cache[key] = pygame.font.Font(custom, size)
        else:
            _font_cache[key] = pygame.font.SysFont(
                "segoeprint,chalkboard,comicsansms,arial", size, bold=True)
    return _font_cache[key]


def load_image(filename, size=None, alpha=True):
    path = os.path.join(ASSET_DIR, filename)
    if not os.path.isfile(path):
        return None
    image = pygame.image.load(path)
    image = image.convert_alpha() if alpha else image.convert()
    return image if size is None else pygame.transform.smoothscale(image, size)


def gradient_background():
    surf = pygame.Surface((WIDTH, HEIGHT))
    top = (15, 12, 52)
    bottom = (74, 66, 155)
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        pygame.draw.line(surf, color, (0, y), (WIDTH, y))
    return surf


def draw_text(surf, text, font, color, center=None, topleft=None):
    image = font.render(str(text), True, color)
    if center is not None:
        rect = image.get_rect(center=center)
    elif topleft is not None:
        rect = image.get_rect(topleft=topleft)
    else:
        rect = image.get_rect()
    surf.blit(image, rect)
    return rect


def draw_panel(surf, rect, color, alpha=255, radius=18):
    panel = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    pygame.draw.rect(panel, (*color[:3], alpha), panel.get_rect(), border_radius=radius)
    surf.blit(panel, (rect[0], rect[1]))


class Button:
    def __init__(self, rect, label="", callback=None, font_size=24,
                 caption=None, enabled=True, accent_color=COLORS["gold"]):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.callback = callback
        self.font = get_font(font_size)
        self.caption = caption
        self.enabled = enabled
        self.accent_color = accent_color
        self.hovered = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.enabled and self.rect.collidepoint(event.pos):
                if self.callback:
                    self.callback()
                return True
        return False

    def draw(self, surf):
        color = COLORS["navy_light"] if self.hovered else COLORS["navy"]
        if not self.enabled:
            color = COLORS["navy_dark"]
        pygame.draw.rect(surf, color, self.rect, border_radius=12)
        pygame.draw.rect(surf, self.accent_color, self.rect, 2, border_radius=12)
        if self.label:
            draw_text(surf, self.label, self.font, COLORS["white"],
                      center=self.rect.center)
        if self.caption:
            draw_text(surf, self.caption, get_font(14), self.accent_color,
                      center=(self.rect.centerx, self.rect.bottom - 18))
