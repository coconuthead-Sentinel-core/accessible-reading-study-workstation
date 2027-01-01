# Work Order — Option A: Multi-Entry `🔑 Keys & Vault` in Track (Windows Credential Manager) + Auto Gemini API Key Lookup

- **Date:** 2027-01-01
- **Branch:** `antigravity/gemini-api-client-2026-12-31` (continuing Stage 1 API delivery)
- **Authorization:** Owner selected **Option A** (2027-01-01).

---

## Scope Statement (`scope-first`)

### Requirement (one sentence)
Provide a multi-entry **`🔑 Keys & Vault`** screen inside **📊 Track** backed strictly by Windows Credential Manager (never SQLite or OneDrive) so the owner can save their **`Gemini API Key`** once for automatic use by **`✦ Gemini Helium`** alongside any other local encrypted entries, with quick access to **🔒 Password Strength**.

### In Scope
1. **Pure stdlib + Windows CredMan module (`lyceum/secret_store.py`):** zero Tk, zero SQLite, zero third-party packages.
   - Uses Windows built-in `advapi32.dll` (`CredWriteW`, `CredReadW`, `CredEnumerateW`, `CredDeleteW`, `CredFree`) with `CRED_TYPE_GENERIC` + `CRED_PERSIST_LOCAL_MACHINE` under the `SentinelForge:` namespace.
   - Dependency-injected `MemorySecretBackend` + `temp_vault()` context manager so tests NEVER touch the user's live Windows Credential Manager.
   - Pure validators (`normalize_entry_name`, `validate_entry`, `mask_secret`, `is_gemini_key_entry`), secret-hiding `__repr__`, and `resolve_gemini_api_key()` (`GEMINI_API_KEY` env var → Windows Credential Manager `Gemini API Key` → none).
2. **Gemini Brain integration (`gemini_brain.py`, `lyceum/gemini_client.py`):**
   - `GeminiBrain` resolves its key live via `secret_store.resolve_gemini_api_key()`, so saving `Gemini API Key` in `🔑 Keys & Vault` unlocks `✦ Gemini Helium` immediately without PowerShell `setx` or app restart.
   - Setup instructions mention both `📊 Track → 🔑 Keys & Vault` and the `GEMINI_API_KEY` env var.
3. **Track Hub & `🔑 Keys & Vault` UI (`sentinel_personal_development.py`):**
   - Add `🔑 Keys & Vault` card to `open_track_hub()` (update `test_qa_batch16_campus_ux_2026_12_23.py` pillar list accordingly).
   - Dockable responsive `open_keys_vault()` window (`_register_dockable_room`, `_docked_room_geometry`), Master–Detail layout:
     - Left sidebar: 1-click `✦ Gemini API Key` slot, `+ New entry`, scrollable `Listbox(exportselection=False)` listing entry names + optional account hints only (never secrets).
     - Right editor: `Entry name`, `Account / Username (optional)`, masked `Secret / API Key` (`show="•"`) with `👁 Show / Hide`, `Note (optional)`, `💾 Save to Windows Vault`, `📋 Copy secret (30s clear)`, `🗑 Delete` (confirm dialog parented to `win`), and header shortcut to `🔒 Password Strength`.
     - Honest security banner explaining Windows Credential Manager stays local to this Windows login (never in `study.db` / OneDrive / Git) and recommending an audited password manager (e.g. Bitwarden) for primary banking.
     - Clears all input `StringVar`s on close; auto-clears copied secret from clipboard after 30 s only if unchanged.
4. **Tests:** Headless unit tests (`tests/test_secret_store.py`) + real-Tk UI tests (`tests/test_keys_vault_ui.py`) using `temp_vault()` and `gui_base._shared_root()`, plus full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skips).

### Out of Scope
- Writing any secret/password/API key to `study.db`, `HANDOFF_STATE.json`, OneDrive, or any log file.
- Custom roll-your-own encryption files or cloud password syncing.
- Browser autofill or mobile password sync.

---

## Pseudocode — NORMATIVE CONTRACT

```text
MODULE lyceum/secret_store.py (stdlib + ctypes advapi32 on win32):

  CONSTANTS:
    TARGET_PREFIX    = "SentinelForge:"
    GEMINI_KEY_NAME  = "Gemini API Key"
    MAX_NAME_LEN     = 80
    MAX_FIELD_LEN    = 256
    MAX_SECRET_BYTES = 2048   # safely under Windows 2560-byte CREDENTIALW blob limit
    CLIPBOARD_CLEAR_MS = 30_000

  DATACLASS SecretEntry(name, secret, account="", note=""):
    __repr__(): NEVER include self.secret (always "***")

  FUNCTION normalize_entry_name(raw):
    collapse whitespace, strip; forbid "*", ":", control chars

  FUNCTION validate_entry(name, secret, account="", note=""):
    check non-empty clean name (<= MAX_NAME_LEN), non-empty secret (UTF-8 <= MAX_SECRET_BYTES),
    account/note <= MAX_FIELD_LEN -> (ok, reason)

  CLASS WindowsCredentialBackend:
    target(name) -> TARGET_PREFIX + normalize_entry_name(name)
    save(entry): CredWriteW(CRED_TYPE_GENERIC, CRED_PERSIST_LOCAL_MACHINE, UTF-8 blob, UserName=account, Comment=note)
    get(name):   CredReadW -> decode UTF-8 blob -> SecretEntry; CredFree in finally
    list_names(): CredEnumerateW("SentinelForge:*") -> list of (name, account, note) WITHOUT secrets; CredFree in finally
    delete(name): CredDeleteW -> True/False (ERROR_NOT_FOUND -> False)

  CLASS SecretVault(backend):
    list_entries() -> Gemini API Key pinned first (if saved), then alphabetical
    get(name) -> SecretEntry | None
    save(name, secret, account="", note="") -> (True, "") | (False, error)
    delete(name) -> bool

  FUNCTION resolve_gemini_api_key(env_value, vault=default_vault):
    if strip(env_value): return (strip(env_value), "env")
    entry = vault.get(GEMINI_KEY_NAME)
    if entry and strip(entry.secret): return (strip(entry.secret), "vault")
    return ("", "none")

UI WIRING in sentinel_personal_development.py:

  open_track_hub():
    add ("🔑 Keys & Vault", self.open_keys_vault, ACCENT_AMBER, "Windows-encrypted API keys & saved passwords")

  open_keys_vault():
    register dockable room "keys_vault" with Traffic Light hooks (add, save, remove)
    header: title + [🔒 Password Strength] + [✕ Close]
    honest banner: Windows Credential Manager local encryption, never in study.db/OneDrive, use audited manager for banking
    left pane: [✦ Gemini API Key] quick slot + [+ New entry] + Listbox(exportselection=False) + Scrollbar + MouseWheel
    right pane: Name, Account, Secret (show="•") + [👁 Show/Hide], Note,
                [💾 Save to Windows Vault], [📋 Copy secret (30s clear)], [🗑 Delete], status line
    on save of Gemini API Key: refresh self._gemini_brain.recheck() + live AI Chat status label if open
    on copy: clipboard_clear/append + schedule win.after(30_000) conditional wipe if clipboard unchanged
    on close: wipe name/account/secret/note StringVars cleanly
```
