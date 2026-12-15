"""Headless tests for archiving the two first-screen counts. No GUI."""
import unittest

from lyceum.archive_counts import (
    archive_status, is_open_do_line, open_planner_ids, split_do_now,
)
from lyceum.flow_carry import count_do_items


class ArchiveCountsTest(unittest.TestCase):
    def test_open_lines_leave_and_the_count_is_zero(self):
        body = ("[ ] Continue filling out the remaining work\n"
                "[ ] Continue filling out the remaining work\n"
                "• dashboard and make sure that it is fully tested.\n"
                "[x] already finished\n"
                "  (source line)\n")
        kept, gone = split_do_now(body)
        self.assertEqual(len(gone), 3)
        self.assertEqual(count_do_items(kept), 0)
        self.assertIn("[x] already finished", kept)
        self.assertIn("source line", kept)
        self.assertNotIn("dashboard", kept)

    def test_checked_and_blank_are_not_open_lines(self):
        self.assertTrue(is_open_do_line("• one"))
        self.assertTrue(is_open_do_line("[ ] two"))
        self.assertFalse(is_open_do_line("[x] three"))
        self.assertFalse(is_open_do_line(""))

    def test_done_planner_rows_stay(self):
        self.assertEqual(open_planner_ids([(1, 0), (2, 1), (3, 0)]), [1, 3])

    def test_the_status_names_both_recomputed_counts(self):
        said = archive_status(16, 0)
        self.assertIn("16 Do Now lines", said)
        self.assertIn("0 open planner tasks", said)
        self.assertIn("Today's march is 0 open tasks", said)
        self.assertIn("Do Now holds 0 items", said)
        empty = archive_status(0, 0)
        self.assertIn("Nothing to archive", empty)
        self.assertIn("0 open tasks", empty)
        self.assertIn("0 items", empty)
