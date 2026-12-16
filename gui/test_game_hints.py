import unittest
from types import SimpleNamespace

from .game_screen import HINT_LIMITS, GameScreen


class FakeGame:
    def __init__(self):
        self.hints_used = 0

    def hint(self, row, col):
        self.hints_used += 1
        return True

    def is_solved(self):
        return False

    def restart(self):
        self.hints_used = 0


class GameHintTests(unittest.TestCase):
    def make_screen(self, level):
        screen = GameScreen.__new__(GameScreen)
        screen.level = level
        screen.game = FakeGame()
        screen.selected = (0, 0)
        screen.overlay = None
        screen.timer_running = False
        screen.time_limit_reached = False
        screen.hint_button = SimpleNamespace(enabled=True)
        return screen

    def test_each_level_enforces_its_hint_limit(self):
        for level, limit in HINT_LIMITS.items():
            with self.subTest(level=level):
                screen = self.make_screen(level)
                screen._update_hint_button()
                self.assertEqual(screen._hints_remaining(), limit)

                for _ in range(limit):
                    screen._hint()

                self.assertEqual(screen.game.hints_used, limit)
                self.assertEqual(screen._hints_remaining(), 0)
                self.assertFalse(screen.hint_button.enabled)
                screen._hint()
                self.assertEqual(screen.game.hints_used, limit)

    def test_restart_restores_level_hint_allowance(self):
        screen = self.make_screen("medium")
        for _ in range(HINT_LIMITS["medium"]):
            screen._hint()
        screen.wrong = set()
        screen.conflicts = set()
        screen.elapsed_ms = 1000
        screen.finished = False
        screen.class_break_remaining_ms = 0

        screen._restart()

        self.assertEqual(screen._hints_remaining(), HINT_LIMITS["medium"])
        self.assertTrue(screen.hint_button.enabled)


if __name__ == "__main__":
    unittest.main()
