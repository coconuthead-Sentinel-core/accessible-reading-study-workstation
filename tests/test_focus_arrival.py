"""Headless tests for the Focus naming step (lyceum.focus_arrival).

B26: the carried task is named before anyone is ready to start.
Done and End block wait until a block has been started.
No GUI, no database.
"""
import unittest

from lyceum.focus_arrival import (default_focus_minutes, focus_controls,
                                  focus_greeting, focus_minute_choices)


class FocusArrivalTest(unittest.TestCase):
    def test_naming_offers_start_and_exit_only(self):
        controls = focus_controls(False)
        self.assertEqual(controls, ("minutes", "start"))
        self.assertNotIn("done", controls)
        self.assertNotIn("end_block", controls)
        self.assertNotIn("exit", controls)

    def test_after_start_done_follows_start(self):
        controls = focus_controls(True)
        self.assertIn("end_block", controls)
        self.assertIn("done", controls)
        self.assertLess(controls.index("start"), controls.index("done"))

    def test_greeting_waits_until_the_clock_is_running(self):
        self.assertEqual(focus_greeting(False), "")
        self.assertEqual(focus_greeting(True), "Ready when you are")

    def test_default_minutes_say_minutes(self):
        self.assertEqual(default_focus_minutes(), "30 min")
        labels = [label for label, _mins in focus_minute_choices()]
        self.assertIn("30 min", labels)
        self.assertNotIn("30", labels)
        for label, mins in focus_minute_choices():
            self.assertGreater(mins, 0)
            self.assertTrue("min" in label or "hr" in label)
