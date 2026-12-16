import unittest

from .game_screen import GameScreen


class FakeGame:
    def __init__(self, solved, wrong=(), conflicts=()):
        self.solved = solved
        self.wrong = set(wrong)
        self.duplicate_cells = set(conflicts)

    def check(self):
        return self.wrong

    def conflicts(self):
        return self.duplicate_cells

    def is_solved(self):
        return self.solved


class GameCompletionTests(unittest.TestCase):
    def make_screen(self, game, level="easy"):
        screen = GameScreen.__new__(GameScreen)
        screen.game = game
        screen.level = level
        screen.overlay = None
        screen.elapsed_ms = 125_000
        screen.time_limit_reached = False
        screen.finished = False
        screen.timer_running = True
        screen.wrong = set()
        screen.conflicts = set()
        screen.confetti = []
        return screen

    def test_correct_completion_shows_timed_victory_and_confetti(self):
        screen = self.make_screen(FakeGame(solved=True))

        screen._complete()

        self.assertEqual(screen.overlay, "win")
        self.assertTrue(screen.finished)
        self.assertFalse(screen.timer_running)
        self.assertEqual(screen.elapsed_ms, 125_000)
        self.assertEqual(len(screen.confetti), 110)

    def test_incorrect_completion_shows_errors_and_allows_retry(self):
        screen = self.make_screen(
            FakeGame(solved=False, wrong={(0, 0)}, conflicts={(0, 1)}))

        screen._complete()

        self.assertEqual(screen.overlay, "almost")
        self.assertEqual(screen.wrong, {(0, 0)})
        self.assertEqual(screen.conflicts, {(0, 1)})
        self.assertFalse(screen.finished)
        self.assertFalse(screen.timer_running)

        screen._open_overlay(None)
        self.assertIsNone(screen.overlay)
        self.assertTrue(screen.timer_running)


if __name__ == "__main__":
    unittest.main()
