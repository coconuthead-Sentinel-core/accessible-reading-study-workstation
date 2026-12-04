"""GATE-07: the goal check-in integrity kernel.

The tests that matter are the ones carrying the owner's real numbers --
49 check-ins, 25 orphaned, 23 adopted across both goals, exactly one real.
"""
import unittest

from lyceum import goal_history as gh

# His live data on 2026-12-04, as read from study.db.
GOALS = {1: "2026-11-29T04:19:42.056125",
         2: "2026-12-04T02:44:51.514141"}


class ClassifyTest(unittest.TestCase):

    def test_a_row_whose_goal_was_deleted_is_an_orphan(self):
        self.assertEqual(gh.classify(5, "2026-07-26", GOALS), gh.ORPHAN)

    def test_a_row_older_than_its_goal_is_adopted(self):
        """The CNA goal was created 2026-12-04 and showed check-ins from
        June. That is the defect reaching the screen."""
        self.assertEqual(gh.classify(2, "2026-06-29", GOALS), gh.ADOPTED)

    def test_the_one_check_in_he_actually_logged_is_sound(self):
        self.assertEqual(gh.classify(2, "2026-12-04", GOALS), gh.SOUND)

    def test_a_date_only_stamp_is_not_read_as_earlier_than_its_own_day(self):
        """THE subtle one. created_at is a full ISO timestamp, logged_at
        is often a bare date. Raw string comparison makes '2026-12-04'
        sort BEFORE '2026-12-04T02:44:51' -- which would classify a
        goal's own first check-in as adopted and delete it."""
        self.assertEqual(gh.classify(2, "2026-12-04", GOALS), gh.SOUND)
        self.assertEqual(gh.classify(2, "2026-12-04T01:00:00", GOALS),
                         gh.SOUND)

    def test_a_space_separated_timestamp_is_handled_too(self):
        self.assertEqual(gh.classify(2, "2026-12-04 09:30:00", GOALS),
                         gh.SOUND)

    def test_an_unreadable_date_is_never_accused(self):
        """A false ADOPTED deletes real history; a false SOUND only
        leaves a row the new foreign key will police."""
        for bad in (None, "", "   ", "not-a-date"):
            with self.subTest(stamp=bad):
                self.assertEqual(gh.classify(2, bad, GOALS), gh.SOUND)

    def test_a_goal_with_no_creation_date_does_not_accuse_its_rows(self):
        self.assertEqual(gh.classify(9, "2026-01-01", {9: None}), gh.SOUND)


class AuditTest(unittest.TestCase):

    def _live_rows(self):
        """A faithful miniature of the real table."""
        rows = []
        rid = 0
        for gid, n, when in ((3, 2, "2026-06-29"), (5, 10, "2026-07-26"),
                             (6, 4, "2026-07-26"), (7, 3, "2026-07-26"),
                             (8, 4, "2026-07-27"), (11, 2, "2026-07-30")):
            for _ in range(n):
                rid += 1
                rows.append((rid, gid, 5, when))          # 25 orphans
        for _ in range(12):
            rid += 1
            rows.append((rid, 1, 5, "2026-07-01"))        # adopted on goal 1
        for _ in range(11):
            rid += 1
            rows.append((rid, 2, 5, "2026-07-01"))        # adopted on goal 2
        rid += 1
        rows.append((rid, 2, 2, "2026-12-04"))            # the only real one
        return rows

    def test_the_owners_real_shape_is_reproduced_exactly(self):
        found = gh.audit(self._live_rows(), GOALS)
        self.assertEqual(len(found[gh.ORPHAN]), 25)
        self.assertEqual(len(found[gh.ADOPTED]), 23)
        self.assertEqual(len(found[gh.SOUND]), 1)

    def test_every_row_lands_in_exactly_one_class(self):
        rows = self._live_rows()
        found = gh.audit(rows, GOALS)
        total = sum(len(v) for v in found.values())
        self.assertEqual(total, len(rows))

    def test_removable_is_the_orphans_and_the_adopted_in_id_order(self):
        rows = self._live_rows()
        gone = gh.removable(rows, GOALS)
        self.assertEqual(len(gone), 48)
        self.assertEqual([r[0] for r in gone], sorted(r[0] for r in gone))
        self.assertNotIn(len(rows), [r[0] for r in gone],
                         "the real check-in must survive")

    def test_a_clean_table_yields_nothing_removable(self):
        """Idempotence: the migration must be safe to run twice."""
        clean = [(1, 2, 3, "2026-12-04")]
        self.assertEqual(gh.removable(clean, GOALS), [])

    def test_a_malformed_row_is_skipped_not_crashed_on(self):
        rows = [(1, 2, 3, "2026-12-04"), (2,), None, "junk"]
        found = gh.audit(rows, GOALS)
        self.assertEqual(sum(len(v) for v in found.values()), 1)


class ExportTest(unittest.TestCase):
    """Shop law: a confirmation names what goes. This is that naming."""

    def test_the_export_lists_every_removed_row(self):
        rows = [(1, 5, 7, "2026-07-26"), (2, 2, 4, "2026-06-29"),
                (3, 2, 2, "2026-12-04")]
        lines = gh.export_lines(rows, GOALS)
        body = "\n".join(lines)
        self.assertIn("| 1 | 5 | orphan | 7 | 2026-07-26 |", body)
        self.assertIn("| 2 | 2 | adopted | 4 | 2026-06-29 |", body)

    def test_the_export_does_NOT_list_rows_that_are_kept(self):
        rows = [(3, 2, 2, "2026-12-04")]
        body = "\n".join(gh.export_lines(rows, GOALS))
        self.assertNotIn("| 3 |", body)
        self.assertIn("nothing to remove", body)

    def test_the_counts_in_the_header_match_the_table(self):
        rows = [(1, 5, 7, "2026-07-26"), (2, 2, 4, "2026-06-29"),
                (3, 2, 2, "2026-12-04")]
        lines = gh.export_lines(rows, GOALS)
        self.assertIn("- orphaned (their goal was deleted): 1", lines)
        self.assertIn("- adopted (shown under a goal created later): 1",
                      lines)
        self.assertIn("- kept as genuine history: 1", lines)


if __name__ == "__main__":
    unittest.main()
