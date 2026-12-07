"""GATE-26 N1/N2/N3/N7 — the site block must never outlive the app.

N1 was the only defect in the whole sweep that damages something OUTSIDE
Sentinel Forge. The panel prints "Closing this app lifts any block", and that
promise was kept only by a clean-shutdown handler: a crash, a kill, or a
forced reboot left every listed domain redirected to 127.0.0.1 system-wide,
permanently, fixable only by hand-editing a protected system file as
administrator.

These tests pin the recovery contract. They are pure -- no hosts file is read
or written anywhere in this module.
"""
import unittest
from datetime import datetime, timedelta

from lyceum import focus_block as fb

NOW = datetime(2026, 12, 7, 21, 0, 0)
BASE = "127.0.0.1 localhost\n::1 localhost\n"


class ComposeStripTest(unittest.TestCase):
    def test_compose_then_strip_is_the_identity(self):
        out = fb.compose(BASE, ["facebook.com"], until=NOW)
        self.assertEqual(fb.strip_block(out).strip(), BASE.strip())

    def test_strip_leaves_unrelated_lines_untouched(self):
        hand = BASE + "10.0.0.5 printer.local\n"
        out = fb.compose(hand, ["x.com"], until=NOW)
        self.assertIn("10.0.0.5 printer.local", fb.strip_block(out))

    def test_compose_covers_bare_and_www(self):
        out = fb.compose(BASE, ["reddit.com"], until=NOW)
        self.assertIn("127.0.0.1 reddit.com", out)
        self.assertIn("127.0.0.1 www.reddit.com", out)

    def test_strip_is_safe_on_a_file_with_no_block(self):
        self.assertEqual(fb.strip_block(BASE), BASE)


class ReadUntilTest(unittest.TestCase):
    def test_no_block_reads_as_none(self):
        self.assertIsNone(fb.read_until(BASE))

    def test_timed_block_round_trips(self):
        out = fb.compose(BASE, ["a.com"], until=NOW)
        self.assertEqual(fb.read_until(out), NOW)

    def test_indefinite_block_reads_as_indefinite(self):
        out = fb.compose(BASE, ["a.com"], until=None)
        self.assertEqual(fb.read_until(out), "indefinite")

    def test_block_written_by_an_older_version_reads_as_indefinite(self):
        """A section with no '# until' line at all — what is on disk today."""
        legacy = (BASE + "\n" + fb.MARK_START + "\n127.0.0.1 a.com\n"
                  + fb.MARK_END + "\n")
        self.assertEqual(fb.read_until(legacy), "indefinite")

    def test_an_unparseable_stamp_reads_as_indefinite(self):
        broken = (BASE + "\n" + fb.MARK_START + "\n# until banana\n"
                  "127.0.0.1 a.com\n" + fb.MARK_END + "\n")
        self.assertEqual(fb.read_until(broken), "indefinite")


class StartupActionTest(unittest.TestCase):
    """Every uncertain case must clear. This is the N1 contract."""

    def test_clean_file_needs_nothing(self):
        self.assertEqual(fb.startup_action(BASE, NOW), ("none", 0))

    def test_expired_block_is_cleared(self):
        out = fb.compose(BASE, ["a.com"], until=NOW - timedelta(minutes=1))
        self.assertEqual(fb.startup_action(out, NOW), ("clear", 0))

    def test_indefinite_block_is_cleared_not_rearmed(self):
        """'Until I stop' has no end, so re-arming could block forever."""
        out = fb.compose(BASE, ["a.com"], until=None)
        self.assertEqual(fb.startup_action(out, NOW), ("clear", 0))

    def test_legacy_block_from_the_crash_case_is_cleared(self):
        """The exact N1 scenario: a block already on disk, app killed."""
        legacy = (BASE + "\n" + fb.MARK_START + "\n127.0.0.1 facebook.com\n"
                  + fb.MARK_END + "\n")
        self.assertEqual(fb.startup_action(legacy, NOW), ("clear", 0))

    def test_live_timed_block_is_rearmed_for_the_time_remaining(self):
        out = fb.compose(BASE, ["a.com"], until=NOW + timedelta(minutes=30))
        action, secs = fb.startup_action(out, NOW)
        self.assertEqual(action, "rearm")
        self.assertEqual(secs, 30 * 60)

    def test_rearm_does_not_restart_the_clock(self):
        """A 90-minute block restarted 80 minutes in has 10 left, not 90."""
        out = fb.compose(BASE, ["a.com"], until=NOW + timedelta(minutes=90))
        _a, secs = fb.startup_action(out, NOW + timedelta(minutes=80))
        self.assertEqual(secs, 10 * 60)

    def test_block_expiring_exactly_now_is_cleared(self):
        out = fb.compose(BASE, ["a.com"], until=NOW)
        self.assertEqual(fb.startup_action(out, NOW), ("clear", 0))


class DurationTest(unittest.TestCase):
    """N2/N3 — one source of truth, and no silent default."""

    def test_the_owners_cadence_is_available(self):
        self.assertIn("15 min", fb.DURATION_LABELS)
        self.assertIn("25 min", fb.DURATION_LABELS)

    def test_every_label_has_a_minute_value(self):
        for label in fb.DURATION_LABELS:
            self.assertIsInstance(fb.duration_minutes(label), int)

    def test_fifteen_means_fifteen(self):
        """N3: picking 15 used to silently produce a 60-minute block."""
        self.assertEqual(fb.duration_minutes("15 min"), 15)

    def test_until_i_stop_is_zero(self):
        self.assertEqual(fb.duration_minutes("Until I stop"), 0)

    def test_an_unknown_label_raises_rather_than_defaulting(self):
        with self.assertRaises(ValueError):
            fb.duration_minutes("45 min")

    def test_labels_and_mapping_cannot_drift(self):
        self.assertEqual(len(fb.DURATION_LABELS), len(fb.DURATIONS))


class EndTimeTest(unittest.TestCase):
    def test_timed(self):
        self.assertEqual(fb.end_time(30, NOW), NOW + timedelta(minutes=30))

    def test_indefinite_has_no_end(self):
        self.assertIsNone(fb.end_time(0, NOW))


if __name__ == "__main__":
    unittest.main()
