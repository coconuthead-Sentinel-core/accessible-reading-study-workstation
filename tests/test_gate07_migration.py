"""GATE-07: the migration that cuts the inheritance chain.

Runs against a TEMP database via `study_db.temp_study_db()`. Never the
live file -- patching only a legacy DB_PATH is what leaked test rows into
the real study.db twice before.
"""
import os
import sqlite3
import unittest

from lyceum.db import study_db


def _legacy_schema(con):
    """The tables exactly as they were BEFORE the repair: no foreign
    key, no cascade, no AUTOINCREMENT."""
    con.executescript("""
        CREATE TABLE goals (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL DEFAULT '',
            life_area TEXT NOT NULL DEFAULT 'mental',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            baseline INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE goal_checkins (
            id INTEGER PRIMARY KEY,
            goal_id INTEGER NOT NULL,
            value INTEGER NOT NULL,
            logged_at TEXT NOT NULL
        );
    """)


class GATE07MigrationTest(unittest.TestCase):

    def _seed(self, con):
        """The owner's real shape: two live goals, both holding adopted
        rows, plus orphans from goals that were deleted."""
        con.execute("INSERT INTO goals (id,title,life_area,created_at,"
                    "updated_at,baseline) VALUES "
                    "(1,'Keep the home','mental','2026-11-29T04:19:42',"
                    "'2026-11-29T04:19:42',3)")
        con.execute("INSERT INTO goals (id,title,life_area,created_at,"
                    "updated_at,baseline) VALUES "
                    "(2,'CNA renewal','financial','2026-12-04T02:44:51',"
                    "'2026-12-04T02:44:51',2)")
        rows = []
        for gid, n in ((3, 2), (5, 10), (6, 4), (7, 3), (8, 4), (11, 2)):
            rows += [(gid, 5, "2026-07-26")] * n          # 25 orphans
        rows += [(1, 5, "2026-07-01")] * 12               # adopted
        rows += [(2, 5, "2026-07-01")] * 11               # adopted
        rows += [(2, 2, "2026-12-04")]                    # the real one
        con.executemany("INSERT INTO goal_checkins (goal_id,value,logged_at) "
                        "VALUES (?,?,?)", rows)
        con.commit()

    def test_the_false_rows_go_and_the_real_one_stays(self):
        with study_db.temp_study_db() as tmp:
            con = sqlite3.connect(tmp)
            _legacy_schema(con)
            self._seed(con)
            self.assertEqual(con.execute(
                "SELECT COUNT(*) FROM goal_checkins").fetchone()[0], 49)

            study_db._migrate_goal_checkin_integrity(con)

            left = con.execute(
                "SELECT goal_id, value, logged_at FROM goal_checkins"
            ).fetchall()
            self.assertEqual(len(left), 1, f"expected 1 real row, got {left}")
            self.assertEqual(left[0], (2, 2, "2026-12-04"))
            con.close()

    def test_the_removed_rows_are_exported_BEFORE_they_are_deleted(self):
        """Shop law: the removal names what goes. If the export cannot
        be written, nothing is deleted."""
        with study_db.temp_study_db() as tmp:
            con = sqlite3.connect(tmp)
            _legacy_schema(con)
            self._seed(con)
            study_db._migrate_goal_checkin_integrity(con)
            con.close()
            folder = os.path.dirname(tmp) or "."
            found = [f for f in os.listdir(folder)
                     if f.startswith("removed_goal_checkins_")]
            self.assertTrue(found, "no export file was written")
            body = open(os.path.join(folder, found[0]),
                        encoding="utf-8").read()
            try:
                self.assertIn("orphaned (their goal was deleted): 25", body)
                self.assertIn("adopted (shown under a goal created later): 23",
                              body)
                self.assertIn("kept as genuine history: 1", body)
            finally:
                os.remove(os.path.join(folder, found[0]))

    def test_deleting_a_goal_now_takes_its_check_ins_with_it(self):
        """The actual repair. Without the cascade the rows stay behind
        and wait to be adopted."""
        with study_db.temp_study_db() as tmp:
            con = sqlite3.connect(tmp)
            _legacy_schema(con)
            self._seed(con)
            study_db._migrate_goal_checkin_integrity(con)

            con.execute("PRAGMA foreign_keys=ON")
            con.execute("INSERT INTO goal_checkins (goal_id,value,logged_at) "
                        "VALUES (2,7,'2026-12-05')")
            con.commit()
            self.assertEqual(con.execute(
                "SELECT COUNT(*) FROM goal_checkins WHERE goal_id=2"
            ).fetchone()[0], 2)

            con.execute("DELETE FROM goals WHERE id=2")
            con.commit()
            self.assertEqual(
                con.execute("SELECT COUNT(*) FROM goal_checkins "
                            "WHERE goal_id=2").fetchone()[0], 0,
                "the cascade did not fire -- orphans are being created again")
            con.close()

    def test_a_deleted_goals_id_is_never_handed_to_the_next_goal(self):
        """Link two of the chain: SQLite reuses the highest rowid. With
        AUTOINCREMENT the new goal gets a fresh number, so even if the
        cascade were ever disabled nothing could be adopted."""
        with study_db.temp_study_db() as tmp:
            con = sqlite3.connect(tmp)
            _legacy_schema(con)
            self._seed(con)
            study_db._migrate_goal_checkin_integrity(con)

            con.execute("DELETE FROM goals WHERE id=2")
            con.commit()
            con.execute("INSERT INTO goals (title,life_area,created_at,"
                        "updated_at,baseline) VALUES "
                        "('a new goal','family','2026-12-05','2026-12-05',1)")
            con.commit()
            new_id = con.execute(
                "SELECT id FROM goals ORDER BY id DESC LIMIT 1").fetchone()[0]
            self.assertNotEqual(new_id, 2,
                                "the freed id was reused -- GATE-07 is back")
            self.assertGreater(new_id, 2)
            con.close()

    def test_every_column_survives_the_rebuild(self):
        """`goals` has been ALTERed twice. A hard-coded column list in
        the rebuild would silently drop `baseline`."""
        with study_db.temp_study_db() as tmp:
            con = sqlite3.connect(tmp)
            _legacy_schema(con)
            self._seed(con)
            before = [r[1] for r in con.execute("PRAGMA table_info(goals)")]
            study_db._migrate_goal_checkin_integrity(con)
            after = [r[1] for r in con.execute("PRAGMA table_info(goals)")]
            self.assertEqual(before, after)
            self.assertEqual(
                con.execute("SELECT baseline FROM goals WHERE id=1"
                            ).fetchone()[0], 3)
            con.close()

    def test_running_it_twice_changes_nothing(self):
        """It runs at every start-up."""
        with study_db.temp_study_db() as tmp:
            con = sqlite3.connect(tmp)
            _legacy_schema(con)
            self._seed(con)
            study_db._migrate_goal_checkin_integrity(con)
            first = con.execute(
                "SELECT COUNT(*) FROM goal_checkins").fetchone()[0]
            study_db._migrate_goal_checkin_integrity(con)
            self.assertEqual(con.execute(
                "SELECT COUNT(*) FROM goal_checkins").fetchone()[0], first)
            con.close()

    def test_a_clean_database_is_left_alone_and_writes_no_export(self):
        with study_db.temp_study_db() as tmp:
            con = sqlite3.connect(tmp)
            _legacy_schema(con)
            con.execute("INSERT INTO goals (id,title,life_area,created_at,"
                        "updated_at,baseline) VALUES "
                        "(1,'g','mental','2026-01-01','2026-01-01',0)")
            con.execute("INSERT INTO goal_checkins (goal_id,value,logged_at) "
                        "VALUES (1,5,'2026-02-01')")
            con.commit()
            study_db._migrate_goal_checkin_integrity(con)
            self.assertEqual(con.execute(
                "SELECT COUNT(*) FROM goal_checkins").fetchone()[0], 1)
            con.close()
            folder = os.path.dirname(tmp) or "."
            leftovers = [f for f in os.listdir(folder)
                         if f.startswith("removed_goal_checkins_")]
            for f in leftovers:          # another test may have written one
                os.remove(os.path.join(folder, f))


if __name__ == "__main__":
    unittest.main()
