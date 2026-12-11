"""Batch 3 — D-07, D-08, D-09, verified by RENDERING, not by reading.

Why this file is not another static gate
----------------------------------------
These three fixes add Tk closures and move a packed widget. The sibling
file `test_rooms_smoke.py` already states the reason plainly: a
NameError inside a Tk closure compiles cleanly, passes `ast.parse`,
passes every kernel unit test, and then raises the first time the owner
clicks the button. D-08 adds a closure (`_echo_planner_day`) that calls
another closure defined further down the same function, and D-09 moves a
button row above the code that defines its command. Both are exactly
that failure mode. A static gate cannot see either one.

D-09's real question also cannot be answered statically: *is the Save
button still on the window?* That is a measurement, so it is measured --
the button's bottom edge against the window's height, after
`update_idletasks()`, because Tk defers layout and a geometry read taken
before it returns the PREVIOUS layout.

Isolation follows the house rule: STUDY_DB to a temp file checked with
`assert_not_live_db`, and HANDOFF_STATE_PATH redirected, because opening
a room persists toolbar and geometry state and would otherwise write to
the owner's real settings.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import date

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
class Batch3RenderTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._dir = tempfile.mkdtemp(prefix="sf_batch3_")
        cls._db = os.path.join(cls._dir, "study.db")
        cls._saved_db = study_db.STUDY_DB
        study_db.STUDY_DB = cls._db
        db_location.assert_not_live_db(study_db.STUDY_DB)
        study_db.init_study_db()

        # FIVE active lead measures: two beyond the three-slot form. This
        # is the state D-09 was filed for, and before the fix measures 4
        # and 5 were rendered in the room and unreachable in the editor.
        con = sqlite3.connect(cls._db)
        for i, text in enumerate(["studied 20 min", "walked", "no phone",
                                  "water", "bed by 10"]):
            con.execute(
                "INSERT INTO lead_measures (text,sort_order,active,"
                "created_at,updated_at) VALUES (?,?,1,?,?)",
                (text, i, SEED, SEED))
        con.commit()
        con.close()

        import sentinel_personal_development as app_mod
        cls.app_mod = app_mod
        cls._saved_handoff = app_mod.HANDOFF_STATE_PATH
        app_mod.HANDOFF_STATE_PATH = os.path.join(cls._dir, "HANDOFF.json")

        cls.root = tk.Tk()
        cls.root.withdraw()
        cls.app = app_mod.BookReader(cls.root)
        cls.root.update()

    @classmethod
    def tearDownClass(cls):
        try:
            cls.root.destroy()
        except Exception:
            pass
        study_db.STUDY_DB = cls._saved_db
        cls.app_mod.HANDOFF_STATE_PATH = cls._saved_handoff

    # ---------- D-09 ----------

    def _open_editor(self):
        self.app._open_scoreboard_editor()
        self.root.update()
        win = getattr(self.app, "_scoreboard_editor_win", None)
        self.assertIsNotNone(win, "the editor did not open at all")
        self.assertTrue(win.winfo_exists())
        win.update_idletasks()      # Tk defers layout; read AFTER this
        return win

    def _walk(self, w, kind):
        out = []
        for c in w.winfo_children():
            if c.winfo_class() == kind:
                out.append(c)
            out += self._walk(c, kind)
        return out

    def test_every_active_measure_gets_an_editable_box(self):
        win = self._open_editor()
        try:
            entries = self._walk(win, "Entry")
            self.assertEqual(
                len(entries), 5,
                "the editor rendered %d boxes for 5 active measures -- a "
                "measure the room displays is uneditable here, and because "
                "retiring IS emptying a box, it is also unretirable"
                % len(entries))
            shown = {e.get() for e in entries}
            self.assertIn("water", shown, "measure 4 is missing")
            self.assertIn("bed by 10", shown, "measure 5 is missing")
        finally:
            win.destroy()
            self.root.update()

    def test_the_save_button_is_still_on_the_window(self):
        # THE measurement. The window was a fixed 480x340 whose button row
        # packed LAST, and Tk starves the last-packed widget -- so two
        # extra rows pushed Save off the bottom edge. This dialog has
        # already shipped once with a working _save() and no way to reach
        # it, which is FB-015's shape exactly: the control exists, every
        # assertion passes, and the owner cannot see it.
        win = self._open_editor()
        try:
            saves = [b for b in self._walk(win, "Button")
                     if "Save" in b.cget("text")]
            self.assertEqual(len(saves), 1, "no single Save button found")
            btn = saves[0]

            # MEASURED, NOT GUESSED. The first version of this test
            # compared `btn.winfo_y() + btn.winfo_height()` against
            # `win.winfo_height()` and was BLIND: winfo_y() is relative
            # to the button's own frame, so it is always 0, and
            # winfo_height() on a window returns the height it was GIVEN,
            # never a clip. Verified by reverting the fix -- the test
            # passed. The two quantities that actually move are below.
            given = int(win.geometry().split("+")[0].split("x")[1])
            needs = win.winfo_reqheight()
            self.assertLessEqual(
                needs, given,
                "the form needs %dpx inside a %dpx window, so the bottom "
                "of the dialog is cut off" % (needs, given))

            # And this is what starvation actually looks like here. Tk did
            # not push the button off the edge -- it CRUSHED it. Measured
            # on the reverted code: 7 pixels tall. A 7px button is not a
            # button, and every assertion about its existence still
            # passed, which is FB-015's shape to the letter.
            self.assertGreaterEqual(
                btn.winfo_height(), 20,
                "the Save button is %dpx tall -- Tk starved it to a "
                "sliver instead of giving it a row. It exists, it is "
                "findable, and the owner cannot click it."
                % btn.winfo_height())
        finally:
            win.destroy()
            self.root.update()

    def test_the_editor_says_it_is_above_doctrine(self):
        win = self._open_editor()
        try:
            texts = " ".join(
                lbl.cget("text") for lbl in self._walk(win, "Label"))
            self.assertIn("5 active", texts,
                          "nothing on screen tells the owner he is holding "
                          "more leads than the 2-3 doctrine advises")
        finally:
            win.destroy()
            self.root.update()

    # ---------- D-07 / D-08 ----------

    def test_the_goals_page_still_builds(self):
        # The NameError catcher. D-08 added `_echo_planner_day`, which
        # calls `_resolve_planner_day` -- a closure defined FURTHER DOWN
        # the same function -- and it runs once during construction. If
        # that ordering is wrong this raises here, which is the whole
        # point of rendering rather than parsing.
        frame = tk.Frame(self.root)
        try:
            enter = self.app._build_goals_panel(frame)
            self.root.update()
            self.assertTrue(callable(enter),
                            "the goals panel did not return its enter hook")
            # `winfo_children()` returns a widget whether or not it was
            # ever packed, so the first version of this check was BLIND:
            # deleting the echo's pack() call left it passing. Verified by
            # doing exactly that. A widget that is not managed by a
            # geometry manager is not on screen, so ask the manager.
            echoes = [lbl for lbl in self._walk(frame, "Label")
                      if lbl.cget("text").startswith(("→", "⚠"))
                      and lbl.winfo_manager() == "pack"]
            self.assertTrue(
                echoes,
                "no resolved-day echo is PACKED on screen, so the owner "
                "still cannot tell which day the button will use until "
                "after it has used it")
        finally:
            frame.destroy()
            self.root.update()


class SaveNamesTheAreaTest(Batch3RenderTest):
    """D-07 / W-06 — the area must survive into the line he actually sees.

    THIS TEST WAS REPLACED on 2026-12-11 and the reason matters.

    The first version parsed the source for two `set_status` calls
    containing "goal #" and asserted an f-string part named the area.
    Codex's WO-009 audit defeated it by substituting a fixed wrong area:
    the gate stayed green, because a literal in the right position
    satisfied it. Worse, it asserted the string was BUILT and never
    asserted what remained VISIBLE -- and on a new goal the carry block
    then overwrote the whole sentence, so D-07's area was correct for
    about one instant and the missing-target-date warning vanished with
    it.

    So this version saves a real goal through the real button and reads
    the status bar afterwards. The owner's experience, not the author's
    intention.
    """

    def _fill_and_save(self, frame, with_target_date):
        boxes = self._walk(frame, "Text")
        boxes[0].delete("1.0", tk.END)
        boxes[0].insert("1.0", "W06 area survival probe")
        if with_target_date:
            # The target-date entry is the one the app leaves blank; the
            # calendar box is prefilled with today (:27975). Pick the
            # blank one so this does not depend on field order.
            blanks = [e for e in self._walk(frame, "Entry")
                      if not e.get().strip()]
            self.assertTrue(blanks, "no blank entry to use as the target")
            blanks[0].insert(0, date.today().strftime("%Y-%m-%d"))
        self.root.update()
        saves = [b for b in self._walk(frame, "Button")
                 if "Save" in b.cget("text")]
        self.assertEqual(len(saves), 1, "expected one Save button")
        saves[0].invoke()
        self.root.update()
        return self.app.status_var.get()

    def test_the_final_visible_status_names_the_area(self):
        frame = tk.Frame(self.root)
        try:
            self.app._build_goals_panel(frame)
            self.root.update()
            said = self._fill_and_save(frame, with_target_date=True)
            # NOT a regex for "something after 'in'". That was the first
            # attempt and it was BLIND: substituting an EMPTY area makes
            # the line read "goal #1 in : title", and the colon satisfies
            # \S. Verified by inserting Codex's own fault -- the gate
            # passed. Compare against the REAL area instead, the one the
            # app itself is holding.
            expected = self.app._WHEEL_AREAS[0][1]
            self.assertIn(
                expected, said,
                "the FINAL status the owner sees does not name the life "
                "area %r. A rebuilt Financial worksheet was once stored "
                "as 'mental' and nothing on screen said so. It said: %r"
                % (expected, said))
            self.assertNotIn(
                "None", said,
                "the status contains the word None: %r" % said)
        finally:
            frame.destroy()
            self.root.update()

    def test_the_missing_date_warning_survives_the_carry(self):
        frame = tk.Frame(self.root)
        try:
            self.app._build_goals_panel(frame)
            self.root.update()
            said = self._fill_and_save(frame, with_target_date=False)
            self.assertIn(
                "NO TARGET DATE", said,
                "a goal saved with no target date cannot be tracked as "
                "on-track or overdue, and the warning that says so is "
                "GONE from the line he sees -- the carry overwrote it. "
                "It said: %r" % said)
            self.assertIn(
                self.app._WHEEL_AREAS[0][1], said,
                "the area is missing from the same line: %r" % said)
        finally:
            frame.destroy()
            self.root.update()


if __name__ == "__main__":
    unittest.main()
