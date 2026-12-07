"""GATE-08 follow-up — normalise target dates written before the write-path fix.

GATE-08 made dates ISO as they enter the database. Rows already stored kept
whatever was typed ("12/10/2026"), and every accountability feature parses
ISO, so those goals read as NO DATE SET: they cannot go overdue, fall behind,
or be on track, and nothing says so. A fix applied only on the write path is
invisible to the rows that caused it.

Headless: STUDY_DB is repointed at a temp file.
"""
import os
import sqlite3
import tempfile
import unittest

from lyceum.db import study_db


class BackfillTest(unittest.TestCase):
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

    def _seed(self, target):
        con = study_db.connect()
        con.executescript(study_db.STUDY_SCHEMA)
        con.execute("INSERT INTO goals (title,target_date,created_at,updated_at)"
                    " VALUES ('legacy',?, 'x','x')", (target,))
        con.commit()
        con.close()

    def _target(self):
        con = sqlite3.connect(self.path)
        try:
            return con.execute("SELECT target_date FROM goals").fetchone()[0]
        finally:
            con.close()

    def test_us_format_is_normalised(self):
        """The owner's actual row: '12/10/2026'."""
        self._seed("12/10/2026")
        study_db.init_study_db()
        self.assertEqual(self._target(), "2026-12-10")

    def test_already_iso_is_left_alone(self):
        self._seed("2026-12-31")
        study_db.init_study_db()
        self.assertEqual(self._target(), "2026-12-31")

    def test_empty_stays_empty(self):
        """An absent date must not be invented into one (Law 5)."""
        self._seed("")
        study_db.init_study_db()
        self.assertEqual(self._target(), "")

    def test_unparseable_is_left_alone_not_blanked(self):
        """Losing what he typed would be worse than failing to parse it."""
        self._seed("sometime next spring")
        study_db.init_study_db()
        self.assertEqual(self._target(), "sometime next spring")

    def test_backfill_is_idempotent(self):
        self._seed("12/10/2026")
        study_db.init_study_db()
        study_db.init_study_db()
        self.assertEqual(self._target(), "2026-12-10")


if __name__ == "__main__":
    unittest.main()
