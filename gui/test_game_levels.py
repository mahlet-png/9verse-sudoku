import unittest
from unittest.mock import Mock, patch

import pygame

from .app import SudokuApp
from .buttons import Button
from puzzle.puzzle import randomize_puzzle, parse_puzzle
from puzzle.puzzle import validate_puzzle, has_unique_solution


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

    def test_randomized_puzzles_stay_valid_and_unique(self):
        for level in ("easy", "medium", "hard"):
            board = randomize_puzzle(parse_puzzle(level))

            self.assertTrue(validate_puzzle(board))
            self.assertTrue(has_unique_solution(board))

    def test_button_click_plays_sound_and_runs_callback(self):
        callback = Mock()
        with patch("gui.buttons.get_font"):
            button = Button((10, 10, 100, 40), "Test", callback)
        event = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"button": 1, "pos": (20, 20)},
        )

        with patch("gui.buttons.play_click") as play_click:
            self.assertTrue(button.handle_event(event))

        play_click.assert_called_once_with()
        callback.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
