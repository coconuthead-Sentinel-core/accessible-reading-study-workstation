"""GATE-23 S1 migrations: habits.retired_on and habit_marks.status.

The load-bearing assertion is `test_existing_marks_backfill_as_done`.
DEFAULT 'done' is not a convenience: every row already in habit_marks was
written by a completion click, and the defect being fixed is the app
inferring failure from silence. Backfilling anything else would invent the
same data the defect invented.

Isolation: STUDY_DB is monkeypatched to a temp path. Patching DB_PATH alone
is not enough and pollutes the LIVE study.db.
"""

import os
import sqlite3
import tempfile
import unittest

from lyceum.db import study_db


class _TempDb(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.mkdtemp(prefix="sf_habit_")
        self.path = os.path.join(self._dir, "study.db")
        self._saved_study = study_db.STUDY_DB
        self._saved_path = getattr(study_db, "DB_PATH", None)
        study_db.STUDY_DB = self.path
        if self._saved_path is not None:
            study_db.DB_PATH = self.path

    def tearDown(self):
        study_db.STUDY_DB = self._saved_study
        if self._saved_path is not None:
            study_db.DB_PATH = self._saved_path
        try:
            os.remove(self.path)
        except OSError:
            pass
        try:
            os.rmdir(self._dir)
        except OSError:
            pass

    def cols(self, table):
        with sqlite3.connect(self.path) as con:
            return {r[1] for r in con.execute(
                "PRAGMA table_info(%s)" % table).fetchall()}


class TestFreshSchema(_TempDb):
    def test_a_fresh_database_has_both_columns(self):
        study_db.init_study_db()
        self.assertIn("retired_on", self.cols("habits"))
        self.assertIn("status", self.cols("habit_marks"))

    def test_a_new_habit_starts_unretired(self):
        study_db.init_study_db()
        with sqlite3.connect(self.path) as con:
            con.execute(
                "INSERT INTO habits (cue,new_habit,two_min,created_at,"
                "updated_at) VALUES ('after coffee','read','one page',"
                "'2026-12-07T00:00:00','2026-12-07T00:00:00')")
            row = con.execute("SELECT retired_on FROM habits").fetchone()
        self.assertEqual(row[0], "")

    def test_a_new_mark_defaults_to_done(self):
        study_db.init_study_db()
        with sqlite3.connect(self.path) as con:
            con.execute("INSERT INTO habit_marks (habit_id,day,created_at) "
                        "VALUES (1,'2026-12-07','2026-12-07T00:00:00')")
            row = con.execute("SELECT status FROM habit_marks").fetchone()
        self.assertEqual(row[0], "done")

    def test_a_mark_can_be_stored_as_missed(self):
        study_db.init_study_db()
        with sqlite3.connect(self.path) as con:
            con.execute(
                "INSERT INTO habit_marks (habit_id,day,status,created_at) "
                "VALUES (1,'2026-12-06','missed','2026-12-07T00:00:00')")
            row = con.execute(
                "SELECT status FROM habit_marks "
                "WHERE habit_id=1 AND day='2026-12-06'").fetchone()
        self.assertEqual(row[0], "missed")

    def test_a_redirected_database_is_genuinely_empty(self):
        # GATE-33. This test is how the contamination was found: an
        # unqualified SELECT returned 'done' from a row this test never
        # wrote. init_study_db() was copying the owner's legacy OneDrive
        # database into whatever path STUDY_DB pointed at, so no headless
        # test was ever running against a fresh schema.
        study_db.init_study_db()
        with sqlite3.connect(self.path) as con:
            for table in ("habits", "habit_marks", "time_log",
                          "daily_review", "goals", "planner_tasks"):
                n = con.execute(
                    "SELECT COUNT(*) FROM %s" % table).fetchone()[0]
                self.assertEqual(n, 0, "%s came up with %d rows" % (table, n))


class TestMigration(_TempDb):
    def _old_schema(self):
        """The tables as they stood before this batch, with real rows."""
        with sqlite3.connect(self.path) as con:
            con.execute("""CREATE TABLE habits (
                id INTEGER PRIMARY KEY,
                cue TEXT NOT NULL DEFAULT '',
                new_habit TEXT NOT NULL DEFAULT '',
                two_min TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL)""")
            con.execute("""CREATE TABLE habit_marks (
                habit_id INTEGER NOT NULL,
                day TEXT NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY (habit_id, day))""")
            con.execute(
                "INSERT INTO habits (id,cue,new_habit,two_min,created_at,"
                "updated_at) VALUES (1,'after work','quit smoking','one day',"
                "'2026-06-15T10:00:00','2026-06-15T10:00:00')")
            for day in ("2026-06-16", "2026-06-17", "2026-11-17"):
                con.execute(
                    "INSERT INTO habit_marks (habit_id,day,created_at) "
                    "VALUES (1,?,'2026-06-16T10:00:00')", (day,))

    def test_migration_adds_both_columns_and_keeps_the_rows(self):
        self._old_schema()
        study_db.init_study_db()
        self.assertIn("retired_on", self.cols("habits"))
        self.assertIn("status", self.cols("habit_marks"))
        with sqlite3.connect(self.path) as con:
            self.assertEqual(
                con.execute("SELECT COUNT(*) FROM habits").fetchone()[0], 1)
            self.assertEqual(
                con.execute(
                    "SELECT COUNT(*) FROM habit_marks").fetchone()[0], 3)

    def test_existing_marks_backfill_as_done(self):
        # Load-bearing. These three rows were completion clicks. Anything
        # other than 'done' would invent the data the defect invented.
        self._old_schema()
        study_db.init_study_db()
        with sqlite3.connect(self.path) as con:
            rows = con.execute(
                "SELECT status FROM habit_marks").fetchall()
        self.assertEqual({r[0] for r in rows}, {"done"})

    def test_existing_habits_are_not_retired_by_the_migration(self):
        # Retiring a habit is the owner's statement, not a side effect of an
        # upgrade -- even for the ones plainly abandoned in June.
        self._old_schema()
        study_db.init_study_db()
        with sqlite3.connect(self.path) as con:
            self.assertEqual(
                con.execute("SELECT retired_on FROM habits").fetchone()[0], "")

    def test_the_habit_text_survives_untouched(self):
        self._old_schema()
        study_db.init_study_db()
        with sqlite3.connect(self.path) as con:
            row = con.execute(
                "SELECT cue,new_habit,two_min FROM habits WHERE id=1"
            ).fetchone()
        self.assertEqual(row, ("after work", "quit smoking", "one day"))

    def test_running_the_migration_twice_is_harmless(self):
        self._old_schema()
        study_db.init_study_db()
        study_db.init_study_db()
        with sqlite3.connect(self.path) as con:
            self.assertEqual(
                con.execute(
                    "SELECT COUNT(*) FROM habit_marks").fetchone()[0], 3)

    def test_later_migrations_still_run_after_these(self):
        # An ALTER that raises inside executescript aborts the REST of the
        # script. This batch adds two migrations ahead of several others, so
        # a sibling column is checked to prove the chain did not break.
        self._old_schema()
        study_db.init_study_db()
        self.assertIn("at_time", self.cols("habits"))
        self.assertIn("environment", self.cols("wheel_of_life"))
        self.assertIn("goal_id", self.cols("planner_tasks"))


if __name__ == "__main__":
    unittest.main()
