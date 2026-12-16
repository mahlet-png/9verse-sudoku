import unittest

from .game_screen import CLASS_BREAK_MS, GAME_TIME_LIMIT_MS, GameScreen


class GameTimerTests(unittest.TestCase):
    def make_screen(self):
        screen = GameScreen.__new__(GameScreen)
        screen.timer_running = True
        screen.time_limit_reached = False
        screen.elapsed_ms = 0
        screen.overlay = None
        screen.finished = False
        screen.class_break_remaining_ms = CLASS_BREAK_MS
        return screen

    def test_time_limit_opens_class_prompt_at_15_minutes(self):
        screen = self.make_screen()

        screen.update(GAME_TIME_LIMIT_MS - 1)
        self.assertIsNone(screen.overlay)
        screen.update(1)

        self.assertEqual(screen.elapsed_ms, GAME_TIME_LIMIT_MS)
        self.assertEqual(screen.overlay, "class")
        self.assertTrue(screen.time_limit_reached)
        self.assertFalse(screen.timer_running)

    def test_skipping_class_resumes_counting_up_from_15_minutes(self):
        screen = self.make_screen()
        screen.update(GAME_TIME_LIMIT_MS)
        screen._skip_class()
        self.assertTrue(screen.timer_running)
        screen.update(60_000)

        self.assertIsNone(screen.overlay)
        self.assertEqual(screen.elapsed_ms, GAME_TIME_LIMIT_MS + 60_000)

    def test_class_break_resumes_game_after_45_minutes(self):
        screen = self.make_screen()
        screen.update(GAME_TIME_LIMIT_MS)
        screen._start_class_break()
        screen.update(CLASS_BREAK_MS - 1)

        self.assertEqual(screen.overlay, "class_break")
        self.assertEqual(screen.class_break_remaining_ms, 1)
        screen.update(1)

        self.assertIsNone(screen.overlay)
        self.assertEqual(screen.class_break_remaining_ms, 0)
        self.assertTrue(screen.timer_running)
        screen.update(1000)
        self.assertEqual(screen.elapsed_ms, GAME_TIME_LIMIT_MS + 1000)

    def test_overtime_continues_after_menu_pause(self):
        screen = self.make_screen()
        screen.update(GAME_TIME_LIMIT_MS)
        screen._skip_class()
        screen.update(10_000)
        screen._open_overlay("menu")
        self.assertFalse(screen.timer_running)

        screen._open_overlay(None)
        screen.update(5_000)

        self.assertEqual(screen.elapsed_ms, GAME_TIME_LIMIT_MS + 15_000)


if __name__ == "__main__":
    unittest.main()
