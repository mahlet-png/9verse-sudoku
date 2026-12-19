"""
welcome_screen.py - the title screen ("VERSE" artwork) shown at start-up.

Click, Enter or Space continues to the level screen; Esc quits.
Artwork: assets/welcome.png (a drawn night-sky fallback is used if missing).
"""
import math

import pygame

from .buttons import (WIDTH, HEIGHT, COLORS, TEXT, load_image,
                      gradient_background, get_font, get_title_font, draw_text,
                      draw_aircraft, play_click)


class WelcomeScreen:
    def __init__(self, app):
        self.app = app
        self.background = load_image("Theme/Background/HSImg.png", (WIDTH, HEIGHT), alpha=False)
        self.has_artwork = self.background is not None
        if not self.has_artwork:
            self.background = gradient_background()
        self.time_ms = 0

    # -------------------------------------------------------------- events
    def handle_event(self, event):
        if self.app.mute_button.handle_event(event):
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            play_click()
            self.app.goto("levels")
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.app.goto("levels")
            elif event.key == pygame.K_ESCAPE:
                self.app.quit()

    # -------------------------------------------------------------- update
    def update(self, dt):
        self.time_ms += dt

    # ---------------------------------------------------------------- draw
    def draw(self, surf):
        surf.blit(self.background, (0, 0))
        draw_aircraft(surf)
        self.app.mute_button.draw(surf)

        if not self.has_artwork:                       # placeholder title
            draw_text(surf, "9 VERSE SUDOKU", get_title_font(130), COLORS["white"],
                      center=(WIDTH // 2, HEIGHT // 2 - 20))

        # gently pulsing "click to begin" line
        pulse = 0.5 + 0.5 * math.sin(self.time_ms / 450)
        prompt = get_font(30).render(TEXT["welcome_prompt"], True,
                                     COLORS["white"])
        prompt.set_alpha(int(120 + 135 * pulse))
        surf.blit(prompt, prompt.get_rect(center=(WIDTH // 2, HEIGHT - 48)))