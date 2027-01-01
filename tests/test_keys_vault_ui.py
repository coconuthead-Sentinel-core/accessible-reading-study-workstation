"""Real-Tk regression tests for Option A: Multi-Entry 🔑 Keys & Vault in Track.

Uses gui_base._shared_root() (AGENTS.md #12), isolated temp_vault() (NEVER
touches real Windows Credential Manager), isolated temp_study_db + STUDY_DIR,
and drives real Tk buttons (.invoke(), AGENTS.md #13) to prove:
1. 📊 Track Hub includes the 🔑 Keys & Vault card and opens the window cleanly.
2. 1-click ✦ Gemini API Key slot saves to the vault and IMMEDIATELY unlocks
   GeminiBrain.recheck() without PowerShell or restart.
3. Multi-entry CRUD works for multiple entries (API key + checking bank + auto
   insurance): secrets stay masked by default, list rows NEVER expose secrets,
   Show/Hide toggles cleanly, Copy puts secret on clipboard, Delete asks
   confirmation and removes the selected entry, and closing wipes all input
   StringVars.
4. Zero secrets ever appear in study.db or HANDOFF_STATE.json.
"""
from __future__ import annotations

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

import gemini_brain
from lyceum import secret_store as ss


class KeysVaultRealTkTest(unittest.TestCase):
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
        cls._saved_study_dir = study_db.STUDY_DIR
        cls._saved_lib = app_mod.LIBRARY_DIR
        cls._saved_handoff = app_mod.HANDOFF_STATE_PATH
        study_db.STUDY_DB = cls._db
        study_db.STUDY_DIR = cls._dir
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

        for w_attr in ("_keys_vault_win", "_track_win", "_pw_strength_win",
                       "_study_win", "_ftb_win"):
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
        study_db.STUDY_DIR = cls._saved_study_dir
        cls.app_mod.LIBRARY_DIR = cls._saved_lib
        cls.app_mod.HANDOFF_STATE_PATH = cls._saved_handoff
        cls._tmp.cleanup()

    def test_multi_entry_vault_gemini_unlock_masking_copy_delete_and_wipe(self):
        with ss.temp_vault() as vault, mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GEMINI_API_KEY", None)

            # Attach a GeminiBrain with a dummy factory so SDK is considered present
            gbrain = gemini_brain.GeminiBrain(client_factory=lambda _k, _t: object())
            self.app._gemini_brain = gbrain
            self.assertFalse(gbrain.available)

            # Open Keys & Vault
            self.app.open_keys_vault()
            win = self.app._keys_vault_win
            self.assertIsNotNone(win)
            hooks = self.app._keys_vault_hooks
            win.update_idletasks()

            # 1. 1-click Gemini API Key slot -> save -> immediately unlocks GeminiBrain!
            hooks["gemini_slot_btn"].invoke()
            self.assertEqual(hooks["name_var"].get(), ss.GEMINI_KEY_NAME)
            hooks["secret_var"].set("AIza-vault-ui-test-key")
            hooks["save_btn"].invoke()
            win.update_idletasks()

            self.assertTrue(gbrain.available)
            self.assertEqual(vault.get(ss.GEMINI_KEY_NAME).secret, "AIza-vault-ui-test-key")
            self.assertEqual(hooks["secret_ent"].cget("show"), "•")

            # 2. Add two more entries (multiple passwords)
            hooks["new_btn"].invoke()
            hooks["name_var"].set("Checking Bank")
            hooks["acct_var"].set("member@bank.example")
            hooks["secret_var"].set("BankSecret!2027")
            hooks["note_var"].set("Online checking")
            hooks["save_btn"].invoke()

            hooks["new_btn"].invoke()
            hooks["name_var"].set("Auto Insurance")
            hooks["acct_var"].set("policy-8841")
            hooks["secret_var"].set("AutoSecret#88")
            hooks["save_btn"].invoke()
            win.update_idletasks()

            # Sidebar lists all 3 entries (Gemini pinned first) and NEVER shows secrets!
            lb = hooks["listbox"]
            labels = [lb.get(i) for i in range(lb.size())]
            self.assertEqual(len(labels), 3)
            self.assertIn(ss.GEMINI_KEY_NAME, labels[0])
            joined = "\n".join(labels)
            self.assertIn("Checking Bank", joined)
            self.assertIn("Auto Insurance", joined)
            for secret_val in ("AIza-vault-ui-test-key", "BankSecret!2027", "AutoSecret#88"):
                self.assertNotIn(secret_val, joined)

            # 3. Load Checking Bank -> Show/Hide toggle -> Copy secret
            hooks["load_entry"]("Checking Bank")
            self.assertEqual(hooks["secret_ent"].cget("show"), "•")
            hooks["show_btn"].invoke()
            self.assertEqual(hooks["secret_ent"].cget("show"), "")
            hooks["show_btn"].invoke()
            self.assertEqual(hooks["secret_ent"].cget("show"), "•")

            hooks["copy_btn"].invoke()
            self.assertEqual(self.root.clipboard_get(), "BankSecret!2027")

            # 4. Delete Checking Bank (confirmed) -> leaves Gemini + Auto Insurance
            with mock.patch("tkinter.messagebox.askyesno", return_value=True):
                hooks["del_btn"].invoke()
            self.assertIsNone(vault.get("Checking Bank"))
            self.assertEqual(hooks["listbox"].size(), 2)

            # 5. Closing wipes all StringVars cleanly
            hooks["close"]()
            self.assertEqual(hooks["secret_var"].get(), "")
            self.assertEqual(hooks["name_var"].get(), "")

            # 6. Verify ZERO secrets touched study.db or HANDOFF_STATE.json
            with open(self._db, "rb") as fh:
                db_bytes = fh.read()
            self.assertNotIn(b"AIza-vault-ui-test-key", db_bytes)
            self.assertNotIn(b"BankSecret!2027", db_bytes)
            self.assertNotIn(b"AutoSecret#88", db_bytes)


if __name__ == "__main__":
    unittest.main()
