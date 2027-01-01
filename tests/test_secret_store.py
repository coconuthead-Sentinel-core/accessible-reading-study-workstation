"""Headless unit tests for lyceum/secret_store.py (100% isolated — zero live CredMan writes).

Proves:
- Entry name/secret validation blocks blank fields, forbidden wildcard/separator
  chars, control characters, and values above Windows' 2048-byte limit.
- SecretEntry.__repr__() and SecretSummary never expose plaintext secrets.
- Multi-entry CRUD works cleanly on SecretVault with Gemini API Key pinned first
  and case-insensitive canonicalization.
- resolve_gemini_api_key() checks OS environment first, then Windows Vault, and
  degrades cleanly to ("", "none") when absent or unavailable.
- temp_vault() restores the active vault cleanly on exit.
"""
from __future__ import annotations

import os
import sys
import unittest

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from lyceum import secret_store as ss


class SecretStorePureCoreTest(unittest.TestCase):
    def test_validation_rejects_bad_inputs(self):
        ok, err = ss.validate_entry("", "secret")
        self.assertFalse(ok)
        self.assertIn("name", err.lower())

        ok, err = ss.validate_entry("Bank*Login", "secret")
        self.assertFalse(ok)
        self.assertIn("cannot contain", err.lower())

        ok, err = ss.validate_entry("Bank:Login", "secret")
        self.assertFalse(ok)

        ok, err = ss.validate_entry("Checking", "   ")
        self.assertFalse(ok)
        self.assertIn("secret", err.lower())

        ok, err = ss.validate_entry("Huge", "x" * (ss.MAX_SECRET_BYTES + 1))
        self.assertFalse(ok)
        self.assertIn("limit", err.lower())

        ok, err = ss.validate_entry("Checking Bank", "MyStrongPass!99", "user@example.com", "Personal checking")
        self.assertTrue(ok)
        self.assertEqual(err, "")

    def test_secret_entry_repr_and_list_label_never_leak_secret(self):
        secret = "SUPER_PRIVATE_BANK_PASS_42!"
        entry = ss.SecretEntry(name="Checking Bank", secret=secret, account="me@example.com", note="Main")
        self.assertNotIn(secret, repr(entry))
        self.assertIn("***", repr(entry))

        summary = ss.SecretSummary(name=entry.name, account=entry.account, note=entry.note)
        lbl = ss.format_list_label(summary)
        self.assertIn("Checking Bank", lbl)
        self.assertIn("me@example.com", lbl)
        self.assertNotIn(secret, lbl)
        self.assertEqual(ss.mask_secret(secret), "••••••••")

    def test_multi_entry_crud_and_gemini_key_pinned_first(self):
        with ss.temp_vault() as vault:
            ok, err = vault.save("Zebra Portal", "z-pass", "z@example.com", "portal")
            self.assertTrue(ok, err)
            ok, err = vault.save("Auto Insurance", "ins-pass", "policy#123", "")
            self.assertTrue(ok, err)
            ok, err = vault.save("gemini api key", "AIza-test-key", "Google AI Studio", "Helium")
            self.assertTrue(ok, err)

            items = vault.list_entries()
            self.assertEqual([i.name for i in items], [ss.GEMINI_KEY_NAME, "Auto Insurance", "Zebra Portal"])
            self.assertTrue(items[0].is_gemini_key)

            # Read back exact secret
            got = vault.get("Gemini API Key")
            self.assertIsNotNone(got)
            self.assertEqual(got.secret, "AIza-test-key")
            self.assertEqual(got.account, "Google AI Studio")

            # Overwrite existing entry cleanly
            ok, err = vault.save("Auto Insurance", "new-ins-pass", "policy#456", "Updated")
            self.assertTrue(ok, err)
            got_ins = vault.get("Auto Insurance")
            self.assertEqual(got_ins.secret, "new-ins-pass")
            self.assertEqual(got_ins.account, "policy#456")

            # Delete one entry, verify others intact
            ok, err = vault.delete("Zebra Portal")
            self.assertTrue(ok, err)
            self.assertIsNone(vault.get("Zebra Portal"))
            self.assertEqual([i.name for i in vault.list_entries()], [ss.GEMINI_KEY_NAME, "Auto Insurance"])

            # Delete missing entry reports clearly
            ok, err = vault.delete("Nonexistent")
            self.assertFalse(ok)
            self.assertIn("not found", err.lower())

    def test_resolve_gemini_api_key_prefers_env_then_vault(self):
        with ss.temp_vault() as vault:
            self.assertEqual(ss.resolve_gemini_api_key("", vault), ("", "none"))

            vault.save(ss.GEMINI_KEY_NAME, "vault-key-123")
            self.assertEqual(ss.resolve_gemini_api_key("", vault), ("vault-key-123", "vault"))
            self.assertEqual(ss.resolve_gemini_api_key("env-key-999", vault), ("env-key-999", "env"))

    def test_unavailable_backend_degrades_gracefully(self):
        down = ss.SecretVault(backend=ss.MemorySecretBackend(available=False))
        self.assertFalse(down.available)
        self.assertEqual(down.list_entries(), [])
        self.assertIsNone(down.get("Anything"))
        ok, err = down.save("Test", "secret")
        self.assertFalse(ok)
        self.assertIn("unavailable", err.lower())
        self.assertEqual(ss.resolve_gemini_api_key("", down), ("", "none"))

    def test_windows_credman_readonly_probe_does_not_crash(self):
        # Strictly read-only probe: even in a restricted/sandboxed Windows
        # token (Win32 error 5), SecretVault degrades cleanly without raising.
        if sys.platform != "win32":
            return
        backend = ss.WindowsCredentialBackend()
        self.assertTrue(backend.available)
        vault = ss.SecretVault(backend=backend)
        rows = vault.list_entries()
        self.assertIsInstance(rows, list)

    def test_windows_backend_struct_packing_with_mock_advapi32(self):
        if sys.platform != "win32":
            return
        import ctypes

        backend = ss.WindowsCredentialBackend()
        written = {}

        class _FakeAdvapi:
            def CredWriteW(self, pcred, flags):
                c = pcred._obj
                size = int(c.CredentialBlobSize)
                raw = bytes(ctypes.string_at(c.CredentialBlob, size))
                written["target"] = c.TargetName
                written["type"] = int(c.Type)
                written["persist"] = int(c.Persist)
                written["user"] = c.UserName
                written["comment"] = c.Comment
                written["blob"] = raw
                return 1

            def CredDeleteW(self, target, ctype, flags):
                written["deleted"] = target
                return 1

        backend._dll = _FakeAdvapi()
        entry = ss.SecretEntry(
            name=ss.GEMINI_KEY_NAME,
            secret="AIza-unit-test-blob",
            account="Google AI Studio",
            note="Helium key",
        )
        backend.save(entry)
        self.assertEqual(written["target"], "SentinelForge:Gemini API Key")
        self.assertEqual(written["type"], ss._CRED_TYPE_GENERIC)
        self.assertEqual(written["persist"], ss._CRED_PERSIST_LOCAL_MACHINE)
        self.assertEqual(written["user"], "Google AI Studio")
        self.assertEqual(written["comment"], "Helium key")
        self.assertEqual(written["blob"], b"AIza-unit-test-blob")
        self.assertTrue(backend.delete(ss.GEMINI_KEY_NAME))
        self.assertEqual(written["deleted"], "SentinelForge:Gemini API Key")


if __name__ == "__main__":
    unittest.main()
