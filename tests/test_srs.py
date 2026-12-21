"""Unit tests for lyceum/srs.py — the FSRS spaced-repetition core
(RELAY-SRS-001 §5). Headless: temp-file SQLite, injected clocks, no GUI.

Run from the repo root:   python -m unittest discover -s tests
"""
import ast
import inspect
import json
import os
import re
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from lyceum import srs
from lyceum import zones
from lyceum.db import db_location
from lyceum.db import study_db

NOW = datetime(2026, 7, 7, 12, 0, 0, tzinfo=timezone.utc)


@unittest.skipIf(not srs.SRS_AVAILABLE, "py-fsrs not installed")
class SRSBase(unittest.TestCase):
    def setUp(self):
        # TWO redirects here, not three -- and the count is a decision,
        # not an oversight.
        #
        # Law 11 says a guard that names one path must name every path to
        # the same data. The paths that exist are the ones the code under
        # test can actually reach. This module exercises lyceum/srs.py,
        # which is a pure kernel: no Tk, no app module, and `grep -rn
        # HANDOFF lyceum/` finds one comment and no code. So the reachable
        # writes are the database itself and the legacy-migration copy.
        #
        # HANDOFF_STATE_PATH is reachable only when APP code runs, and
        # redirecting it here would mean importing the ~31,700-line
        # monolith into a kernel test -- coupling a fast test to the whole
        # application to guard a file it cannot touch. A test that opens a
        # room (see tests/test_rooms_smoke.py) genuinely needs all three.
        self._orig_db = study_db.STUDY_DB
        fd, self._path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        study_db.STUDY_DB = self._path
        # Not the live database, so the legacy-migration gate must not
        # copy the OneDrive file into this temp path.
        db_location.assert_not_live_db(study_db.STUDY_DB)
        # Raw STUDY_SCHEMA still creates the pre-QA-19 check. The
        # migration inside init_study_db() is what makes a fresh file
        # accept a current tier. Applying the script alone does not.
        study_db.init_study_db()
        self.svc = srs.SRSService(study_db)

    def tearDown(self):
        study_db.STUDY_DB = self._orig_db
        try:
            os.remove(self._path)
        except OSError:
            pass

    def _deck(self):
        return self.svc.create_deck("Test Deck", now=NOW)


class SchemaTest(SRSBase):
    def test_tables_and_indexes_exist(self):
        names = {r[0] for r in study_db.db_query(
            "SELECT name FROM sqlite_master")}
        for t in ("memory_decks", "memory_cards", "memory_review_log",
                  "idx_memory_cards_due", "idx_memory_cards_source",
                  "idx_review_log_time"):
            self.assertIn(t, names)

    def test_migration_idempotent(self):
        # Re-running the whole schema on a populated DB is a no-op.
        deck = self._deck()
        cid = self.svc.add_card(deck, "front", "back", now=NOW)
        con = study_db.connect()
        con.executescript(study_db.STUDY_SCHEMA)
        con.commit()
        con.close()
        self.assertEqual(self.svc.get_card(cid).front, "front")


class AddCardTest(SRSBase):
    def test_round_trip(self):
        deck = self._deck()
        cid = self.svc.add_card(deck, "What is ACID?", "Atomicity…",
                                zone="MEDIUM", cognitive_load=7,
                                tags=["db", "acid"], now=NOW)
        view = self.svc.get_card(cid)
        self.assertEqual(view.front, "What is ACID?")
        self.assertEqual(view.state, "new")
        self.assertEqual(view.tags, ["db", "acid"])
        # fsrs_card_json deserializes to a valid Card whose denormalized
        # copies match.
        raw = study_db.db_query(
            "SELECT fsrs_card_json, due, state FROM memory_cards "
            "WHERE card_id=?", (cid,))[0]
        import fsrs
        card = fsrs.Card.from_dict(json.loads(raw[0]))
        self.assertEqual(card.due.astimezone(timezone.utc).isoformat(),
                         raw[1])
        self.assertEqual(srs._card_state_str(card), raw[2])

    def test_new_card_is_due_immediately(self):
        deck = self._deck()
        self.svc.add_card(deck, "f", "b", now=NOW)
        self.assertEqual(len(self.svc.get_due_cards(now=NOW)), 1)


class ReviewTest(SRSBase):
    def test_happy_path_good(self):
        deck = self._deck()
        cid = self.svc.add_card(deck, "f", "b", now=NOW)
        out = self.svc.review_card(cid, 3, now=NOW)
        self.assertGreater(out.next_due, NOW)
        view = self.svc.get_card(cid)
        self.assertEqual(view.reps, 1)
        self.assertEqual(view.lapses, 0)
        log = study_db.db_query(
            "SELECT state_before, state_after, rating "
            "FROM memory_review_log WHERE card_id=?", (cid,))
        self.assertEqual(len(log), 1)
        self.assertEqual(log[0][0], "new")
        self.assertEqual(log[0][2], 3)
        self.assertIn(log[0][1], ("learning", "review", "relearning"))

    def test_again_counts_a_lapse(self):
        deck = self._deck()
        cid = self.svc.add_card(deck, "f", "b", now=NOW)
        self.svc.review_card(cid, 1, now=NOW)
        self.assertEqual(self.svc.get_card(cid).lapses, 1)

    def test_atomicity_on_log_failure(self):
        """Forced failure between the card UPDATE and the log INSERT must
        roll back BOTH — card unchanged AND no log row."""
        deck = self._deck()
        cid = self.svc.add_card(deck, "f", "b", now=NOW)
        before = study_db.db_query(
            "SELECT fsrs_card_json, due, reps FROM memory_cards "
            "WHERE card_id=?", (cid,))[0]

        def boom(*_a, **_k):
            raise RuntimeError("forced failure after card UPDATE")

        orig = srs.SRSService._insert_review_log
        srs.SRSService._insert_review_log = boom
        try:
            with self.assertRaises(RuntimeError):
                self.svc.review_card(cid, 3, now=NOW)
        finally:
            srs.SRSService._insert_review_log = orig
        after = study_db.db_query(
            "SELECT fsrs_card_json, due, reps FROM memory_cards "
            "WHERE card_id=?", (cid,))[0]
        self.assertEqual(before, after)
        self.assertEqual(study_db.db_query(
            "SELECT COUNT(*) FROM memory_review_log")[0][0], 0)

    def test_rating_validation(self):
        deck = self._deck()
        cid = self.svc.add_card(deck, "f", "b", now=NOW)
        for bad in (0, 5, -1):
            with self.assertRaises(ValueError):
                self.svc.review_card(cid, bad, now=NOW)
        self.svc.review_card(cid, 2, now=NOW)   # 1..4 accepted

    def test_deterministic_scheduling(self):
        """Same card + same rating sequence + same clocks ⇒ identical due
        outputs across two independent runs."""
        def run():
            deck = self.svc.create_deck(
                f"D{study_db.db_query('SELECT COUNT(*) FROM memory_decks')[0][0]}",
                now=NOW)
            cid = self.svc.add_card(deck, "f", "b", now=NOW)
            dues = []
            t = NOW
            for rating in (3, 3, 4, 2):
                out = self.svc.review_card(cid, rating, now=t)
                dues.append(out.next_due.isoformat())
                t = out.next_due
            return dues
        self.assertEqual(run(), run())


class DueCardsTest(SRSBase):
    def test_ordering_and_exclusions(self):
        deck = self._deck()
        c_old = self.svc.add_card(deck, "old", "b", now=NOW - timedelta(days=2))
        c_new = self.svc.add_card(deck, "newer", "b", now=NOW - timedelta(days=1))
        c_future = self.svc.add_card(deck, "future", "b", now=NOW)
        self.svc.review_card(c_future, 4, now=NOW)      # pushes due ahead
        c_susp = self.svc.add_card(deck, "susp", "b", now=NOW - timedelta(days=3))
        self.svc.suspend_card(c_susp)
        due = self.svc.get_due_cards(now=NOW)
        fronts = [c.front for c in due]
        self.assertEqual(fronts, ["old", "newer"])       # oldest-due first
        self.assertNotIn("future", fronts)
        self.assertNotIn("susp", fronts)

    def test_limit_respected(self):
        deck = self._deck()
        for i in range(5):
            self.svc.add_card(deck, f"f{i}", "b",
                              now=NOW - timedelta(hours=i + 1))
        self.assertEqual(len(self.svc.get_due_cards(limit=3, now=NOW)), 3)


class GlossarySyncTest(SRSBase):
    def test_idempotent_import(self):
        rows = [("ACID", "Atomicity, Consistency, Isolation, Durability"),
                ("WAL", "Write-Ahead Logging")]
        r1 = self.svc.sync_from_glossary(rows, now=NOW)
        self.assertEqual((r1["added"], r1["skipped"]), (2, 0))
        r2 = self.svc.sync_from_glossary(rows, now=NOW)
        self.assertEqual((r2["added"], r2["skipped"]), (0, 2))
        self.assertEqual(r1["deck_id"], r2["deck_id"])
        self.assertEqual(study_db.db_query(
            "SELECT COUNT(*) FROM memory_cards")[0][0], 2)


class StatsTest(SRSBase):
    def test_stats_and_reviews_by_day(self):
        deck = self._deck()
        cid = self.svc.add_card(deck, "f", "b", now=NOW)
        self.svc.add_card(deck, "f2", "b2", now=NOW)
        self.svc.review_card(cid, 3, now=NOW)
        s = self.svc.stats(now=NOW)
        self.assertEqual(s.total_cards, 2)
        self.assertEqual(s.reviewed_today, 1)
        self.assertEqual(s.current_streak_days, 1)
        self.assertIsNone(s.retention_estimate)   # < 20 reviews
        by_day = self.svc.reviews_by_day(days=7, now=NOW)
        self.assertEqual(by_day.get(NOW.date().isoformat()), 1)


class ResyncTest(SRSBase):
    def test_repairs_corrupted_columns(self):
        deck = self._deck()
        cid = self.svc.add_card(deck, "f", "b", now=NOW)
        study_db.db_exec(
            "UPDATE memory_cards SET due='1999-01-01T00:00:00+00:00', "
            "state='review' WHERE card_id=?", (cid,))
        self.assertEqual(self.svc.resync(), 1)
        view = self.svc.get_card(cid)
        self.assertEqual(view.state, "new")
        self.assertEqual(view.due, NOW)
        self.assertEqual(self.svc.resync(), 0)   # second pass: nothing to fix


class ZoneDefaultTest(SRSBase):
    """QA-19 left add_card's default on the old vocabulary. The validator
    already speaks the new one, so an omitted zone must follow zones.DEFAULT
    and the module must not keep a tier literal of its own."""

    def test_omitted_zone_is_a_member_of_tiers(self):
        cid = self.svc.add_card(self._deck(), "front", "back", now=NOW)
        self.assertIn(self.svc.get_card(cid).zone, zones.TIERS)

    def test_default_is_the_zones_constant_not_a_literal(self):
        default = inspect.signature(
            srs.SRSService.add_card).parameters["zone"].default
        self.assertEqual(default, zones.DEFAULT)
        expr = _add_card_zone_default_expr()
        self.assertNotIsInstance(expr, ast.Constant)
        if isinstance(expr, ast.Name):
            self.assertIn(expr.id, {"_DEFAULT_ZONE", "DEFAULT"})
        elif isinstance(expr, ast.Attribute):
            self.assertEqual(expr.attr, "DEFAULT")
        else:
            self.fail(f"zone default must reference zones.DEFAULT, got {ast.dump(expr)}")
        cid = self.svc.add_card(self._deck(), "front", "back", now=NOW)
        self.assertEqual(self.svc.get_card(cid).zone, zones.DEFAULT)

    def test_explicit_tiers_still_validate(self):
        deck = self._deck()
        for tier in zones.TIERS:
            with self.subTest(tier=tier):
                cid = self.svc.add_card(deck, tier, "back", zone=tier, now=NOW)
                self.assertEqual(self.svc.get_card(cid).zone, tier)
        with self.assertRaises(ValueError):
            self.svc.add_card(deck, "front", "back", zone="BLUE", now=NOW)

    def test_fresh_database_accepts_the_default_zone(self):
        # D-06 (2026-12-10) INVERTED THIS TEST'S PRECONDITION, and that
        # is the point rather than a problem. It used to assert
        #     assertIn("'GREEN'", study_db.STUDY_SCHEMA)
        # to record that the RAW schema still declared the pre-QA-19
        # vocabulary, so a fresh table had to be rebuilt by the migration
        # before it would accept a current tier. D-06 fixed the schema at
        # source, so the old words are gone from it and there is nothing
        # to rebuild on a fresh install. The test's actual subject -- that
        # a brand-new database accepts zones.DEFAULT -- is unchanged and
        # is still proved by the last two lines.
        self.assertFalse(db_location.is_live_db(study_db.STUDY_DB))
        self.assertNotIn("'GREEN'", study_db.STUDY_SCHEMA)
        self.assertIn(f"'{zones.DEFAULT}'", study_db.STUDY_SCHEMA)
        sql = study_db.db_query(
            "SELECT sql FROM sqlite_master WHERE type='table' "
            "AND name='memory_cards'")[0][0]
        self.assertNotIn("'GREEN'", sql)
        habits = study_db.db_query("SELECT COUNT(*) FROM habits")[0][0]
        self.assertEqual(habits, 0)
        cid = self.svc.add_card(self._deck(), "front", "back", now=NOW)
        self.assertIn(self.svc.get_card(cid).zone, zones.TIERS)

    def test_srs_module_has_no_tier_literals(self):
        text = Path(srs.__file__).read_text(encoding="utf-8")
        for word in ("GREEN", "YELLOW", "RED", "LIGHT", "MEDIUM", "HEAVY"):
            with self.subTest(word=word):
                self.assertIsNone(
                    re.search(rf"\b{word}\b", text),
                    f"{word} still appears in lyceum/srs.py")


def _add_card_zone_default_expr():
    tree = ast.parse(Path(srs.__file__).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "add_card":
            for arg, expr in zip(node.args.kwonlyargs, node.args.kw_defaults):
                if arg.arg == "zone" and expr is not None:
                    return expr
    raise AssertionError("add_card has no zone default")


class UnavailableTest(unittest.TestCase):
    def test_construction_raises_cleanly_when_fsrs_missing(self):
        orig = srs.SRS_AVAILABLE
        srs.SRS_AVAILABLE = False
        try:
            with self.assertRaises(srs.SRSUnavailableError):
                srs.SRSService(study_db)
        finally:
            srs.SRS_AVAILABLE = orig


class CompanionReviewFormatTest(unittest.TestCase):
    """Batch 13 (Q53 Option A): pure plain-English companion formatting."""

    def test_format_interval_short_human_buckets(self):
        self.assertEqual(srs.format_interval_short(0.0), "1 min")
        self.assertEqual(srs.format_interval_short(1 / 1440), "1 min")
        self.assertEqual(srs.format_interval_short(6 / 1440), "~6 mins")
        self.assertEqual(srs.format_interval_short(10 / 1440), "~10 mins")
        self.assertEqual(srs.format_interval_short(0.05), "~1 hr")
        self.assertEqual(srs.format_interval_short(0.5), "~12 hrs")
        self.assertEqual(srs.format_interval_short(1.0), "1 day")
        self.assertEqual(srs.format_interval_short(3.2), "3 days")
        self.assertEqual(srs.format_interval_short(35.0), "~1 month")
        self.assertEqual(srs.format_interval_short(65.0), "~2 months")

    def test_format_rating_button_text_uses_companion_labels(self):
        self.assertEqual(
            srs.format_rating_button_text(1, 1 / 1440),
            "1  Still learning\n(1 min)",
        )
        self.assertEqual(
            srs.format_rating_button_text(2, 6 / 1440),
            "2  Tough\n(~6 mins)",
        )
        self.assertEqual(
            srs.format_rating_button_text(3, 3.0),
            "3  Got it!\n(3 days)",
        )
        self.assertEqual(
            srs.format_rating_button_text(4, 14.0),
            "4  Know it cold\n(14 days)",
        )
        self.assertEqual(srs.format_rating_button_text(3, None), "3  Got it!")
        with self.assertRaises(ValueError):
            srs.format_rating_button_text(5, 1.0)

    def test_format_review_feedback_names_term_and_comeback_time(self):
        msg = srs.format_review_feedback("Deductible", 3.0)
        self.assertIn("Deductible", msg)
        self.assertIn("3 days", msg)
        long_msg = srs.format_review_feedback("x" * 60, 0.001)
        self.assertIn("…", long_msg)
        self.assertIn("1 min", long_msg)


class CompanionReviewKernelTest(SRSBase):
    """Batch 13 (Q53 Option A): non-mutating FSRS previews and safe Glossary
    retirement without deleting review history."""

    def test_preview_rating_intervals_is_non_mutating_and_ordered(self):
        deck = self._deck()
        cid = self.svc.add_card(deck, "APR", "Annual percentage rate", now=NOW)
        before = self.svc.get_card(cid)
        previews = self.svc.preview_rating_intervals(cid, now=NOW)
        after = self.svc.get_card(cid)

        self.assertEqual(set(previews.keys()), {1, 2, 3, 4})
        self.assertLessEqual(previews[1], previews[2])
        self.assertLessEqual(previews[2], previews[3])
        self.assertLessEqual(previews[3], previews[4])
        # Must NEVER mutate the card or write a review log row!
        self.assertEqual((before.reps, before.lapses, before.state, before.due),
                         (after.reps, after.lapses, after.state, after.due))
        log_count = study_db.db_query(
            "SELECT COUNT(*) FROM memory_review_log")[0][0]
        self.assertEqual(log_count, 0)

    def test_retire_by_source_and_missing_sources_leave_manual_cards_alone(self):
        rows = [("APR", "Annual rate"), ("Co-pay", "Flat visit fee"), ("EOB", "Summary")]
        self.svc.sync_from_glossary(rows, now=NOW)
        manual_deck = self.svc.create_deck("Personal", now=NOW)
        self.svc.add_card(manual_deck, "My own card", "Keep me",
                          source_kind="manual", source_ref="manual-1", now=NOW)

        # Single glossary deletion retires only that glossary card (row kept!).
        self.assertEqual(self.svc.retire_by_source("glossary", "APR"), 1)
        self.assertEqual(self.svc.retire_by_source("glossary", "APR"), 0)
        due_fronts = [c.front for c in self.svc.get_due_cards(now=NOW)]
        self.assertNotIn("APR", due_fronts)
        self.assertIn("Co-pay", due_fronts)
        self.assertIn("My own card", due_fronts)

        # Missing-source sweep retires deleted glossary terms ("EOB") but keeps
        # active glossary terms ("Co-pay") and manual cards ("My own card").
        self.assertEqual(
            self.svc.retire_missing_sources("glossary", ["Co-pay"]), 1)
        due_after = [c.front for c in self.svc.get_due_cards(now=NOW)]
        self.assertEqual(sorted(due_after), ["Co-pay", "My own card"])
        # Archive law: rows are suspended, NEVER hard-deleted.
        total_rows = study_db.db_query(
            "SELECT COUNT(*) FROM memory_cards")[0][0]
        self.assertEqual(total_rows, 4)


if __name__ == "__main__":
    unittest.main()
