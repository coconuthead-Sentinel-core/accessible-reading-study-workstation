"""Headless smoke test: the four rooms Batch 4 touched actually OPEN.

Why this file exists
--------------------
Every defect in this batch was found by reading code, and reading code is
exactly what cannot catch the failure mode these edits risk. A NameError
inside a Tk closure -- a widget referenced before it is built, a helper
renamed in one place and not another -- compiles cleanly, passes
``ast.parse``, passes every unit test of every kernel, and then raises the
first time the owner clicks the button. The sweep's own history says so:
the 1,150-line splice in Batch 3 produced a file that parsed.

So this opens the rooms.

Isolation, in order of how much damage each one prevents:

- ``study_db.STUDY_DB`` to a temp file, checked with ``assert_not_live_db``.
- ``HANDOFF_STATE_PATH`` to a temp file. Learned the hard way: the first run
  of this test as a scratch script wrote to the owner's real
  HANDOFF_STATE.json, because opening a room persists toolbar and geometry
  state. Nothing was corrupted, but a test that writes to the user's own
  settings file is a test with a side effect, and side effects are what this
  whole sweep is about.

Skips rather than fails when there is no display, so the suite still runs
on a machine without one.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import date, timedelta

try:
    import tkinter as tk
except Exception:                                    # pragma: no cover
    tk = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from lyceum.db import db_location, study_db

SEED = "2026-06-15T10:00:00"


def _display_available():
    if tk is None:
        return False
    try:
        r = tk.Tk()
        r.withdraw()
        r.destroy()
        return True
    except Exception:
        return False


@unittest.skipUnless(_display_available(), "no display available")
class RoomsOpenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._dir = tempfile.mkdtemp(prefix="sf_rooms_")
        cls._db = os.path.join(cls._dir, "study.db")
        cls._saved_db = study_db.STUDY_DB
        study_db.STUDY_DB = cls._db
        db_location.assert_not_live_db(study_db.STUDY_DB)
        study_db.init_study_db()
        cls._seed()

        import sentinel_personal_development as app_mod
        cls.app_mod = app_mod
        cls._saved_handoff = app_mod.HANDOFF_STATE_PATH
        app_mod.HANDOFF_STATE_PATH = os.path.join(cls._dir, "HANDOFF.json")

        cls.root = tk.Tk()
        cls.root.withdraw()
        cls.app = app_mod.BookReader(cls.root)
        cls.root.update()

    @classmethod
    def _seed(cls):
        con = sqlite3.connect(cls._db)
        con.execute(
            "INSERT INTO habits (id,cue,new_habit,two_min,created_at,"
            "updated_at) VALUES (1,'after work','read a page','one page',?,?)",
            (SEED, SEED))
        con.execute(
            "INSERT INTO habits (id,cue,new_habit,two_min,created_at,"
            "updated_at) VALUES (2,'after work','walk','one block',?,?)",
            (SEED, SEED))
        today = date.today()
        con.execute(
            "INSERT INTO habit_marks (habit_id,day,status,created_at) "
            "VALUES (1,?,'done',?)", ((today - timedelta(days=1)).isoformat(),
                                      SEED))
        con.execute(
            "INSERT INTO habit_marks (habit_id,day,status,created_at) "
            "VALUES (1,?,'missed',?)", ((today - timedelta(days=2)).isoformat(),
                                        SEED))
        con.execute(
            "INSERT INTO daily_review (review_date,did_right,do_differently,"
            "rating,created_at,updated_at) VALUES "
            "('2026-07-20','walked the gates','start earlier',4,?,?)",
            (SEED, SEED))
        con.execute(
            "INSERT INTO lag_measures (text,current,target,unit,active,"
            "created_at,updated_at) VALUES ('pounds lost',12,30,'lb',1,?,?)",
            (SEED, SEED))
        con.commit()
        con.close()

    @classmethod
    def tearDownClass(cls):
        try:
            cls.root.destroy()
        except Exception:
            pass
        study_db.STUDY_DB = cls._saved_db
        cls.app_mod.HANDOFF_STATE_PATH = cls._saved_handoff

    def _open(self, fn, attr):
        getattr(self.app, fn)()
        self.root.update()
        win = getattr(self.app, attr, None)
        self.assertIsNotNone(win, "%s did not set %s" % (fn, attr))
        self.assertTrue(win.winfo_exists(), "%s window is gone" % fn)
        return win

    def _close(self, win):
        try:
            win.destroy()
        except Exception:
            pass
        self.root.update()

    def test_review_room_opens(self):
        self._close(self._open("open_after_action_review", "_review_win"))

    def test_review_room_exposes_its_toolbar_hooks(self):
        win = self._open("open_after_action_review", "_review_win")
        hooks = getattr(self.app, "_review_hooks", None) or {}
        # "notify" is the GATE-20 H1 fix: without it the toolbar's refusals
        # go back to a status bar this room covers.
        for key in ("save", "today", "clear_today", "notify"):
            self.assertIn(key, hooks)
        self._close(win)

    def test_streak_tracker_opens(self):
        self._close(self._open("open_streak_tracker", "_tracker_win"))

    def test_lead_lag_opens(self):
        self._close(self._open("open_lead_lag", "_leadlag_win"))

    def test_time_log_opens(self):
        self._close(self._open("open_time_log", "_time_log_win"))

    def test_no_room_opens_full_screen_over_the_workspace(self):
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        for fn, attr in (("open_after_action_review", "_review_win"),
                         ("open_streak_tracker", "_tracker_win"),
                         ("open_lead_lag", "_leadlag_win"),
                         ("open_time_log", "_time_log_win")):
            win = self._open(fn, attr)
            self.assertLess(win.winfo_width(), sw - 40, fn)
            self.assertLess(win.winfo_height(), sh - 40, fn)
            self._close(win)

    def test_the_three_new_dock_targets_are_registered(self):
        # GATE-25 M3 / GATE-26 N8: four rooms were never added to the dock
        # map, so the toolbar did nothing in them.
        import inspect
        src = inspect.getsource(self.app._floating_toolbar_dock_to)
        for key in ('"leadlag"', '"tracker"', '"not_to_do"', '"review"',
                    '"time_check"'):
            self.assertIn(key, src)


@unittest.skipUnless(_display_available(), "no display available")
class HelperBehaviourTest(RoomsOpenTest):
    """The behaviour a click would reach, exercised without the click."""

    def test_an_unmarked_past_day_is_not_red(self):
        from lyceum import day_state as ds
        marks = self.app._habit_marks(1)
        three_ago = date.today() - timedelta(days=3)
        self.assertEqual(
            self.app._tracker_day_state(1, three_ago, None, marks),
            ds.UNRECORDED)

    def test_an_explicit_miss_reads_back_as_missed(self):
        from lyceum import day_state as ds
        marks = self.app._habit_marks(1)
        two_ago = date.today() - timedelta(days=2)
        self.assertEqual(
            self.app._tracker_day_state(1, two_ago, None, marks), ds.MISSED)

    def test_streak_maths_ignores_a_day_marked_missed(self):
        self.assertNotIn((date.today() - timedelta(days=2)).isoformat(),
                         self.app._habit_dates(1))

    def test_a_habit_can_be_retired_and_un_retired(self):
        self.assertTrue(self.app._habit_retire(2, True))
        self.assertTrue(self.app._habit_retired_on(2))
        self.assertTrue(self.app._habit_retire(2, False))
        self.assertEqual(self.app._habit_retired_on(2), "")

    def test_review_fetch_separates_blank_from_unreadable(self):
        self.assertEqual(self.app._review_fetch("1999-01-01"),
                         ("", "", 0, False, True))
        dr, dd, rt, exists, ok = self.app._review_fetch("2026-07-20")
        self.assertTrue(exists and ok)
        self.assertEqual(rt, 4)

    def test_the_prompt_budget_is_real_and_not_two_hundred_words(self):
        b = self.app._ai_prompt_budget()
        self.assertGreater(b.prompt_words, 500)

    def test_private_documents_do_not_route_into_onedrive(self):
        t = self.app._doc_target("July budget")
        self.assertFalse(t.synced)
        self.assertNotIn("OneDrive", t.directory)

    def test_a_measurement_is_not_parsed_as_money(self):
        self.assertEqual(self.app._measure("1,250.5"), 1250.5)
        self.assertEqual(self.app._measure("not a number"), 0.0)


if __name__ == "__main__":
    unittest.main()
