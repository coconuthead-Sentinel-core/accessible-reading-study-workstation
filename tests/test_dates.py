"""GATE-08/09/10: the human date kernel.

The tests that matter carry the owner's own entry -- 12/10/2026, typed
into Target date, accepted in silence and then ignored by every
accountability feature in the app.
"""
import datetime
import unittest

from lyceum import dates

DEC10 = datetime.date(2026, 12, 10)


class ParseTest(unittest.TestCase):

    def test_the_exact_string_the_owner_typed(self):
        """'12/10/2026' was stored verbatim and read as NO DATE."""
        self.assertEqual(dates.parse("12/10/2026"), DEC10)
        self.assertEqual(dates.normalise("12/10/2026"), "2026-12-10")

    def test_iso_passes_through_unchanged(self):
        self.assertEqual(dates.normalise("2026-12-10"), "2026-12-10")

    def test_the_forms_a_person_actually_types(self):
        for text in ("12/10/2026", "12-10-2026", "12.10.2026",
                     "Dec 10 2026", "Dec 10, 2026", "December 10, 2026",
                     "10 December 2026", "10 Dec 2026", "2026-12-10"):
            with self.subTest(text=text):
                self.assertEqual(dates.parse(text), DEC10, text)

    def test_a_day_above_twelve_settles_the_order_by_itself(self):
        """25/12/2026 can only be the 25th of December."""
        self.assertEqual(dates.parse("25/12/2026"),
                         datetime.date(2026, 12, 25))

    def test_an_american_month_first_date_is_read_month_first(self):
        self.assertEqual(dates.parse("12/25/2026"),
                         datetime.date(2026, 12, 25))

    def test_a_two_digit_year_is_this_century(self):
        self.assertEqual(dates.parse("12/10/26"), DEC10)

    def test_an_impossible_date_is_refused_not_rounded(self):
        """31 February must fail. A parser that quietly slid to March 3
        would file his goal on a day he never chose."""
        for text in ("2026-02-31", "02/31/2026", "Feb 31 2026",
                     "2026-13-01", "13/13/2026"):
            with self.subTest(text=text):
                self.assertIsNone(dates.parse(text), text)

    def test_nonsense_is_refused(self):
        for text in ("rubbish", "soon", "next Thursday", "12/2026",
                     None, "", "   "):
            with self.subTest(text=text):
                self.assertIsNone(dates.parse(text))
                self.assertEqual(dates.normalise(text), "")


class AmbiguityTest(unittest.TestCase):
    """The echo is what makes a generous parser safe. 12/10/2026 is
    December 10th in the US and October 12th in most of Europe."""

    def test_the_owners_date_is_flagged_as_ambiguous(self):
        self.assertTrue(dates.is_ambiguous("12/10/2026"))

    def test_iso_is_never_ambiguous(self):
        self.assertFalse(dates.is_ambiguous("2026-12-10"))

    def test_a_worded_month_is_never_ambiguous(self):
        self.assertFalse(dates.is_ambiguous("Dec 10 2026"))

    def test_a_day_above_twelve_is_not_ambiguous(self):
        self.assertFalse(dates.is_ambiguous("25/12/2026"))

    def test_the_same_number_twice_is_not_ambiguous(self):
        """05/05/2026 is the 5th of May either way."""
        self.assertFalse(dates.is_ambiguous("05/05/2026"))


class ExplainTest(unittest.TestCase):
    """A field that accepts what it cannot use is worse than one that
    refuses it. Nothing here is silent except a genuinely empty field."""

    def test_an_empty_field_says_nothing(self):
        for text in ("", "   ", None):
            self.assertEqual(dates.explain(text), "")

    def test_an_ambiguous_date_states_the_reading_it_chose(self):
        msg = dates.explain("12/10/2026")
        self.assertIn("Thursday, 10 December 2026", msg)
        self.assertIn("change it if not", msg)

    def test_an_unambiguous_date_is_echoed_plainly(self):
        self.assertEqual(dates.explain("2026-12-10"),
                         "Thursday, 10 December 2026")

    def test_a_refusal_names_what_was_expected(self):
        """'Bad date' tells the user they are wrong without telling them
        how to be right."""
        msg = dates.explain("rubbish")
        self.assertIn("2026-12-10", msg)
        self.assertIn("12/10/2026", msg)

    def test_nothing_readable_is_ever_silently_accepted(self):
        """The property GATE-08 reduces to: if there is text in the
        field, the user is told what became of it."""
        for text in ("12/10/2026", "2026-12-10", "Dec 10 2026", "rubbish",
                     "2026-02-31", "x", "12/2026"):
            with self.subTest(text=text):
                self.assertNotEqual(dates.explain(text), "",
                                    f"{text!r} was accepted in silence")


class TheStoredFormTest(unittest.TestCase):
    """GATE-08's real symptom: the accountability kernel reads ISO."""

    def test_everything_parseable_normalises_to_something_iso_can_read(self):
        for text in ("12/10/2026", "12-10-2026", "Dec 10 2026",
                     "10 December 2026", "2026-12-10", "12/10/26"):
            with self.subTest(text=text):
                stored = dates.normalise(text)
                self.assertEqual(
                    datetime.datetime.strptime(stored, dates.ISO).date(),
                    DEC10)

    def test_normalise_is_idempotent(self):
        once = dates.normalise("12/10/2026")
        self.assertEqual(dates.normalise(once), once)


if __name__ == "__main__":
    unittest.main()


class EisenhowerRoutingTest(unittest.TestCase):
    """GATE-11: every goal was filed under Do Now regardless of date."""

    def setUp(self):
        from lyceum import flow_carry
        self.fc = flow_carry

    def test_a_future_goal_is_SCHEDULED_not_filed_under_do_now(self):
        """His case exactly: a goal dated the 10th, logged on the 4th.
        Eisenhower's second quadrant is Important + Not Urgent."""
        self.assertEqual(
            self.fc.quadrant_for("2026-12-10", "2026-12-04"),
            self.fc.SCHEDULE)

    def test_a_goal_due_TODAY_is_do_now(self):
        self.assertEqual(
            self.fc.quadrant_for("2026-12-04", "2026-12-04"), self.fc.DO)

    def test_an_OVERDUE_goal_is_do_now(self):
        self.assertEqual(
            self.fc.quadrant_for("2026-12-01", "2026-12-04"), self.fc.DO)

    def test_an_undated_goal_is_do_now_not_hidden_in_schedule(self):
        """A date with no deadline attached is not evidence that
        something can wait; filing it under Schedule would hide it."""
        for target in ("", None, "   "):
            with self.subTest(target=target):
                self.assertEqual(
                    self.fc.quadrant_for(target, "2026-12-04"), self.fc.DO)

    def test_an_unreadable_target_does_not_guess_a_routing(self):
        """Guessing from text the app could not read is how GATE-08 did
        its damage."""
        for bad in ("12/10/2026", "soon", "rubbish", "2026-12"):
            with self.subTest(target=bad):
                self.assertEqual(
                    self.fc.quadrant_for(bad, "2026-12-04"), self.fc.DO)

    def test_the_planner_day_follows_the_target_date(self):
        """GATE-10's sibling: his step landed on Fri 12-04 while Thu
        12-10 sat empty."""
        self.assertEqual(
            self.fc.carry_day("2026-12-10", "2026-12-04"), "2026-12-10")

    def test_the_planner_day_falls_back_to_today(self):
        for target in ("", None, "2026-12-01", "2026-12-04", "nonsense"):
            with self.subTest(target=target):
                self.assertEqual(
                    self.fc.carry_day(target, "2026-12-04"), "2026-12-04")

    def test_an_iso_timestamp_does_not_break_the_comparison(self):
        self.assertEqual(
            self.fc.quadrant_for("2026-12-10T09:00:00", "2026-12-04"),
            self.fc.SCHEDULE)
