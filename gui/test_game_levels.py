import unittest
from unittest.mock import patch

from .app import SudokuApp


class GameLevelTests(unittest.TestCase):
    def test_default_factory_loads_a_different_puzzle_for_each_level(self):
        with (
            patch("gui.app.pygame.init"),
            patch("gui.app.pygame.display.set_caption"),
            patch("gui.app.pygame.display.set_mode"),
            patch("gui.app.pygame.time.Clock"),
            patch("gui.app.WelcomeScreen"),
        ):
            app = SudokuApp()

        games = {
            level: app.game_factory(level)
            for level in ("easy", "medium", "hard")
        }
        boards = {
            level: tuple(tuple(row) for row in game.initial_board)
            for level, game in games.items()
        }

        self.assertEqual(len(set(boards.values())), 3)
        self.assertEqual(
            {level: game.level for level, game in games.items()},
            {"easy": "easy", "medium": "medium", "hard": "hard"},
        )


if __name__ == "__main__":
    unittest.main()
