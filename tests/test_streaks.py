"""Unit tests for the two-lapse streak protocol (lyceum.streaks).

Pure logic — no GUI. Verifies all four states, the precedence order, and
that a single lapse is AMBER and shame-free (the point of the protocol).

Run from the repo root:   python -m unittest discover -s tests
"""
import unittest

from lyceum import streaks


class ClassifyTest(unittest.TestCase):
    def test_done_today_wins_over_everything(self):
        self.assertEqual(streaks.classify_lapse(True, True, True), "done_today")

    def test_active_when_yesterday_done(self):
        self.assertEqual(streaks.classify_lapse(False, False, False), "active")

    def test_active_even_if_older_miss(self):
        # A miss two days ago with yesterday DONE is a recovered chain.
        self.assertEqual(streaks.classify_lapse(False, False, True), "active")

    def test_first_miss(self):
        self.assertEqual(streaks.classify_lapse(False, True, False), "first_miss")

    def test_recovery_after_two_misses(self):
        self.assertEqual(streaks.classify_lapse(False, True, True), "recovery")


class MessageTest(unittest.TestCase):
    def test_done_today_green(self):
        _, level = streaks.lapse_message("done_today", 5, 9)
        self.assertEqual(level, streaks.GREEN)

    def test_active_ok(self):
        _, level = streaks.lapse_message("active", 5, 9)
        self.assertEqual(level, streaks.OK)

    def test_first_miss_is_amber_and_shame_free(self):
        text, level = streaks.lapse_message("first_miss", 5, 9)
        self.assertEqual(level, streaks.AMBER)
        low = text.lower()
        # GATE-27 S2: this used to require the phrase "rest day". That is
        # compassionate but it is still an invented fact -- the log shows no
        # entry, which is not evidence he rested any more than it is evidence
        # he failed. The assertion now protects what it was really for: the
        # reassurance, with no blame attached and nothing claimed about the
        # day that was not recorded.
        self.assertIn("not a broken chain", low)
        self.assertIn("not a broken chain", low)  # negation present, not blame
        for shame in ("fail", "never miss twice", "shame", "lost", "ruined"):
            self.assertNotIn(shame, low)

    def test_recovery_is_red_and_asks_exact_time(self):
        """GATE-27 S1: this used to assert the literal blank 'at ___'.

        That is the defect written into the test as expected behaviour --
        the same way GATE-29 survived in test_goals. The banner must still
        ask for a time, but by pointing at a field that exists.
        """
        text, level = streaks.lapse_message("recovery", 0, 9)
        self.assertEqual(level, streaks.RED)
        self.assertIn("time", text.lower())
        self.assertNotIn("___", text)
        self.assertIn("fresh start", text.lower())


if __name__ == "__main__":
    unittest.main()


class NoRecordIsNotAFailureTest(unittest.TestCase):
    """GATE-27 S2 / Law 5 — absence of a row is not evidence of failure.

    habit_marks has one row per completed day and no row for anything else,
    so "missed" in this kernel means ONLY "nobody clicked". The banner used
    to address the owner as though he had been measured and found wanting:
    a night-shift worker who simply never opened the app got told he had
    broken his chain. The wording must state what is actually known.
    """

    def test_recovery_banner_does_not_accuse(self):
        text, _ = streaks.lapse_message("recovery", 0, 9)
        low = text.lower()
        for word in ("you missed", "you failed", "you broke", "two days off"):
            self.assertNotIn(word, low, "banner asserts a failure it cannot know")

    def test_recovery_banner_names_the_record_not_the_person(self):
        text, _ = streaks.lapse_message("recovery", 0, 9)
        self.assertIn("no check-in", text.lower())

    def test_first_miss_banner_also_speaks_about_records(self):
        text, _ = streaks.lapse_message("first_miss", 5, 9)
        self.assertNotIn("you missed", text.lower())


class TimeBackedBannerTest(unittest.TestCase):
    """GATE-27 S1 / Law 4 — don't ask for what there is nowhere to put.

    The red banner printed: 'Pick an exact time: "At ___ I will do this
    habit."' The blank was literal and no control anywhere accepted it; the
    habits table had no time column at all. The owner read the instruction
    and went looking for the field. An instruction the user cannot follow
    reads to the user as their own failure.
    """

    def test_without_a_time_it_asks_and_points_at_the_field(self):
        text, _ = streaks.lapse_message("recovery", 0, 9, at_time=None)
        self.assertIn("time", text.lower())
        self.assertNotIn("___", text, "the literal blank must be gone")

    def test_with_a_time_set_it_states_it_back(self):
        text, _ = streaks.lapse_message("recovery", 0, 9, at_time="07:00")
        self.assertIn("07:00", text)

    def test_at_time_is_optional_for_old_callers(self):
        text, level = streaks.lapse_message("recovery", 0, 9)
        self.assertEqual(level, streaks.RED)
