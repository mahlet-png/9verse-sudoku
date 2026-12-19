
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
_PROJECT_DIR = os.path.dirname(_GUI_DIR)
ASSET_DIR = os.path.normpath(os.path.join(_GUI_DIR, "..", "assets"))
AUDIO_DIR = os.path.normpath(os.path.join(_PROJECT_DIR, "audio"))
_click_sound = None
_muted = False


def is_muted():
    """Return whether application sounds are muted."""
    return _muted


def toggle_mute():
    """Toggle all application sounds and return the new muted state."""
    global _muted
    _muted = not _muted

    try:
        if _muted:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()
    except (AttributeError, pygame.error):
        pass

    return _muted


def start_bgm():
    """Start the background music loop, respecting the mute state."""
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()

        path = os.path.join(AUDIO_DIR, "BGM.mp3")
        if not os.path.isfile(path):
            return

        pygame.mixer.music.load(path)
        pygame.mixer.music.play(loops=-1)
        if _muted:
            pygame.mixer.music.pause()
    except (AttributeError, pygame.error, OSError):
        pass


def stop_bgm():
    """Stop the background music."""
    try:
        pygame.mixer.music.stop()
    except (AttributeError, pygame.error):
        pass


def play_click():
    """Play the button click sound, safely ignoring unavailable audio."""
    global _click_sound

    if _muted:
        return

    try:
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()

        if _click_sound is None:
            path = os.path.join(AUDIO_DIR, "click.mp3")
            if not os.path.isfile(path):
                return
            _click_sound = pygame.mixer.Sound(path)

        _click_sound.play()
    except (AttributeError, pygame.error, OSError):
        pass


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
    "class_title": "Time for class",
    "skip_class": "Skip class and continue game",
    "play_after_class": "Keep playing after class",
    "class_break_title": "Class break",
    "class_break_message": "The game will resume when class is over",
    "hints_remaining": "Hints left: {n}",
    "victory_title": "Victory!",
    "almost_title": "Almost there",
    "try_again": "Try again",
    "next_level": "Next level",
    "trophy_title": "Sudoku Master",
    "issued_from": "Issued from IS",
}

COLORS = {
    "navy": (16, 27, 82),
    "navy_dark": (8, 15, 53),
    "button_bg": (56, 77, 154),
    "button_active": (83, 107, 194),
    "accent": (37, 55, 125),
    "fixed_cell": (52, 74, 145),
    "empty_cell": (247, 245, 255),
    "peer": (83, 107, 194),
    "selected": (185, 200, 255),
    "conflict": (192, 52, 84),
    "wrong": (226, 120, 32),
    "white": (247, 247, 255),
    "dim": (10, 8, 40, 175),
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
        path = os.path.join(_GUI_DIR, filename)
    if not os.path.isfile(path):
        path = os.path.join(_PROJECT_DIR, filename)
    if not os.path.isfile(path):
        return None
    image = pygame.image.load(path)
    image = image.convert_alpha() if alpha else image.convert()
    return image if size is None else pygame.transform.smoothscale(image, size)


def gradient_background():
    surf = pygame.Surface((WIDTH, HEIGHT))
    top = COLORS["navy"]
    bottom = COLORS["navy_dark"]
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        pygame.draw.line(surf, color, (0, y), (WIDTH, y))
    return surf


_aircraft_layout = None


def draw_aircraft(surf):
    """Draw subtle aircraft silhouettes at random, fixed positions."""
    global _aircraft_layout
    if _aircraft_layout is None:
        rng = random.Random()
        plane = pygame.Surface((56, 72), pygame.SRCALPHA)
        pygame.draw.polygon(plane, (190, 207, 255, 190), [
            (28, 2), (32, 14), (33, 27), (54, 40), (54, 46),
            (33, 40), (33, 57), (41, 64), (41, 68), (28, 64),
            (15, 68), (15, 64), (23, 57), (23, 40), (2, 46),
            (2, 40), (23, 27), (24, 14),
        ])
        _aircraft_layout = []
        for _ in range(11):
            width = rng.randint(28, 48)
            height = width * 72 // 56
            image = pygame.transform.smoothscale(plane, (width, height))
            image.set_alpha(rng.randint(55, 95))
            image = pygame.transform.rotate(image, rng.randrange(360))
            rect = image.get_rect(center=(
                rng.randrange(WIDTH), rng.randrange(HEIGHT)))
            _aircraft_layout.append((image, rect))

    for image, rect in _aircraft_layout:
        surf.blit(image, rect)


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
                 caption=None, enabled=True, accent_color=COLORS["accent"]):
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
                play_click()
                if self.callback:
                    self.callback()
                return True
        return False

    def draw(self, surf):
        color = COLORS["button_active"] if self.hovered else COLORS["button_bg"]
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
