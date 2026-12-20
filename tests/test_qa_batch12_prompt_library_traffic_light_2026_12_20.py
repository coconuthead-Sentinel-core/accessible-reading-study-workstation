"""Real-Tk regression tests for Batch 12 (2026-12-20, Q52 Option A).

Uses gui_base._shared_root() (AGENTS.md #12), temp_study_db + temp LIBRARY_DIR
isolation, and real Tk layout + click-path measurements (AGENTS.md #11 & #13)
to prove:
- Q52 Option A: Prompt Library removes all 3 legacy bottom buttons
  (➕ Add, + New, 📋 Paste → Response) so the docked Floating Toolbar Traffic
  Light (🟢 Add · 🟡 Save · 🔴 Delete) is the single go-to safe place.
- 🟡 Save records a brand-new complete prompt AND updates an existing prompt,
  and warns with the exact missing-fields checklist when incomplete.
- 🟢 Add matches Study Notes & Journal: auto-saves edits & opens a fresh blank
  prompt when viewing an existing entry, safely records a completed unsaved
  draft without wiping text, and preserves a partial draft with clear guidance.
- 🔴 Delete still routes cleanly to the safe archive workflow.
- Right-click clipboard menus (<Button-3>) stay wired on Title, Prompt, and
  Response, and the 50/50 gridded Prompt/Response boxes stay visible under
  large A+ scaling (28pt).
- Click #1 Traffic Light routing works both docked and undocked on open and
  re-lift.
"""
import os
import sys
import tempfile
import unittest
from unittest import mock

try:
    import tkinter as tk
except Exception:  # pragma: no cover
    tk = None

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
_TESTS = os.path.dirname(os.path.abspath(__file__))
if _TESTS not in sys.path:
    sys.path.insert(0, _TESTS)


def _walk_widgets(root):
    out = []
    stack = [root]
    while stack:
        w = stack.pop()
        out.append(w)
        try:
            stack.extend(w.winfo_children())
        except tk.TclError:
            pass
    return out


class Batch12PromptLibraryTrafficLightRealTkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if tk is None:
            raise unittest.SkipTest("Tkinter unavailable")
        import gui_base
        import sentinel_personal_development as app_mod
        from lyceum.db import db_location, study_db

        cls._tmp = tempfile.TemporaryDirectory()
        cls._dir = cls._tmp.name
        cls._db = os.path.join(cls._dir, "study.db")
        cls._lib_dir = os.path.join(cls._dir, "Library")
        os.makedirs(cls._lib_dir, exist_ok=True)
        cls._saved_db = study_db.STUDY_DB
        cls._saved_lib = app_mod.LIBRARY_DIR
        cls._saved_handoff = app_mod.HANDOFF_STATE_PATH
        study_db.STUDY_DB = cls._db
        db_location.assert_not_live_db(study_db.STUDY_DB)
        study_db.init_study_db()
        app_mod.LIBRARY_DIR = cls._lib_dir
        app_mod.HANDOFF_STATE_PATH = os.path.join(cls._dir, "HANDOFF_STATE.json")

        cls.app_mod = app_mod
        cls.root = gui_base._shared_root()
        cls.host = tk.Toplevel(cls.root)
        cls.host.withdraw()
        cls.app = app_mod.BookReader(cls.host)

    @classmethod
    def tearDownClass(cls):
        from lyceum.db import study_db

        for w_attr in ("_prompt_lib_win", "_library_win", "_study_win", "_ftb_win"):
            w = getattr(cls.app, w_attr, None)
            if w is not None:
                try:
                    w.destroy()
                except Exception:
                    pass
        try:
            cls.host.destroy()
        except Exception:
            pass
        study_db.STUDY_DB = cls._saved_db
        cls.app_mod.LIBRARY_DIR = cls._saved_lib
        cls.app_mod.HANDOFF_STATE_PATH = cls._saved_handoff
        cls._tmp.cleanup()

    def setUp(self):
        # Clean prompt_library rows before each test so assertions are exact.
        self.app._db_exec("DELETE FROM prompt_library")
        self.app._prompt_lib_current_id = None
        if self.app._prompt_lib_win is not None:
            try:
                self.app._prompt_lib_win.destroy()
            except Exception:
                pass
            self.app._prompt_lib_win = None

    def _fill_form(self, title: str, prompt: str, response: str):
        self.app._prompt_lib_title_var.set(title)
        self.app._prompt_lib_prompt_txt.delete("1.0", tk.END)
        self.app._prompt_lib_prompt_txt.insert("1.0", prompt)
        self.app._prompt_lib_response_txt.delete("1.0", tk.END)
        self.app._prompt_lib_response_txt.insert("1.0", response)

    def test_q52_zero_legacy_bottom_buttons_and_clean_editors(self):
        self.app.open_prompt_library()
        win = self.app._prompt_lib_win
        self.assertIsNotNone(win)
        win.geometry("960x620+20+20")
        win.update_idletasks()
        win.update()

        # Zero legacy bottom buttons anywhere inside Prompt Library.
        legacy_labels = {"➕ Add", "+ New", "📋 Paste → Response"}
        found_buttons = []
        for w in _walk_widgets(win):
            if isinstance(w, tk.Button):
                txt = str(w.cget("text") or "")
                if txt in legacy_labels:
                    found_buttons.append(txt)
        self.assertEqual(
            found_buttons,
            [],
            f"Legacy bottom buttons should be retired in Option A, found: {found_buttons}",
        )
        # Dead helper removed.
        self.assertFalse(hasattr(self.app, "_prompt_lib_paste_response"))

        # Right-click clipboard menus stay bound on Title, Prompt, and Response.
        for widget in (
            self.app._prompt_lib_title_entry,
            self.app._prompt_lib_prompt_txt,
            self.app._prompt_lib_response_txt,
        ):
            self.assertTrue(
                widget.bind("<Button-3>"),
                f"{widget} must keep right-click Paste menu binding",
            )

        # Prompt & Response stay comfortably visible even at large A+ font size.
        self.app._prompt_lib_prompt_txt.configure(font=("Segoe UI", 28))
        self.app._prompt_lib_response_txt.configure(font=("Segoe UI", 28))
        win.update_idletasks()
        win.update()
        self.assertGreaterEqual(self.app._prompt_lib_prompt_txt.winfo_height(), 40)
        self.assertGreaterEqual(self.app._prompt_lib_response_txt.winfo_height(), 40)

    def test_q52_yellow_save_records_new_updates_existing_and_guards_blanks(self):
        self.app.open_prompt_library()
        win = self.app._prompt_lib_win
        win.update_idletasks()

        # 1. Incomplete new draft -> yellow Save warns and inserts nothing.
        self._fill_form("Draft Title", "My question", "")
        with mock.patch.object(self.app_mod.messagebox, "showinfo") as info_mock:
            self.app._ftb_action_save()
            self.assertEqual(info_mock.call_count, 1)
            msg = info_mock.call_args[0][1]
            self.assertIn("Response", msg)
            self.assertNotIn("➕ Add", msg)
        rows = self.app._db_query("SELECT id, title, prompt, response FROM prompt_library")
        self.assertEqual(rows, [])

        # 2. Complete new draft -> yellow Save records it cleanly!
        self._fill_form("Morning Plan", "What are my top 3 priorities?", "Focus, rest, hydrate.")
        self.app._ftb_action_save()
        rows = self.app._db_query("SELECT id, title, prompt, response FROM prompt_library")
        self.assertEqual(len(rows), 1)
        rid, title, prompt, response = rows[0]
        self.assertEqual((title, prompt, response),
                         ("Morning Plan", "What are my top 3 priorities?", "Focus, rest, hydrate."))
        self.assertEqual(self.app._prompt_lib_current_id, rid)

        # 3. Edit existing entry -> yellow Save updates the same row (no duplicate).
        self._fill_form("Morning Plan v2", "Updated question", "Updated reply.")
        self.app._ftb_action_save()
        rows = self.app._db_query("SELECT id, title, prompt, response FROM prompt_library")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0], (rid, "Morning Plan v2", "Updated question", "Updated reply."))

    def test_q52_green_add_matches_study_notes_and_never_wipes_unsaved_draft(self):
        self.app.open_prompt_library()
        win = self.app._prompt_lib_win
        win.update_idletasks()

        # Seed one saved entry via yellow Save.
        self._fill_form("First Prompt", "Prompt 1", "Reply 1")
        self.app._ftb_action_save()
        first_id = self.app._prompt_lib_current_id
        self.assertIsNotNone(first_id)

        # 1. Edit existing entry without clicking Save, then press 🟢 Add:
        #    edits are auto-saved to First Prompt, and form clears for a brand-new prompt!
        self._fill_form("First Prompt Edited", "Prompt 1 edited", "Reply 1 edited")
        self.app._ftb_action_add()
        self.assertIsNone(self.app._prompt_lib_current_id)
        self.assertEqual(self.app._prompt_lib_read_fields(), ("", "", ""))
        saved_first = self.app._db_query(
            "SELECT title, prompt, response FROM prompt_library WHERE id=?",
            (first_id,),
        )[0]
        self.assertEqual(saved_first, ("First Prompt Edited", "Prompt 1 edited", "Reply 1 edited"))

        # 2. Type a partial new draft, press 🟢 Add by mistake -> draft is KEPT intact!
        self._fill_form("Second Prompt", "Still typing...", "")
        self.app._ftb_action_add()
        self.assertIsNone(self.app._prompt_lib_current_id)
        self.assertEqual(
            self.app._prompt_lib_read_fields(),
            ("Second Prompt", "Still typing...", ""),
        )
        self.assertIn("Response", self.app.status_var.get())

        # 3. Finish the 3rd box and press 🟢 Add -> records safely into DB!
        self._fill_form("Second Prompt", "Still typing...", "Finished reply!")
        self.app._ftb_action_add()
        self.assertIsNotNone(self.app._prompt_lib_current_id)
        self.assertNotEqual(self.app._prompt_lib_current_id, first_id)
        count = self.app._db_query("SELECT COUNT(*) FROM prompt_library")[0][0]
        self.assertEqual(count, 2)

    def test_q52_red_delete_and_undocked_first_click_routing(self):
        self.app.open_prompt_library()
        win = self.app._prompt_lib_win
        win.update_idletasks()

        # Save one entry, then verify 🔴 Delete routes cleanly to archive helper.
        self._fill_form("Archive Me", "P", "R")
        self.app._ftb_action_save()
        with mock.patch.object(self.app, "_prompt_lib_archive_current") as arch_mock:
            self.app._ftb_action_remove()
            self.assertEqual(arch_mock.call_count, 1)

        # Undock the toolbar, clear dock target, then re-lift Prompt Library:
        # Click #1 routing must still claim Prompt Library immediately!
        self.app._ftb_dock_target = None
        self.app._ftb_last_focus_target = None
        self.app.open_prompt_library()
        win.update_idletasks()
        self.assertTrue(
            self.app._prompt_lib_toolbar_should_act(),
            "Re-lifting Prompt Library must register focus target for Click #1 routing when undocked",
        )


if __name__ == "__main__":
    unittest.main()
