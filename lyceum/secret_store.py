"""lyceum/secret_store.py — OS-encrypted local vault via Windows Credential Manager.

Zero Tkinter, zero SQLite, zero third-party dependencies (``docs/SCOPE.md`` §2).
Secrets live strictly in Windows Credential Manager (``advapi32.dll``
``CRED_TYPE_GENERIC`` + ``CRED_PERSIST_LOCAL_MACHINE``) under the
``SentinelForge:`` prefix — encrypted by Windows for the active user login and
NEVER written to ``study.db``, ``HANDOFF_STATE.json``, OneDrive, or Git.

Tests MUST isolate the vault via ``temp_vault()`` (mirroring ``temp_study_db()``)
so automated runs never touch the user's real Windows Credential Manager.
"""
from __future__ import annotations

import contextlib
import ctypes
import re
import sys
from dataclasses import dataclass
from typing import Iterator, Protocol

#: Namespace prefix isolating Sentinel credentials in Windows Credential Manager.
TARGET_PREFIX: str = "SentinelForge:"

#: Reserved entry label automatically read by optional ✦ Gemini Helium AI Chat.
GEMINI_KEY_NAME: str = "Gemini API Key"

#: Field size ceilings (Windows CREDENTIALW CredentialBlob max is 2,560 bytes).
MAX_NAME_LEN: int = 80
MAX_FIELD_LEN: int = 256
MAX_SECRET_BYTES: int = 2048

#: Clipboard auto-clear timeout (milliseconds) after copying a secret.
CLIPBOARD_CLEAR_MS: int = 30_000

_FORBIDDEN_NAME_CHARS = re.compile(r"[\x00-\x1f\x7f*:\\/?<>|\"']")
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")

# Win32 Credential Manager constants
_CRED_TYPE_GENERIC = 1
_CRED_PERSIST_LOCAL_MACHINE = 2
_ERROR_NOT_FOUND = 1168


@dataclass(frozen=True)
class SecretSummary:
    """Safe metadata row for list views — never holds the secret value."""

    name: str
    account: str = ""
    note: str = ""

    @property
    def is_gemini_key(self) -> bool:
        return is_gemini_key_entry(self.name)


@dataclass(frozen=True)
class SecretEntry:
    """One stored secret entry; ``repr()`` always masks ``secret``."""

    name: str
    secret: str
    account: str = ""
    note: str = ""

    @property
    def is_gemini_key(self) -> bool:
        return is_gemini_key_entry(self.name)

    def __repr__(self) -> str:
        return (
            f"SecretEntry(name={self.name!r}, secret='***', "
            f"account={self.account!r}, note={self.note!r})"
        )


def normalize_entry_name(raw: str | None) -> str:
    """Trim and collapse whitespace on an entry name."""
    return " ".join(str(raw or "").strip().split())


def is_gemini_key_entry(name: str | None) -> bool:
    """True when ``name`` refers to the reserved Gemini API Key slot."""
    return normalize_entry_name(name).lower() == GEMINI_KEY_NAME.lower()


def mask_secret(_secret: str | None = None) -> str:
    """Fixed-length mask so list displays never reveal secret length."""
    return "••••••••"


def format_list_label(summary: SecretSummary) -> str:
    """Human-friendly sidebar row label (never contains any secret)."""
    prefix = "✦ " if summary.is_gemini_key else "🔑 "
    if summary.account:
        return f"{prefix}{summary.name}  ·  {summary.account}"
    return f"{prefix}{summary.name}"


def validate_entry(
    name: str | None,
    secret: str | None,
    account: str | None = "",
    note: str | None = "",
) -> tuple[bool, str]:
    """Validate an entry before storing in Windows Credential Manager."""
    clean_name = normalize_entry_name(name)
    if not clean_name:
        return False, "Enter a name for this entry (for example: Gemini API Key)."
    if len(clean_name) > MAX_NAME_LEN:
        return False, f"Entry name must be {MAX_NAME_LEN} characters or fewer."
    if _FORBIDDEN_NAME_CHARS.search(clean_name):
        return (
            False,
            "Entry name cannot contain * : \\ / ? < > | \" ' or control characters.",
        )

    raw_secret = str(secret or "").strip()
    if not raw_secret:
        return False, "Enter the secret, password, or API key to save."
    if _CONTROL_CHARS.search(raw_secret):
        return False, "Secret contains unsupported control characters."
    secret_bytes = len(raw_secret.encode("utf-8"))
    if secret_bytes > MAX_SECRET_BYTES:
        return (
            False,
            f"Secret is {secret_bytes} bytes — Windows Vault limit is {MAX_SECRET_BYTES} bytes.",
        )

    clean_acct = str(account or "").strip()
    if len(clean_acct) > MAX_FIELD_LEN:
        return False, f"Account / username must be {MAX_FIELD_LEN} characters or fewer."

    clean_note = str(note or "").strip()
    if len(clean_note) > MAX_FIELD_LEN:
        return False, f"Note must be {MAX_FIELD_LEN} characters or fewer."

    return True, ""


class SecretBackend(Protocol):
    """Minimal storage backend contract (Windows CredMan or in-memory test double)."""

    @property
    def available(self) -> bool: ...

    @property
    def backend_name(self) -> str: ...

    def list_summaries(self) -> list[SecretSummary]: ...

    def get(self, name: str) -> SecretEntry | None: ...

    def save(self, entry: SecretEntry) -> None: ...

    def delete(self, name: str) -> bool: ...


class MemorySecretBackend:
    """In-memory vault backend for headless and real-Tk automated tests."""

    def __init__(self, *, available: bool = True):
        self._available = bool(available)
        self._store: dict[str, SecretEntry] = {}

    @property
    def available(self) -> bool:
        return self._available

    @property
    def backend_name(self) -> str:
        return "Isolated Test Vault (in-memory)"

    def _key(self, name: str) -> str:
        return normalize_entry_name(name).lower()

    def list_summaries(self) -> list[SecretSummary]:
        if not self._available:
            raise OSError("Vault backend unavailable")
        return [
            SecretSummary(name=e.name, account=e.account, note=e.note)
            for e in self._store.values()
        ]

    def get(self, name: str) -> SecretEntry | None:
        if not self._available:
            raise OSError("Vault backend unavailable")
        return self._store.get(self._key(name))

    def save(self, entry: SecretEntry) -> None:
        if not self._available:
            raise OSError("Vault backend unavailable")
        self._store[self._key(entry.name)] = entry

    def delete(self, name: str) -> bool:
        if not self._available:
            raise OSError("Vault backend unavailable")
        return self._store.pop(self._key(name), None) is not None


class WindowsCredentialBackend:
    """Native Windows Credential Manager backend via ``advapi32.dll``."""

    def __init__(self, prefix: str = TARGET_PREFIX):
        self._prefix = prefix
        self._dll = None
        self._struct_type = None
        if sys.platform == "win32":
            self._init_win32()

    def _init_win32(self) -> None:
        from ctypes import wintypes

        class _CREDENTIALW(ctypes.Structure):
            _fields_ = [
                ("Flags", wintypes.DWORD),
                ("Type", wintypes.DWORD),
                ("TargetName", wintypes.LPWSTR),
                ("Comment", wintypes.LPWSTR),
                ("LastWritten", wintypes.FILETIME),
                ("CredentialBlobSize", wintypes.DWORD),
                ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
                ("Persist", wintypes.DWORD),
                ("AttributeCount", wintypes.DWORD),
                ("Attributes", ctypes.c_void_p),
                ("TargetAlias", wintypes.LPWSTR),
                ("UserName", wintypes.LPWSTR),
            ]

        pcred = ctypes.POINTER(_CREDENTIALW)
        ppcred = ctypes.POINTER(pcred)
        pppcred = ctypes.POINTER(ppcred)

        dll = ctypes.WinDLL("advapi32", use_last_error=True)

        dll.CredWriteW.argtypes = [pcred, wintypes.DWORD]
        dll.CredWriteW.restype = wintypes.BOOL

        dll.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ppcred]
        dll.CredReadW.restype = wintypes.BOOL

        dll.CredEnumerateW.argtypes = [
            wintypes.LPCWSTR,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD),
            pppcred,
        ]
        dll.CredEnumerateW.restype = wintypes.BOOL

        dll.CredDeleteW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD]
        dll.CredDeleteW.restype = wintypes.BOOL

        dll.CredFree.argtypes = [ctypes.c_void_p]
        dll.CredFree.restype = None

        self._dll = dll
        self._struct_type = _CREDENTIALW

    @property
    def available(self) -> bool:
        return self._dll is not None and self._struct_type is not None

    @property
    def backend_name(self) -> str:
        return "Windows Credential Manager"

    def _target(self, name: str) -> str:
        return f"{self._prefix}{normalize_entry_name(name)}"

    def list_summaries(self) -> list[SecretSummary]:
        if not self.available:
            raise OSError("Windows Credential Manager is only available on Windows.")
        from ctypes import wintypes

        count = wintypes.DWORD(0)
        pcred_ptr = ctypes.POINTER(self._struct_type)
        arr_ptr = ctypes.POINTER(pcred_ptr)()
        ok = self._dll.CredEnumerateW(
            f"{self._prefix}*", 0, ctypes.byref(count), ctypes.byref(arr_ptr)
        )
        if not ok:
            err = ctypes.get_last_error()
            if err == _ERROR_NOT_FOUND:
                return []
            raise OSError(f"Windows Credential Manager list failed (Win32 error {err}).")
        out: list[SecretSummary] = []
        try:
            for idx in range(int(count.value)):
                cred = arr_ptr[idx].contents
                target = str(cred.TargetName or "")
                if not target.startswith(self._prefix):
                    continue
                entry_name = target[len(self._prefix):]
                if not entry_name:
                    continue
                out.append(
                    SecretSummary(
                        name=entry_name,
                        account=str(cred.UserName or ""),
                        note=str(cred.Comment or ""),
                    )
                )
        finally:
            if arr_ptr:
                self._dll.CredFree(arr_ptr)
        return out

    def get(self, name: str) -> SecretEntry | None:
        if not self.available:
            raise OSError("Windows Credential Manager is only available on Windows.")
        clean = normalize_entry_name(name)
        if not clean:
            return None
        pcred = ctypes.POINTER(self._struct_type)()
        ok = self._dll.CredReadW(
            self._target(clean), _CRED_TYPE_GENERIC, 0, ctypes.byref(pcred)
        )
        if not ok:
            err = ctypes.get_last_error()
            if err == _ERROR_NOT_FOUND:
                return None
            raise OSError(f"Windows Credential Manager read failed (Win32 error {err}).")
        try:
            cred = pcred.contents
            size = int(cred.CredentialBlobSize or 0)
            raw = (
                bytes(ctypes.string_at(cred.CredentialBlob, size))
                if (size > 0 and cred.CredentialBlob)
                else b""
            )
            secret = raw.decode("utf-8", errors="replace")
            target = str(cred.TargetName or "")
            entry_name = (
                target[len(self._prefix):]
                if target.startswith(self._prefix)
                else clean
            )
            return SecretEntry(
                name=entry_name,
                secret=secret,
                account=str(cred.UserName or ""),
                note=str(cred.Comment or ""),
            )
        finally:
            if pcred:
                self._dll.CredFree(pcred)

    def save(self, entry: SecretEntry) -> None:
        if not self.available:
            raise OSError("Windows Credential Manager is only available on Windows.")
        blob = entry.secret.encode("utf-8")
        blob_buf = (ctypes.c_ubyte * len(blob))(*blob)
        cred = self._struct_type()
        cred.Flags = 0
        cred.Type = _CRED_TYPE_GENERIC
        cred.TargetName = self._target(entry.name)
        cred.Comment = entry.note or None
        cred.CredentialBlobSize = len(blob)
        cred.CredentialBlob = ctypes.cast(blob_buf, ctypes.POINTER(ctypes.c_ubyte))
        cred.Persist = _CRED_PERSIST_LOCAL_MACHINE
        cred.AttributeCount = 0
        cred.Attributes = None
        cred.TargetAlias = None
        cred.UserName = entry.account or None
        ok = self._dll.CredWriteW(ctypes.byref(cred), 0)
        if not ok:
            err = ctypes.get_last_error()
            raise OSError(f"Windows Credential Manager save failed (Win32 error {err}).")

    def delete(self, name: str) -> bool:
        if not self.available:
            raise OSError("Windows Credential Manager is only available on Windows.")
        clean = normalize_entry_name(name)
        if not clean:
            return False
        ok = self._dll.CredDeleteW(self._target(clean), _CRED_TYPE_GENERIC, 0)
        if not ok:
            err = ctypes.get_last_error()
            if err == _ERROR_NOT_FOUND:
                return False
            raise OSError(f"Windows Credential Manager delete failed (Win32 error {err}).")
        return True


class SecretVault:
    """High-level validated interface over ``SecretBackend``."""

    def __init__(self, backend: SecretBackend | None = None):
        self._backend: SecretBackend = backend or WindowsCredentialBackend()
        self.last_error: str | None = None

    @property
    def available(self) -> bool:
        return bool(self._backend.available)

    @property
    def backend_name(self) -> str:
        return self._backend.backend_name

    def list_entries(self) -> list[SecretSummary]:
        """Return safe summaries with ``Gemini API Key`` pinned first, then A-Z."""
        if not self.available:
            return []
        try:
            rows = self._backend.list_summaries()
            self.last_error = None
        except Exception as exc:
            self.last_error = str(exc)
            return []
        rows.sort(key=lambda r: (0 if r.is_gemini_key else 1, r.name.lower()))
        return rows

    def get(self, name: str) -> SecretEntry | None:
        if not self.available:
            return None
        clean = normalize_entry_name(name)
        if not clean:
            return None
        if is_gemini_key_entry(clean):
            clean = GEMINI_KEY_NAME
        try:
            entry = self._backend.get(clean)
            self.last_error = None
            return entry
        except Exception as exc:
            self.last_error = str(exc)
            return None

    def save(
        self,
        name: str,
        secret: str,
        account: str = "",
        note: str = "",
    ) -> tuple[bool, str]:
        """Validate and save an entry. Returns ``(ok, error_message)``."""
        if not self.available:
            return False, "Windows Credential Manager is unavailable on this system."
        ok, err = validate_entry(name, secret, account, note)
        if not ok:
            return False, err
        clean_name = normalize_entry_name(name)
        if is_gemini_key_entry(clean_name):
            clean_name = GEMINI_KEY_NAME
        entry = SecretEntry(
            name=clean_name,
            secret=str(secret).strip(),
            account=str(account or "").strip(),
            note=str(note or "").strip(),
        )
        try:
            self._backend.save(entry)
            return True, ""
        except Exception as exc:
            return False, f"Could not save entry: {exc}"

    def delete(self, name: str) -> tuple[bool, str]:
        if not self.available:
            return False, "Windows Credential Manager is unavailable on this system."
        clean = normalize_entry_name(name)
        if not clean:
            return False, "Select an entry to delete first."
        if is_gemini_key_entry(clean):
            clean = GEMINI_KEY_NAME
        try:
            removed = self._backend.delete(clean)
            if not removed:
                return False, f"Entry '{clean}' was not found in the vault."
            return True, ""
        except Exception as exc:
            return False, f"Could not delete entry: {exc}"


_DEFAULT_VAULT: SecretVault | None = None


def get_vault() -> SecretVault:
    """Return the active vault (Windows Credential Manager, or isolated test vault)."""
    global _DEFAULT_VAULT
    if _DEFAULT_VAULT is None:
        _DEFAULT_VAULT = SecretVault()
    return _DEFAULT_VAULT


@contextlib.contextmanager
def temp_vault(backend: SecretBackend | None = None) -> Iterator[SecretVault]:
    """Isolated in-memory vault for tests — NEVER touches real Windows credentials."""
    global _DEFAULT_VAULT
    prev = _DEFAULT_VAULT
    vault = SecretVault(backend=backend or MemorySecretBackend())
    _DEFAULT_VAULT = vault
    try:
        yield vault
    finally:
        _DEFAULT_VAULT = prev


def resolve_gemini_api_key(
    env_value: str | None = None,
    vault: SecretVault | None = None,
) -> tuple[str, str]:
    """Resolve the Gemini API key cleanly: OS env var first, then Windows Vault.

    Returns ``(api_key, source)`` where ``source`` is ``"env"``, ``"vault"``,
    or ``"none"``. Never raises on vault lookup errors.
    """
    env_clean = str(env_value or "").strip()
    if env_clean:
        return env_clean, "env"
    try:
        v = vault if vault is not None else get_vault()
        entry = v.get(GEMINI_KEY_NAME)
        if entry is not None and entry.secret.strip():
            return entry.secret.strip(), "vault"
    except Exception:
        pass
    return "", "none"
