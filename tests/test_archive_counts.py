"""Headless tests for archiving the two first-screen counts. No GUI."""
import unittest

from lyceum.archive_counts import (
    VIEW_ARCHIVE_BUTTON, archive_status, archive_viewer_summary,
    format_archive_row, has_leftover_work, is_open_do_line,
    open_planner_ids, restore_do_now_line, split_do_now,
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

    def test_has_leftover_work_hides_button_when_zero(self):
        self.assertFalse(has_leftover_work(0, 0))
        self.assertFalse(has_leftover_work(-1, 0))
        self.assertTrue(has_leftover_work(1, 0))
        self.assertTrue(has_leftover_work(0, 2))
        self.assertTrue(has_leftover_work(3, 1))

    def test_format_archive_row_labels_source_date_and_truncates(self):
        row = format_archive_row("do_now", "[ ] Call clinic", "2026-12-18T04:20:00")
        self.assertIn("[Do Now]", row)
        self.assertIn("2026-12-18", row)
        self.assertIn("Call clinic", row)
        prow = format_archive_row("planner", "Finish report", "2026-12-17T11:00:00")
        self.assertIn("[Planner]", prow)
        long_row = format_archive_row("do_now", "x" * 140, "2026-12-18")
        self.assertTrue(long_row.endswith("..."))
        self.assertIn("archive", VIEW_ARCHIVE_BUTTON.lower())

    def test_restore_do_now_line_adds_once_and_avoids_duplicates(self):
        updated, added = restore_do_now_line("[ ] Existing task\n", "[ ] Restored task")
        self.assertTrue(added)
        self.assertIn("[ ] Existing task", updated)
        self.assertIn("[ ] Restored task", updated)

        # Restoring an already-open line is idempotent.
        again, added2 = restore_do_now_line(updated, "• restored task")
        self.assertFalse(added2)
        self.assertEqual(again, updated)

        # Plain text without bullet gets checkbox prefix cleanly.
        from_empty, added3 = restore_do_now_line("", "Pay electric bill")
        self.assertTrue(added3)
        self.assertEqual(from_empty, "[ ] Pay electric bill")

        # Empty archived text is a safe no-op.
        same, added4 = restore_do_now_line(updated, "   ")
        self.assertFalse(added4)
        self.assertEqual(same, updated)

    def test_archive_viewer_summary_counts(self):
        self.assertEqual(archive_viewer_summary(0), "Archive is empty.")
        self.assertIn("1 archived item", archive_viewer_summary(1))
        self.assertIn("4 archived items", archive_viewer_summary(4))
