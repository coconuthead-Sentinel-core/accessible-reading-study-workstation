"""Real-Tk & headless regression tests for Batch 7 (2026-12-19, Q42–Q46).

Uses gui_base._shared_root() (AGENTS.md #12), temp_study_db isolation, and real
Tk pixel measurements (AGENTS.md #11) to prove:
- Q42: Commas between backtick code spans are preserved (never glued) and
  dimension crosses (`75×30`) read naturally as `by`.
- Q43: Green 🟢 Add in Study Notes auto-saves unsaved edits, opens a fresh
  date-stamped note, and no leftover grey `＋ New` button sits in Study Notes.
- Q44: Floating toolbar Format OptionMenu clears `OpenDyslexic` width cleanly.
- Q45: `❓ Tour` and `⇱ Undock` sit side-by-side in a matching rounded `Toolbar`
  card immediately behind `Actions` on Row 2 (zero right rail).
- Q46: Matching rounded `Focus` card sits immediately behind `Toolbar` on Row 2
  at a steady standard 10 pt bold font (unchanged by A−/A+), syncs live on
  sitting start/end, and replaces the separate Study banner strip.
"""
import os
import sys
import tempfile
import unittest
from datetime import date, datetime

try:
    import tkinter as tk
    import tkinter.font as tkfont
except Exception:  # pragma: no cover
    tk = None
    tkfont = None

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
_TESTS = os.path.dirname(os.path.abspath(__file__))
if _TESTS not in sys.path:
    sys.path.insert(0, _TESTS)

from lyceum.text_norm import normalize_for_speech
from lyceum.toolbar_layout import format_focus_banner


def _walk_widgets(root_w):
    out = []
    try:
        children = list(root_w.winfo_children())
    except Exception:
        return out
    for ch in children:
        out.append(ch)
        out.extend(_walk_widgets(ch))
    return out


class Batch7SpeechAndFocusKernelTest(unittest.TestCase):
    def test_q42_backtick_filename_list_and_cross_symbol(self):
        sample = (
            "Updated (`Sentinel-Fix-Log.md`, `FOREMAN_LOG_2026-12-19.md`, "
            "`Shop-Punch-List.md`) and matched `75×30 px` controls."
        )
        got = normalize_for_speech(sample)
        self.assertIn("Sentinel-Fix-Log.md, FOREMAN underscore LOG", got)
        self.assertNotIn(".mdFOREMAN", got)
        self.assertNotIn(".mdShop", got)
        self.assertIn("75 by 30 px", got)

    def test_q46_focus_banner_formats_active_and_idle(self):
        self.assertIn("No active sitting", format_focus_banner("Task", active=False))
        self.assertEqual(
            format_focus_banner("Walk Batch 7 fixes", active=True),
            "🎯 Walk Batch 7 fixes",
        )


class RealTkBatch7Test(unittest.TestCase):
    """Real-Tk proofs for Q43–Q46 using gui_base._shared_root() & temp DB."""

    @classmethod
    def setUpClass(cls):
        if tk is None:
            raise unittest.SkipTest("Tkinter unavailable")
        import gui_base
        from lyceum.db import db_location, study_db
        import sentinel_personal_development as app_mod

        cls._dir = tempfile.mkdtemp(prefix="qa_batch7_2026_12_19_")
        cls._db = os.path.join(cls._dir, "study.db")
        cls._saved_db = study_db.STUDY_DB
        study_db.STUDY_DB = cls._db
        db_location.assert_not_live_db(study_db.STUDY_DB)
        study_db.init_study_db()

        cls.app_mod = app_mod
        cls._saved_handoff = app_mod.HANDOFF_STATE_PATH
        cls._handoff = os.path.join(cls._dir, "HANDOFF_STATE.json")
        app_mod.HANDOFF_STATE_PATH = cls._handoff

        cls.root = gui_base._shared_root()
        cls.app = app_mod.BookReader(cls.root)
        cls.root.geometry("1097x680+20+20")
        cls.root.update()

    @classmethod
    def tearDownClass(cls):
        from lyceum.db import study_db
        for attr in ("_session_end_win", "_study_win"):
            w = getattr(cls.app, attr, None)
            if w is not None:
                try:
                    w.destroy()
                except Exception:
                    pass
        try:
            cls.app._stop_timer(announce=False)
        except Exception:
            pass
        for child in list(cls.root.winfo_children()):
            try:
                child.destroy()
            except Exception:
                pass
        study_db.STUDY_DB = cls._saved_db
        cls.app_mod.HANDOFF_STATE_PATH = cls._saved_handoff

    def test_q43_green_add_auto_saves_study_note_and_removes_leftover_new_button(self):
        self.app.open_study_workspace()
        self.app._show_study_tab("study_notes")
        self.app._study_win.deiconify()
        self.app._study_win.update()
        self.app._study_win.update_idletasks()

        # No leftover grey '＋ New' button inside Study Notes tab.
        notes_frame = self.app._study_tab_frames["study_notes"]
        btn_texts = [
            str(w.cget("text"))
            for w in _walk_widgets(notes_frame)
            if isinstance(w, tk.Button)
        ]
        self.assertNotIn("＋ New", btn_texts)
        self.assertNotIn("+ New", btn_texts)

        # Batch 17 (#3, owner decision 2026-12-29): Green Add opens a fresh
        # blank draft WITHOUT writing to SQLite; Yellow Save commits it.
        # Bumping Green Add while holding unsaved typed text protects the draft
        # instead of silently saving or wiping it.
        self.app._new_study_note()
        self.app._study_notes_title_var.set("Batch 7 Save-Explicit Check")
        self.app._study_notes_widget.insert("1.0", "Important note saved on Yellow Save.")
        self.app._study_notes_dirty = True

        # Green Add while dirty must NOT write to SQLite and must keep the draft.
        self.app._ftb_action_add()
        self.app._study_win.update_idletasks()
        pre_save_rows = self.app._db_query(
            "SELECT title, body FROM study_note_entries WHERE title = ?",
            ("Batch 7 Save-Explicit Check",),
        )
        self.assertEqual(len(pre_save_rows), 0)
        self.assertIn(
            "Important note saved on Yellow Save.",
            self.app._study_notes_widget.get("1.0", tk.END),
        )

        # Yellow Save commits to SQLite study_note_entries, then Green Add
        # opens a fresh blank date-stamped draft cleanly.
        self.app._ftb_action_save()
        self.app._study_win.update_idletasks()
        saved_rows = self.app._db_query(
            "SELECT title, body FROM study_note_entries WHERE title = ?",
            ("Batch 7 Save-Explicit Check",),
        )
        self.assertEqual(len(saved_rows), 1)
        self.assertIn("Important note saved on Yellow Save.", saved_rows[0][1])

        self.app._ftb_action_add()
        self.app._study_win.update_idletasks()
        self.assertEqual(self.app._study_notes_widget.get("1.0", tk.END).strip(), "")
        self.assertIn("—", self.app._study_notes_title_var.get())

    def test_q44_q45_q46_toolbar_row2_cards_format_width_and_steady_focus_font(self):
        self.root.deiconify()
        try:
            self.root.geometry("1097x680+20+20")
            self.root.update()
            self.app._ftb_body._reflow()
            self.root.update_idletasks()
            self.root.update()

            by_name = dict(self.app._ftb_groups)
            self.assertEqual(
                list(by_name.keys()),
                ["Dictate", "Read", "Voice", "Text", "Actions", "Toolbar", "Focus"],
            )

            # Q44: Format OptionMenu clears 'OpenDyslexic' with breathing room.
            text_box = by_name["Text"]
            fmt_menus = [w for w in _walk_widgets(text_box) if isinstance(w, tk.OptionMenu)]
            self.assertEqual(len(fmt_menus), 1)
            fmt_menu = fmt_menus[0]
            self.app.study_preset_var.set("OpenDyslexic")
            self.root.update_idletasks()
            f9 = tkfont.Font(root=self.root, family="Segoe UI", size=9)
            fmt_w = max(fmt_menu.winfo_width(), fmt_menu.winfo_reqwidth())
            self.assertGreaterEqual(
                fmt_w, f9.measure("OpenDyslexic") + 8,
                f"Format pill too tight for OpenDyslexic ({fmt_w}px)",
            )

            # Q45 + Q46: Text, Actions, Toolbar, Focus all sit on Row 2 left-to-right
            # with identical equalized height!
            for pair in (("Text", "Actions"), ("Actions", "Toolbar"), ("Toolbar", "Focus")):
                a, b = by_name[pair[0]], by_name[pair[1]]
                self.assertEqual(a.winfo_y(), b.winfo_y(), f"{pair} not on same Row 2")
                self.assertLess(a.winfo_x(), b.winfo_x(), f"{pair} wrong horizontal order")
                self.assertEqual(a.winfo_height(), b.winfo_height(), f"{pair} height mismatch")

            # Tour sits left of Undock on same y inside Toolbar card.
            self.assertEqual(self.app._ftb_tour_btn.winfo_rooty(),
                             self.app._ftb_dock_btn.winfo_rooty())
            self.assertLess(self.app._ftb_tour_btn.winfo_rootx(),
                            self.app._ftb_dock_btn.winfo_rootx())

            # Focus card updates live on sitting start/end and NEVER scales with A+/A-.
            state = {
                "session_start_iso": datetime.now().isoformat(timespec="microseconds"),
                "session_start_date": date.today().isoformat(),
                "session_primary_task": "Verify Batch 7 Focus card everywhere",
            }
            self.app._save_handoff_state(state)
            self.app._refresh_session_end_button(state)
            self.root.update_idletasks()
            self.assertEqual(
                self.app._ftb_focus_var.get(),
                "🎯 Verify Batch 7 Focus card everywhere",
            )
            font_before = str(self.app._ftb_focus_lbl.cget("font"))
            self.app._study_font_step(+1)
            self.app._study_font_step(+1)
            self.root.update_idletasks()
            self.assertEqual(str(self.app._ftb_focus_lbl.cget("font")), font_before)

            # Ending sitting returns Focus card to idle prompt cleanly.
            self.app._refresh_session_end_button({})
            self.root.update_idletasks()
            self.assertIn("No active sitting", self.app._ftb_focus_var.get())
        finally:
            self.root.withdraw()


if __name__ == "__main__":
    unittest.main()
