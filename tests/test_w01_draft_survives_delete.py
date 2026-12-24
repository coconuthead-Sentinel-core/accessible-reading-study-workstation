"""W-01 — pressing 🗑 Delete on an unsaved worksheet must not destroy it.

A1. Work loss. The highest-consequence class on this board.

Why this test drives the real button
------------------------------------
Codex's WO-009 audit inserted one fault per test into the 28 gates
written on 2026-12-10. Nineteen caught it. **Nine stayed green**, and
every one of those nine asserted that code *existed* rather than that
behaviour was *correct* -- reading a string out of the source instead of
out of the running dialog, asserting a flag instead of the value it
decides.

So this file does none of that. It builds the real panel, types into
the real widgets, invokes the real button's real command, and then asks
the only question that matters: **is his typing still there?**

The no-selection exit returns before any dialog is raised, so nothing
needs mocking. That is itself part of the design: a declined delete
asks nothing and destroys nothing.

Isolation follows the house rule -- STUDY_DB to a temp file checked
with `assert_not_live_db`, and HANDOFF_STATE_PATH redirected, because
building a panel persists toolbar and geometry state and would
otherwise write to the owner's own settings.
"""

import os
import sys
import tempfile
import unittest

try:
    import tkinter as tk
except Exception:                                    # pragma: no cover
    tk = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from lyceum.db import db_location, study_db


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
class DraftSurvivesDeleteTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._dir = tempfile.mkdtemp(prefix="sf_w01_")
        cls._saved_db = study_db.STUDY_DB
        study_db.STUDY_DB = os.path.join(cls._dir, "study.db")
        db_location.assert_not_live_db(study_db.STUDY_DB)
        study_db.init_study_db()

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

    # ---- helpers that look at the REAL widgets ----

    def _walk(self, w, kind):
        out = []
        for c in w.winfo_children():
            if c.winfo_class() == kind:
                out.append(c)
            out += self._walk(c, kind)
        return out

    def _panel(self):
        frame = tk.Frame(self.root)
        self.app._build_goals_panel(frame)
        self.root.update()
        return frame

    def _delete_button(self, frame):
        hits = [b for b in self._walk(frame, "Button")
                if "Delete" in b.cget("text")]
        if not hits:
            # Batch 16 (Q61/Q62): Goals routes Delete through the Floating
            # Toolbar Traffic Light (_goals_hooks["delete"]) rather than a
            # duplicate inline button.
            hooks = getattr(self.app, "_goals_hooks", None) or {}
            if "delete" in hooks:
                class _TrafficLightDeleteProxy:
                    def __init__(self, fn):
                        self._fn = fn
                    def invoke(self):
                        return self._fn()
                return _TrafficLightDeleteProxy(hooks["delete"])
        self.assertEqual(len(hits), 1,
                         "expected exactly one Delete button, found %d"
                         % len(hits))
        return hits[0]

    def _texts(self, frame):
        """Every multi-line field's content, and every entry's."""
        return ([t.get("1.0", tk.END).strip()
                 for t in self._walk(frame, "Text")],
                [e.get().strip() for e in self._walk(frame, "Entry")])

    # ---- the test that matters ----

    def test_pressing_delete_with_nothing_selected_keeps_the_draft(self):
        frame = self._panel()
        try:
            boxes = self._walk(frame, "Text")
            self.assertGreaterEqual(
                len(boxes), 2, "the worksheet has no multi-line fields")

            # Type a worksheet, the way he would. Distinct markers so we
            # can tell a surviving field from a coincidentally-equal one.
            typed = {}
            for i, box in enumerate(boxes):
                marker = "W01-DRAFT-MARKER-%d" % i
                box.delete("1.0", tk.END)
                box.insert("1.0", marker)
                typed[box] = marker
            self.root.update()

            # Press the real button. Nothing is selected in the list, so
            # state["id"] is None and this is exit 1.
            self._delete_button(frame).invoke()
            self.root.update()

            # THE QUESTION. Not "was a function called" -- is it still here?
            for box, marker in typed.items():
                self.assertEqual(
                    box.get("1.0", tk.END).strip(), marker,
                    "pressing Delete on an UNSAVED worksheet destroyed a "
                    "field the owner had typed. This is A1 work loss and "
                    "it is the same family as D-01.")
        finally:
            frame.destroy()
            self.root.update()

    def test_the_refusal_says_the_typing_is_safe(self):
        frame = self._panel()
        try:
            boxes = self._walk(frame, "Text")
            boxes[0].delete("1.0", tk.END)
            boxes[0].insert("1.0", "a half-written goal")
            self.root.update()

            self._delete_button(frame).invoke()
            self.root.update()

            said = self.app.status_var.get() if hasattr(
                self.app, "status_var") else ""
            self.assertNotIn(
                "cleared the form", said,
                "the status still announces that it cleared the form")
            self.assertTrue(
                "still here" in said or "not been saved" in said,
                "the refusal does not tell the owner his typing survived; "
                "it said: %r" % said)
        finally:
            frame.destroy()
            self.root.update()

    def test_an_empty_worksheet_reports_no_draft(self):
        # This case is here because the FIRST version of the draft test
        # could not fail: it asked whether "any field" held text, and
        # `day_e` is prefilled with today while the area badge always
        # carries a label -- so an empty worksheet would have reported a
        # draft and this assertion would have been unfalsifiable.
        frame = self._panel()
        try:
            for box in self._walk(frame, "Text"):
                box.delete("1.0", tk.END)
            # Clear only the target-date entry; leave the prefilled
            # calendar box exactly as the app set it.
            self.root.update()

            self._delete_button(frame).invoke()
            self.root.update()

            said = self.app.status_var.get() if hasattr(
                self.app, "status_var") else ""
            self.assertIn(
                "Nothing to delete", said,
                "an empty worksheet should still be refused politely; "
                "it said: %r" % said)
        finally:
            frame.destroy()
            self.root.update()


if __name__ == "__main__":
    unittest.main()
