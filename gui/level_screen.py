"""
level_screen.py - "Choose your level": Easy / Medium / Hard.

Clicking a level (or pressing 1/2/3) asks the app to start a game for that
level key ("easy", "medium", "hard").  Which puzzle is loaded is decided by
the logic/puzzle side through the app's game_factory, not here.
"""
import pygame

from .buttons import (WIDTH, HEIGHT, COLORS, TEXT, LEVELS, Button, load_image,
                      gradient_background, get_font, get_title_font, draw_text,
                      draw_panel, draw_aircraft)


class LevelScreen:
    def __init__(self, app):
        self.app = app
        self.background = load_image("background.png", (WIDTH, HEIGHT),
                                     alpha=False) or gradient_background()

        width, height, gap = 420, 110, 30
        left = (WIDTH - width) // 2
        top = 235
        self.level_buttons = []
        for i, (key, label) in enumerate(LEVELS):
            rect = (left, top + i * (height + gap), width, height)
            self.level_buttons.append(
                Button(rect, label, lambda k=key: self.app.start_game(k),
                       font_size=40, accent_color=COLORS["accent"]))
        self.back_button = Button((40, HEIGHT - 90, 150, 56), TEXT["back"],
                                  lambda: self.app.goto("welcome"), 28,
                                  accent_color=COLORS["accent"])
        self.buttons = self.level_buttons + [self.back_button]

    # -------------------------------------------------------------- events
    def handle_event(self, event):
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

    # ---------------------------------------------------------------- draw
    def draw(self, surf):
        surf.blit(self.background, (0, 0))
        draw_aircraft(surf)
        draw_panel(surf, (WIDTH // 2 - 330, 70, 660, 120), COLORS["navy_dark"],
                   alpha=200)
        draw_text(surf, TEXT["level_title"], get_title_font(58),
                  COLORS["white"], center=(WIDTH // 2, 130))
        draw_text(surf, TEXT["level_hint"], get_font(22), COLORS["button_active"],
                  center=(WIDTH // 2, 170))
        for button in self.buttons:
            button.draw(surf)