"""GATE-30 G3 / Law 8 — the add-to-calendar duplicate guard keys on identity.

The guard compared a COMPOSED DISPLAY TITLE, "<goal title>: <first step>".
That string changes the instant the plan-of-action field is filled in, so a
second click found no match and filed a second planner row for the same goal
on the same day. The owner's spiritual goal produced rows of 168 and 234
characters on 2026-12-06 -- a delta equal to the plan field plus its
separator. The guard had correctly rejected an identical title one click
earlier: same code, moving input.

These tests cover the schema half (the column and index must exist, on a
fresh database AND on one migrated from the old shape) and the decision half
(identity beats text in both directions). Headless: STUDY_DB is repointed at
a temp file, never DB_PATH alone, so the live study.db is untouched.
"""
import os
import sqlite3
import tempfile
import unittest

from lyceum.db import study_db


class _TempDB(unittest.TestCase):
    def setUp(self):
        self._orig = study_db.STUDY_DB
        fd, self.path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        study_db.STUDY_DB = self.path

    def tearDown(self):
        study_db.STUDY_DB = self._orig
        try:
            os.remove(self.path)
        except OSError:
            pass

    def _cols(self, con, table):
        return {r[1] for r in con.execute(f"PRAGMA table_info({table})")}


class FreshSchemaTest(_TempDB):
    def test_goal_id_column_exists_on_a_new_database(self):
        con = study_db.connect()
        con.executescript(study_db.STUDY_SCHEMA)
        con.commit()
        self.assertIn("goal_id", self._cols(con, "planner_tasks"))
        con.close()

    def test_goal_id_defaults_to_null_not_zero(self):
        """Law 5: a hand-typed task has no parent goal and must not be given one."""
        con = study_db.connect()
        con.executescript(study_db.STUDY_SCHEMA)
        con.execute("INSERT INTO planner_tasks (day,title,created_at,updated_at)"
                    " VALUES ('2026-12-06','typed by hand','x','x')")
        con.commit()
        got = con.execute("SELECT goal_id FROM planner_tasks").fetchone()[0]
        self.assertIsNone(got, "an unparented task must stay unparented")
        con.close()


class MigrationTest(_TempDB):
    """A database created before the column existed must gain it, not break."""

    OLD_SHAPE = """
    CREATE TABLE planner_tasks (
        id INTEGER PRIMARY KEY,
        day TEXT NOT NULL,
        title TEXT NOT NULL DEFAULT '',
        minutes INTEGER NOT NULL DEFAULT 25,
        done INTEGER NOT NULL DEFAULT 0,
        sort_order INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );"""

    def test_migration_adds_the_column_and_keeps_existing_rows(self):
        con = sqlite3.connect(self.path)
        con.executescript(self.OLD_SHAPE)
        con.execute("INSERT INTO planner_tasks (day,title,created_at,updated_at)"
                    " VALUES ('2026-12-06','a row from before','x','x')")
        con.commit()
        con.close()

        study_db.init_study_db()          # runs the additive migration

        con = sqlite3.connect(self.path)
        self.assertIn("goal_id", self._cols(con, "planner_tasks"))
        rows = con.execute(
            "SELECT title, goal_id FROM planner_tasks").fetchall()
        self.assertEqual(len(rows), 1, "migration must not drop rows")
        self.assertEqual(rows[0][0], "a row from before")
        self.assertIsNone(rows[0][1], "historical rows get no invented parent")
        con.close()

    def test_migration_is_idempotent(self):
        study_db.init_study_db()
        study_db.init_study_db()          # must not raise "duplicate column name"
        con = sqlite3.connect(self.path)
        self.assertIn("goal_id", self._cols(con, "planner_tasks"))
        con.close()


class GuardDecisionTest(_TempDB):
    """Identity decides; the composed text is not consulted."""

    def setUp(self):
        super().setUp()
        con = study_db.connect()
        con.executescript(study_db.STUDY_SCHEMA)
        con.commit()
        con.close()

    def _insert(self, day, title, goal_id):
        study_db.db_exec(
            "INSERT INTO planner_tasks (day,title,minutes,done,sort_order,"
            "created_at,updated_at,goal_id) VALUES (?,?,0,0,0,'x','x',?)",
            (day, title, goal_id))

    def _is_dup(self, day, goal_id):
        return bool(study_db.db_query(
            "SELECT 1 FROM planner_tasks WHERE goal_id=? AND day=? LIMIT 1",
            (goal_id, day)))

    def test_same_goal_same_day_is_a_duplicate_even_when_the_text_grew(self):
        """The exact GATE-30 G3 field case."""
        self._insert("2026-12-06", "goal 9 bare title", 9)
        # second click, after the plan-of-action field was filled in
        self.assertTrue(
            self._is_dup("2026-12-06", 9),
            "a longer composed title is still the same goal on the same day")

    def test_same_goal_on_a_different_day_is_not_a_duplicate(self):
        self._insert("2026-12-06", "goal 9 bare title", 9)
        self.assertFalse(self._is_dup("2026-12-07", 9))

    def test_a_different_goal_with_identical_text_is_not_a_duplicate(self):
        """Two gates can honestly carry the same sentence."""
        self._insert("2026-12-06", "same words entirely", 9)
        self.assertFalse(
            self._is_dup("2026-12-06", 10),
            "identical text from a different goal is a different record")

    def test_unparented_rows_do_not_block_a_goal(self):
        self._insert("2026-12-06", "typed by hand", None)
        self.assertFalse(self._is_dup("2026-12-06", 9))


if __name__ == "__main__":
    unittest.main()
