import pygame

from .buttons import (FPS, HEIGHT, TEXT, WIDTH, COLORS, Button,
                      is_muted, toggle_mute, start_bgm, stop_bgm)
from .game_screen import GameScreen, LevelScreen
from .welcome_screen import WelcomeScreen
from logic.game_rules import create_game


class SudokuApp:
    def __init__(self, game_factory=None):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass
        start_bgm()
        pygame.display.set_caption(TEXT["window_title"])
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        pygame.font.init()
        self.mute_button = Button(
            (1045, 14, 95, 42),
            "Unmute" if is_muted() else "Mute",
            self.toggle_audio,
            font_size=18,
            accent_color=COLORS["accent"],
        )
        self.game_factory = game_factory or create_game
        self.screen_name = "welcome"
        self.current = WelcomeScreen(self)
        self.running = True

    def toggle_audio(self):
        muted = toggle_mute()
        self.mute_button.label = "Unmute" if muted else "Mute"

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
        stop_bgm()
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
