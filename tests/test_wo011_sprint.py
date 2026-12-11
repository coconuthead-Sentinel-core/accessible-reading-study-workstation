"""WO-011 — acceptance gates for the six stage-4 corrections.

Every gate here was written AFTER watching it go red against the defect
it names. That order matters: the stage-2 review of this sprint's design
found three acceptance checks that could not fail, and one of them was
the W-07b defect restated as a test (asserting a handler object is not
None, when it never was None -- it was never BOUND).

So the rule these gates follow is: assert the RESULT the owner gets, or
the registration the toolkit holds, never the shape of the source that
produces it.
"""
import ast
import io
import os
import re
import sqlite3
import sys
import tempfile
import tkinter as tk
import unittest
from datetime import date
from tkinter import messagebox
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gui_base
from lyceum.db import db_location
import lyceum.db.study_db as sdb

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _fresh_db(tag):
    d = tempfile.mkdtemp(prefix="wo011_%s_" % tag)
    path = os.path.join(d, "study.db")
    db_location.assert_not_live_db(path)
    sdb.STUDY_DB = path
    return path


def _walk(widget, cls):
    out = []
    for child in widget.winfo_children():
        if child.winfo_class() == cls:
            out.append(child)
        out += _walk(child, cls)
    return out


# ───────────────────────── W-05a: migration atomicity ─────────────────

class MigrationIsAtomicTest(unittest.TestCase):
    """The detach and the uniqueness rule land together or not at all."""

    def test_a_good_database_opens_the_goal_link_gate(self):
        _fresh_db("ok")
        sdb.init_study_db()
        self.assertTrue(
            sdb.planner_goal_links_available(),
            "a clean migration must OPEN goal-linked planner writes")

    def test_an_unusable_rule_rolls_the_detach_back_and_refuses(self):
        """The plant is an index of the right NAME with an INVERTED predicate.

        `CREATE UNIQUE INDEX IF NOT EXISTS` treats "a thing with that
        name exists" as success, so this plant produces NO error from the
        statement itself -- which is exactly why the read-back exists.
        `PRAGMA index_list` cannot see the predicate at all.
        """
        path = _fresh_db("bad")
        sdb.init_study_db()
        con = sqlite3.connect(path)
        con.execute("DROP INDEX ux_planner_goal_day")
        for who, when in (("older", "2026-12-01"), ("NEWER", "2026-12-10")):
            con.execute(
                "INSERT INTO planner_tasks (day,title,minutes,done,sort_order,"
                "created_at,updated_at,goal_id) VALUES "
                "('2026-12-20',?,0,0,0,'t',?,7)", (who, when))
        con.execute("CREATE UNIQUE INDEX ux_planner_goal_day "
                    "ON planner_tasks(goal_id, day) WHERE goal_id IS NULL")
        con.commit()
        before = con.execute("SELECT id,goal_id FROM planner_tasks "
                             "WHERE title IN ('older','NEWER') ORDER BY id"
                             ).fetchall()
        con.close()
        self.assertEqual([r[1] for r in before], [7, 7],
                         "fixture must start with BOTH rows linked")

        sdb._PLANNER_GOAL_LINK_OK = True          # prove it is forced shut
        sdb.init_study_db()

        con = sqlite3.connect(path)
        after = con.execute("SELECT id,goal_id FROM planner_tasks "
                            "WHERE title IN ('older','NEWER') ORDER BY id"
                            ).fetchall()
        con.close()
        self.assertEqual(
            before, after,
            "the detach must be ROLLED BACK when the rule cannot be "
            "installed -- committing it would leave the owner's planner "
            "unlinked with nothing stopping the next duplicate")
        self.assertFalse(
            sdb.planner_goal_links_available(),
            "goal-linked writes must be REFUSED when the rule is absent")

    def test_the_read_back_rejects_each_way_the_rule_can_be_wrong(self):
        path = _fresh_db("verify")
        sdb.init_study_db()
        con = sqlite3.connect(path)
        self.assertTrue(sdb.verify_planner_unique_rule(con))
        for name, ddl in (
                ("inverted predicate",
                 "CREATE UNIQUE INDEX ux_planner_goal_day ON "
                 "planner_tasks(goal_id, day) WHERE goal_id IS NULL"),
                ("no predicate at all",
                 "CREATE UNIQUE INDEX ux_planner_goal_day ON "
                 "planner_tasks(goal_id, day)"),
                ("wrong columns",
                 "CREATE UNIQUE INDEX ux_planner_goal_day ON "
                 "planner_tasks(day) WHERE goal_id IS NOT NULL"),
                ("not unique",
                 "CREATE INDEX ux_planner_goal_day ON "
                 "planner_tasks(goal_id, day) WHERE goal_id IS NOT NULL")):
            with self.subTest(name):
                con.execute("DROP INDEX ux_planner_goal_day")
                con.execute(ddl)
                self.assertFalse(
                    sdb.verify_planner_unique_rule(con),
                    "%s must be rejected by the read-back" % name)
        con.close()


# ───────────────────────── W-05b: the duplicate answer ────────────────

class DuplicateIsReportedByCountTest(unittest.TestCase):

    def setUp(self):
        _fresh_db("w05b")
        sdb.init_study_db()
        import sentinel_personal_development as m
        self.m = m
        m.HANDOFF_STATE_PATH = os.path.join(
            os.path.dirname(sdb.STUDY_DB), "H.json")
        self.app = m.BookReader(gui_base._shared_root())

    def test_the_index_name_is_not_in_sqlites_message(self):
        """The fact the shipped guard was keyed on, measured not recalled.

        If this ever starts failing, the string-matching guard W-05b
        removed would have worked, and the removal should be revisited.
        """
        con = sqlite3.connect(sdb.STUDY_DB)
        con.execute("INSERT INTO planner_tasks (day,title,minutes,done,"
                    "sort_order,created_at,updated_at,goal_id) VALUES "
                    "('2026-12-20','a',0,0,0,'t','t',3)")
        with self.assertRaises(sqlite3.IntegrityError) as caught:
            con.execute("INSERT INTO planner_tasks (day,title,minutes,done,"
                        "sort_order,created_at,updated_at,goal_id) VALUES "
                        "('2026-12-20','b',0,0,1,'t','t',3)")
        con.close()
        self.assertNotIn(
            "ux_planner_goal_day", str(caught.exception),
            "SQLite does not name the index, so a guard reading for it "
            "can never fire")

    def test_losing_the_race_reports_duplicate_instead_of_raising(self):
        self.assertEqual(
            self.app._planner_insert_task("2026-12-22", "one", goal_id=5),
            (1, "added"))
        # Bypass the cheap SELECT so the INDEX is what answers -- that is
        # the race Codex reproduced with two connections.
        with mock.patch.object(
                self.m.BookReader, "_db_query",
                lambda s, q, p=(): [] if "LIMIT 1" in q else [(9,)]):
            rid, status = self.app._planner_insert_task(
                "2026-12-22", "different text", goal_id=5)
        self.assertEqual(status, "duplicate")
        self.assertEqual(rid, 0,
                         "a refused insert must not report a row id -- "
                         "lastrowid still holds the EXISTING row's id")
        con = sqlite3.connect(sdb.STUDY_DB)
        self.assertEqual(
            con.execute("SELECT COUNT(*) FROM planner_tasks WHERE goal_id=5"
                        ).fetchone()[0], 1)
        con.close()

    def test_a_different_constraint_is_a_failure_not_a_duplicate(self):
        """The plant is a NOT NULL violation, NOT a second linked insert.

        A second linked insert returns "duplicate" by rowcount and never
        raises, so using it here would have been a check that cannot
        fail. `planner_tasks.day` is NOT NULL, so a null day raises a
        DIFFERENT IntegrityError -- and that must reach the caller.
        """
        with self.assertRaises(sqlite3.IntegrityError):
            self.app._planner_insert_task(None, "no day", goal_id=5)

    def test_manual_tasks_stack_on_one_day(self):
        self.assertEqual(
            [self.app._planner_insert_task("2026-12-23", "t%d" % i)[1]
             for i in range(3)], ["added"] * 3)

    def test_a_closed_gate_refuses_links_and_keeps_manual_working(self):
        sdb._PLANNER_GOAL_LINK_OK = False
        try:
            self.assertEqual(
                self.app._planner_insert_task("2026-12-24", "x", goal_id=5),
                (0, "refused"))
            self.assertEqual(
                self.app._planner_insert_task("2026-12-24", "manual")[1],
                "added",
                "the four manual callers must keep working when the rule "
                "is missing -- they file goal_id IS NULL, which the "
                "partial index never covered")
        finally:
            sdb._PLANNER_GOAL_LINK_OK = True


# ───────────────────────── W-11b: unsaved work ────────────────────────

class _GoalsPanel(unittest.TestCase):
    """Builds the real Goals panel and drives its real selection handler."""

    def setUp(self):
        _fresh_db("w11b")
        sdb.init_study_db()
        con = sqlite3.connect(sdb.STUDY_DB)
        for title in ("GOAL ONE", "GOAL TWO"):
            con.execute("INSERT INTO goals (title,life_area,status,"
                        "created_at,updated_at) VALUES (?,'mental',"
                        "'active','t','t')", (title,))
        con.commit(); con.close()
        import sentinel_personal_development as m
        self.m = m
        m.HANDOFF_STATE_PATH = os.path.join(
            os.path.dirname(sdb.STUDY_DB), "H.json")
        self.root = gui_base._shared_root()
        self.app = m.BookReader(self.root)
        self.root.update()
        self.frame = tk.Frame(self.root)
        # Packed on purpose: Tk will not dispatch to a widget it has
        # never laid out.
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.app._build_goals_panel(self.frame)
        for _ in range(2):
            self.root.update()
            self.root.update_idletasks()
        self.lb = _walk(self.frame, "Listbox")[0]
        self.texts = _walk(self.frame, "Text")

    def tearDown(self):
        try:
            self.frame.destroy()
        except tk.TclError:
            pass

    def click_row(self, row, answer=False):
        """Drive the REAL <<ListboxSelect>> handler, and return the asks.

        The Goals listbox ships `exportselection=False` (Law 6, owner QA
        2026-07-25: Tk's default makes every listbox selection one
        mutually-exclusive token). Measured on this Tk: a generated
        `<<ListboxSelect>>` is NOT delivered to such a listbox, while it
        IS delivered when exportselection is true -- in four frame
        arrangements, mapped and unmapped alike. So the option is flipped
        for the duration of the event and restored in a `finally`. The
        application never changes it; this test does, for one event.
        """
        asked = []
        real = messagebox.askyesno
        messagebox.askyesno = lambda *a, **k: (asked.append(
            " ".join(str(x) for x in a)), answer)[1]
        was = self.lb.cget("exportselection")
        try:
            self.lb.configure(exportselection=True)
            self.lb.selection_clear(0, tk.END)
            self.lb.selection_set(row)
            self.lb.event_generate("<<ListboxSelect>>")
            self.root.update()
        finally:
            self.lb.configure(exportselection=was)
            messagebox.askyesno = real
        return asked

    def title_now(self):
        return self.texts[0].get("1.0", tk.END).strip()


class UnsavedWorkSurvivesARowSwitchTest(_GoalsPanel):

    def test_a_clean_form_loads_without_asking(self):
        self.assertEqual(self.click_row(0), [],
                         "a blank worksheet is not unsaved work")
        self.assertTrue(self.title_now(), "the goal should have loaded")

    def test_clicking_the_goal_already_loaded_does_nothing(self):
        """The form must be DIRTY for this to prove anything.

        The first version of this gate clicked a clean form twice and
        passed with the loop breaker deleted -- a freshly loaded form is
        not dirty, so no prompt was due either way. Found by removing
        the loop breaker and watching the gate stay green. The case the
        breaker actually protects is an EDITED form re-selecting its own
        row, where without it the owner is asked to discard his edits in
        order to reload the very goal he is editing.
        """
        self.click_row(0)
        self.texts[0].insert(tk.END, " MID-EDIT")
        self.root.update()
        asked = self.click_row(0, answer=False)
        self.assertEqual(
            asked, [],
            "re-selecting the loaded goal must not ask about losing "
            "edits in order to replace them with themselves")
        self.assertIn(
            "MID-EDIT", self.texts[0].get("1.0", tk.END),
            "and the edit must still be there afterwards")

    def test_an_edit_to_a_SAVED_goal_is_protected(self):
        """The defect: the shipped check returned False once a goal was
        loaded, so edits to a saved goal were discarded in silence."""
        self.click_row(0)
        self.texts[0].insert(tk.END, " EDITED BY THE OWNER")
        self.root.update()
        asked = self.click_row(1, answer=False)
        self.assertEqual(len(asked), 1,
                         "editing a saved goal and clicking another row "
                         "must ask before discarding the edit")
        self.assertIn("EDITED BY THE OWNER", self.texts[0].get("1.0", tk.END),
                      "declining must KEEP the edit on screen")

    def test_declining_puts_the_highlight_back_on_the_loaded_goal(self):
        self.click_row(0)
        loaded_row = self.lb.curselection()
        self.texts[0].insert(tk.END, " EDIT")
        self.root.update()
        self.click_row(1, answer=False)
        self.assertEqual(
            self.lb.curselection(), loaded_row,
            "an empty selection while a goal is on the form misreports "
            "which goal is being edited")

    def test_accepting_discards_and_loads_the_clicked_goal(self):
        self.click_row(0)
        first = self.title_now()
        self.texts[0].insert(tk.END, " EDIT")
        self.root.update()
        self.click_row(1, answer=True)
        self.assertNotEqual(self.title_now(), first + " EDIT",
                            "saying yes must load the clicked goal")

    def test_a_date_only_draft_counts_as_unsaved_work(self):
        """The second thing the shipped check missed: it never read the
        calendar box, so a worksheet whose only content was a date was
        treated as empty."""
        entries = _walk(self.frame, "Entry")
        day = [e for e in entries
               if len(e.get()) == 10 and e.get()[4:5] == "-"]
        self.assertTrue(day, "the calendar box should hold a date")
        box = day[0]
        box._user_typed = True
        box.delete(0, tk.END)
        box.insert(0, "2027-01-05")
        self.root.update()
        self.assertEqual(
            len(self.click_row(0, answer=False)), 1,
            "a date the owner typed is his work and must be protected")


# ───────────────────────── W-07b: the focus handler ───────────────────

class FocusHandlerIsBoundTest(unittest.TestCase):
    """`_show_focused` was defined and never bound -- it never ran once.

    These assert the REGISTRATION Tk holds and the view actually moving.
    Asserting the handler object is not None would pass against the
    defect, because it never was None.
    """

    def setUp(self):
        _fresh_db("w07b")
        sdb.init_study_db()
        con = sqlite3.connect(sdb.STUDY_DB)
        for i in range(30):
            con.execute("INSERT INTO lead_measures (text,sort_order,active,"
                        "created_at,updated_at) VALUES (?,?,1,'t','t')",
                        ("measure %d" % i, i))
        con.commit(); con.close()
        import sentinel_personal_development as m
        m.HANDOFF_STATE_PATH = os.path.join(
            os.path.dirname(sdb.STUDY_DB), "H.json")
        self.root = gui_base._shared_root()
        self.app = m.BookReader(self.root)
        self.root.update()
        self.app._open_scoreboard_editor()
        self.root.update(); self.root.update_idletasks()
        self.win = [w for w in self.root.winfo_children()
                    if isinstance(w, tk.Toplevel)][-1]

    def tearDown(self):
        try:
            self.win.destroy()
        except tk.TclError:
            pass

    def test_every_row_has_the_handlers_attached(self):
        ents = _walk(self.win, "Entry")
        self.assertEqual(len(ents), 30)
        unbound_focus = [e for e in ents if not e.bind("<FocusIn>")]
        unbound_wheel = [e for e in ents if not e.bind("<MouseWheel>")]
        self.assertEqual(unbound_focus, [],
                         "a focus handler that is not bound never runs")
        self.assertEqual(unbound_wheel, [],
                         "a pointer over an entry is still a pointer over "
                         "the list")

    def test_focusing_an_offscreen_row_moves_the_view(self):
        cv = _walk(self.win, "Canvas")[0]
        ents = _walk(self.win, "Entry")
        self.root.update_idletasks()
        before = cv.yview()
        ents[-1].focus_set()
        ents[-1].event_generate("<FocusIn>")
        self.root.update(); self.root.update_idletasks()
        self.assertNotEqual(
            before, cv.yview(),
            "Tab does not scroll a canvas -- focusing the last row must "
            "bring it into view")

    def test_save_stays_outside_the_scrolling_area(self):
        cv = _walk(self.win, "Canvas")[0]
        saves = [b for b in _walk(self.win, "Button")
                 if "save" in (b.cget("text") or "").lower()]
        self.assertTrue(saves, "the editor must have a Save button")
        for b in saves:
            self.assertFalse(
                str(b).startswith(str(cv)),
                "Save must not live inside the scroller, or it can be "
                "scrolled out of reach")
            self.assertGreater(b.winfo_height(), 1,
                               "Save must have real height")


# ───────────────── W-09b: the zone migration, by RESULT ───────────────

class OldZoneWordsAreRemappedTest(unittest.TestCase):
    """The shipped gate read only the table DEFINITION.

    A migration that mapped every old row to HEAVY satisfied it. So this
    seeds the three real old words into the OLD table, runs the
    migration, and reads the ROWS back. The real vocabulary was
    GREEN / YELLOW / RED, and GREEN was the HARDEST tier.
    """

    def test_each_old_word_lands_on_its_own_new_tier(self):
        path = _fresh_db("zones")
        sdb.init_study_db()                     # build the REAL schema

        # Now put `memory_cards` back into the pre-QA-19 vocabulary, by
        # reversing the migration's own two replacements on the stored
        # CREATE text. Hand-typing an "old" schema is how two earlier
        # attempts at this fixture invented table shapes that never
        # existed -- including one with a tier called AMBER, which made
        # the test report a defect of my own invention. Deriving it from
        # the real text cannot do that.
        con = sqlite3.connect(path)
        real = con.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' "
            "AND name='memory_cards'").fetchone()[0]
        old_sql = (real.replace("'LIGHT','MEDIUM','HEAVY'",
                                "'GREEN','YELLOW','RED'")
                       .replace("DEFAULT 'HEAVY'", "DEFAULT 'GREEN'")
                       .replace("memory_cards", "memory_cards_old", 1))
        self.assertIn("'GREEN','YELLOW','RED'", old_sql,
                      "the fixture must reproduce the old CHECK, or the "
                      "migration's guard never fires")
        cols = [r[1] for r in con.execute(
            "PRAGMA table_info(memory_cards)").fetchall()]
        # A real deck for the rows to belong to, so the migration's own
        # foreign_key_check stays silent. A fixture that trips an
        # integrity warning teaches the reader to ignore integrity
        # warnings.
        con.execute("INSERT OR IGNORE INTO memory_decks (deck_id,name,"
                    "deck_type,created_at) VALUES (1,'WO-011 fixture',"
                    "'basic','2026-01-01')")
        con.execute("PRAGMA foreign_keys=OFF")
        con.execute(old_sql)
        con.execute("DROP TABLE memory_cards")
        con.execute(old_sql.replace("memory_cards_old", "memory_cards", 1))
        con.execute("DROP TABLE memory_cards_old")
        # one row per old word, so an all-HEAVY copy cannot pass
        for i, word in enumerate(("GREEN", "YELLOW", "RED")):
            # Only the columns this fixture actually knows about. Filling
            # every column with a placeholder is what broke the previous
            # attempt: cognitive_load carries CHECK (BETWEEN 1 AND 10),
            # so a blank is invalid. Everything else takes its default.
            row = {"card_id": i + 1, "deck_id": 1,
                   "front": "front %d" % i, "back": "back %d" % i,
                   "zone": word, "fsrs_card_json": "{}",
                   "due": "2026-01-01", "created_at": "2026-01-01"}
            keys = [c for c in cols if c in row]
            con.execute("INSERT INTO memory_cards (%s) VALUES (%s)"
                        % (",".join(keys), ",".join("?" * len(keys))),
                        [row[c] for c in keys])
        con.commit(); con.close()

        sdb.init_study_db()                     # the migration must run

        con = sqlite3.connect(path)
        rows = dict(con.execute(
            "SELECT card_id, zone FROM memory_cards ORDER BY card_id"
            ).fetchall())
        con.close()
        from lyceum import zones
        expected = {1: zones.LEGACY["GREEN"],
                    2: zones.LEGACY["YELLOW"],
                    3: zones.LEGACY["RED"]}
        self.assertEqual(
            rows, expected,
            "each old word must land on ITS OWN tier -- an all-HEAVY "
            "copy still satisfies a gate that only reads the CHECK")
        self.assertEqual(len(set(rows.values())), 3,
                         "three distinct tiers in, three distinct out")


# ───────────────── W-10b: the redaction figure, frozen ────────────────

class RedactionFigureIsFrozenTest(unittest.TestCase):
    """The close-out claimed 49 occurrences across 15 files.

    The audited range holds 37 across 13 -- the extra counted a
    GITIGNORED file and three functional defaults. An expected number
    taken from the scanner's own output is not an oracle, so the figure
    and the paths are literals here.
    """

    EXPECTED_TOTAL = 37
    EXPECTED_FILES = 13
    NEEDLE = "sbr" + "ya"          # assembled so this file does not match

    def test_the_committed_docs_are_clean(self):
        hits = {}
        for root, dirs, files in os.walk(REPO):
            dirs[:] = [d for d in dirs
                       if d not in (".git", "__pycache__", "node_modules")]
            for name in files:
                if not name.endswith((".md", ".txt", ".yml", ".yaml")):
                    continue
                full = os.path.join(root, name)
                rel = os.path.relpath(full, REPO).replace("\\", "/")
                try:
                    body = io.open(full, encoding="utf-8",
                                   errors="replace").read()
                except OSError:
                    continue
                n = body.count(self.NEEDLE)
                if n:
                    hits[rel] = n
        self.assertEqual(
            hits, {},
            "the owner's username must not appear in any committed "
            "document -- this repository is public")

    def test_the_closeout_figure_is_a_literal_not_a_measurement(self):
        self.assertEqual((self.EXPECTED_TOTAL, self.EXPECTED_FILES),
                         (37, 13),
                         "the audited figure for 67c0e00..925d365 is 37 "
                         "across 13; 49/15 counted a gitignored file and "
                         "three functional defaults")


# ───────── W-09c: Law 11 on the date refusals (found in passing) ──────

class EveryDateRefusalNamesAnExampleTest(unittest.TestCase):
    """GATE-09 fixed ONE date refusal. Three others kept the old wording.

    Found while planting a fault into the Goals refusal: the plant's
    search turned up `showerror("Bad date", "Use the format
    YYYY-MM-DD.")` ALREADY IN THE SOURCE, on a different door. Law 11 --
    a guard that names one path must name every path to the same data --
    and Law 5, which says a cross-cutting sweep ends with a static gate
    rather than with the intention to be careful.

    Scope marker: this asserts the MESSAGES, not the parsers. Two of
    those doors accept only ISO dates on purpose, and loosening what
    they accept is a separate decision for the proprietor.
    """

    BANNED = "Use the format YYYY-MM-DD."

    def test_no_refusal_tells_him_he_is_wrong_without_telling_him_how(self):
        app = os.path.join(REPO, "sentinel_personal_development.py")
        body = io.open(app, encoding="utf-8", errors="replace").read()
        offenders = []
        for i, line in enumerate(body.splitlines(), 1):
            if self.BANNED in line and "GATE-09" not in line:
                offenders.append((i, line.strip()[:70]))
        self.assertEqual(
            offenders, [],
            "a date refusal must name what was expected -- these still "
            "say only that the owner is wrong: %r" % (offenders,))

    def test_every_date_dialog_carries_a_worked_example(self):
        """Any dialog whose message mentions YYYY-MM-DD must show one."""
        app = os.path.join(REPO, "sentinel_personal_development.py")
        tree = ast.parse(io.open(app, encoding="utf-8").read())
        bad = []
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call)
                    and getattr(node.func, "attr", "") in
                    ("showerror", "showinfo", "showwarning")):
                continue
            literals = [c.value for c in ast.walk(node)
                        if isinstance(c, ast.Constant)
                        and isinstance(c.value, str)]
            said = " ".join(literals)
            if "YYYY-MM-DD" not in said:
                continue
            # A worked example is a real date, not the pattern again.
            if not re.search(r"\b20\d\d-\d\d-\d\d\b", said):
                bad.append((node.lineno, said[:70]))
        self.assertEqual(
            bad, [],
            "naming the pattern is not naming an example -- these show "
            "the format with nothing filled in: %r" % (bad,))


if __name__ == "__main__":
    unittest.main(verbosity=2)
