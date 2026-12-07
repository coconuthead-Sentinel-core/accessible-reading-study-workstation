"""Unit tests for pure goal-accountability logic (lyceum.goals), extracted from
the CC-66 _build_goals_panel builder. Every branch is covered; `today` is
injected so the date math is deterministic."""
import unittest
from datetime import date

from lyceum import goals


T = date(2026, 6, 28)        # fixed "today" for all tests


class AccountabilityTest(unittest.TestCase):
    def test_done_by_status_or_progress(self):
        self.assertEqual(goals.accountability("", "", 0, "done", T)[:2], ("✅ DONE", "done"))
        self.assertEqual(goals.accountability("", "", 100, "active", T)[1], "done")

    def test_parked(self):
        b, lvl, behind = goals.accountability("", "2026-12-01", 10, "parked", T)
        self.assertEqual(lvl, "parked")
        self.assertFalse(behind)

    def test_no_target_date(self):
        self.assertEqual(goals.accountability("2026-01-01", "", 20, "active", T)[1], "no_date")

    def test_overdue(self):
        b, lvl, behind = goals.accountability("2026-01-01", "2026-06-01", 50, "active", T)
        self.assertEqual(lvl, "overdue")
        self.assertTrue(behind)
        self.assertIn("OVERDUE", b)

    def test_behind_pace(self):
        # started 2026-01-01, target 2026-12-31; ~half the year gone, expected ~49%,
        # progress 5 -> far behind.
        b, lvl, behind = goals.accountability("2026-01-01", "2026-12-31", 5, "active", T)
        self.assertEqual(lvl, "behind")
        self.assertTrue(behind)

    def test_on_track(self):
        b, lvl, behind = goals.accountability("2026-06-01", "2026-12-31", 90, "active", T)
        self.assertEqual(lvl, "on_track")
        self.assertFalse(behind)


class SummarizeTest(unittest.TestCase):
    """GATE-29 / Law 6: every level gets its own bucket.

    The previous version of this test asserted ``no_date -> ok``, which is
    how the defect survived: a goal with no target date was counted inside
    the headline "on track" figure. A goal whose date was never set is not
    on track -- its pace is unknowable. Same for a parked goal, which is
    not progressing at all. Neither is BEHIND either, so neither may be
    silently folded into the healthy bucket.
    """

    def test_every_level_lands_in_its_own_bucket(self):
        rows = [
            ("", "", 100, "active"),                       # done
            ("2026-01-01", "2026-06-01", 10, "active"),    # overdue -> behind
            ("2026-06-01", "2026-12-31", 90, "active"),    # on track
            ("2026-01-01", "", 10, "active"),              # no_date
            ("2026-01-01", "2026-12-31", 10, "parked"),    # parked
        ]
        per, c = goals.summarize(rows, today=T)
        self.assertEqual(len(per), 5)
        self.assertEqual(c.behind, 1)
        self.assertEqual(c.on_track, 1)
        self.assertEqual(c.done, 1)
        self.assertEqual(c.no_date, 1)
        self.assertEqual(c.parked, 1)

    def test_no_date_is_not_counted_on_track(self):
        """The exact defect, reproduced in the field at GATE-29."""
        rows = [("2026-01-01", "", 0, "active")]
        _per, c = goals.summarize(rows, today=T)
        self.assertEqual(c.on_track, 0, "a goal with no date is not on track")
        self.assertEqual(c.no_date, 1)

    def test_parked_is_not_counted_on_track(self):
        rows = [("2026-01-01", "2026-12-31", 20, "parked")]
        _per, c = goals.summarize(rows, today=T)
        self.assertEqual(c.on_track, 0, "a parked goal is not on track")
        self.assertEqual(c.parked, 1)

    def test_buckets_account_for_every_row(self):
        """Law 6: no row may fall outside the enumeration."""
        rows = [
            ("", "", 100, "active"), ("2026-01-01", "2026-06-01", 10, "active"),
            ("2026-06-01", "2026-12-31", 90, "active"), ("2026-01-01", "", 10, "active"),
            ("2026-01-01", "2026-12-31", 10, "parked"),
        ]
        per, c = goals.summarize(rows, today=T)
        self.assertEqual(sum(c), len(per))


if __name__ == "__main__":
    unittest.main()
