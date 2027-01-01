"""lyceum/gemini_client.py — pure stdlib kernel for optional BYOK Gemini API calls.

Zero Tkinter, zero SQLite, zero third-party SDK imports (``docs/SCOPE.md`` §2).
Prepares Interactions API payloads for ``gemini-helium`` (multimodal text,
screenshots/images, and PDFs), enforces privacy invariants (``store=False``,
API key never echoed in logs or errors), validates model/thinking settings,
and extracts reply text cleanly.
"""
from __future__ import annotations

import base64
import os
import re
from dataclasses import dataclass
from typing import Any, Sequence

#: Default Gemini model — unified 1M multimodal context, fast & token-efficient.
DEFAULT_GEMINI_MODEL: str = "gemini-helium"

#: Environment variable names (key stays in OS env, never in Git or OneDrive).
ENV_API_KEY: str = "GEMINI_API_KEY"
ENV_MODEL: str = "SENTINEL_GEMINI_MODEL"
ENV_THINKING: str = "SENTINEL_GEMINI_THINKING"

#: Thinking levels supported by ``gemini-helium`` in the Interactions API.
ALLOWED_THINKING_LEVELS: tuple[str, ...] = (
    "minimal",
    "low",
    "medium",
    "high",
    "xhigh",
)
DEFAULT_THINKING_LEVEL: str = "medium"

#: AI Chat engine choices: (canonical_key, display_label).
#: Local offline Ollama always stays first (default).
CHAT_MODES: tuple[tuple[str, str], ...] = (
    ("local", "💻 Local (Offline)"),
    ("cloud", "✦ Gemini Helium"),
)

_MODE_KEY_BY_LABEL: dict[str, str] = {label: key for key, label in CHAT_MODES}
_MODE_LABEL_BY_KEY: dict[str, str] = {key: label for key, label in CHAT_MODES}

#: Deprecated model prefixes that must never be sent to the Interactions API.
_DEPRECATED_PREFIXES: tuple[str, ...] = (
    "gemini-1.5",
    "gemini-2.0",
    "gemini-2.5",
    "gemini-3.0",
    "gemini-3-pro-preview",
    "gemini-4-argon",
)

#: Native multimodal MIME types accepted inline by Gemini Interactions API.
SUPPORTED_IMAGE_MIMES: frozenset[str] = frozenset({
    "image/png",
    "image/jpeg",
    "image/webp",
    "image/gif",
})
SUPPORTED_DOC_MIMES: frozenset[str] = frozenset({
    "application/pdf",
})

#: Inline byte ceilings (20 MB base64 cap ≈ 14.5 MB raw; images capped at 10 MB).
MAX_IMAGE_BYTES: int = 10 * 1024 * 1024
MAX_DOC_BYTES: int = 14 * 1024 * 1024

_EXT_TO_MIME: dict[str, str] = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".pdf": "application/pdf",
}

#: Calm, honest system prompt tuned for Sentinel's harder math, screenshot,
#: receipt, and plain-English document explanation tasks.
CLOUD_SYSTEM_PROMPT: str = (
    "You are Sentinel's optional cloud assistant (Gemini Helium), called only "
    "when the user chooses cloud help from their desktop workspace. Help with "
    "clear step-by-step math checks, summarizing and explaining complex forms "
    "(such as health or auto insurance documents), analyzing pasted screenshots "
    "or receipts, and structured study/planning questions. Write in calm, plain "
    "English with short sections and exact arithmetic. If text or numbers in an "
    "attached image or document are blurry, cut off, or missing, say so plainly "
    "instead of guessing. Never claim to provide licensed legal, medical, or "
    "financial advice — explain terms clearly and remind the user to verify "
    "official figures before signing."
)

#: Default prompt when the user pastes an image/PDF and hits Send with an empty box.
DEFAULT_MEDIA_PROMPT: str = (
    "Please examine the attached image or document and explain what you see "
    "clearly, double-checking any visible numbers or key details."
)


@dataclass(frozen=True)
class MediaAttachment:
    """Validated, base64-encoded image or PDF ready for Interactions API input."""

    name: str
    mime_type: str
    data_b64: str
    size_bytes: int
    width: int = 0
    height: int = 0
    source: str = "file"

    @property
    def is_image(self) -> bool:
        return self.mime_type in SUPPORTED_IMAGE_MIMES

    @property
    def is_document(self) -> bool:
        return self.mime_type in SUPPORTED_DOC_MIMES

    def __repr__(self) -> str:
        dims = f" {self.width}x{self.height}" if (self.width and self.height) else ""
        return (
            f"MediaAttachment(name={self.name!r}, mime_type={self.mime_type!r}, "
            f"size_bytes={self.size_bytes}{dims}, source={self.source!r})"
        )


@dataclass(frozen=True)
class GeminiStatus:
    """Live readiness snapshot for the optional Gemini API client.

    Never stores or exposes the API key value.
    """

    ready: bool
    reason: str
    model: str
    has_key: bool
    sdk_installed: bool


def mode_key_for_label(label: str) -> str:
    """Map an AI Chat engine dropdown label back to ``'local'`` or ``'cloud'``."""
    return _MODE_KEY_BY_LABEL.get((label or "").strip(), "local")


def mode_label_for_key(key: str) -> str:
    """Map ``'local'`` or ``'cloud'`` to its UI dropdown label."""
    return _MODE_LABEL_BY_KEY.get((key or "").strip().lower(), CHAT_MODES[0][1])


def validate_model(raw: str | None) -> str:
    """Return a clean, non-deprecated Gemini model ID (default ``gemini-helium``)."""
    m = (raw or "").strip()
    if not m:
        return DEFAULT_GEMINI_MODEL
    low = m.lower()
    for bad in _DEPRECATED_PREFIXES:
        if low.startswith(bad):
            return DEFAULT_GEMINI_MODEL
    # Guard against stray whitespace or control characters in env var.
    if not re.fullmatch(r"[A-Za-z0-9._/\-]+", m):
        return DEFAULT_GEMINI_MODEL
    return m


def validate_thinking_level(raw: str | None) -> str:
    """Clamp ``thinking_level`` to the values accepted by ``gemini-helium``."""
    lvl = (raw or "").strip().lower()
    return lvl if lvl in ALLOWED_THINKING_LEVELS else DEFAULT_THINKING_LEVEL


def check_status(
    api_key: str | None,
    sdk_installed: bool,
    model: str | None = DEFAULT_GEMINI_MODEL,
) -> GeminiStatus:
    """Classify readiness without ever copying ``api_key`` into the result."""
    clean_model = validate_model(model)
    has_key = bool((api_key or "").strip())
    if not sdk_installed:
        return GeminiStatus(
            ready=False,
            reason="google-genai SDK is not installed (run: pip install -U google-genai)",
            model=clean_model,
            has_key=has_key,
            sdk_installed=False,
        )
    if not has_key:
        return GeminiStatus(
            ready=False,
            reason=f"{ENV_API_KEY} environment variable is not set",
            model=clean_model,
            has_key=False,
            sdk_installed=True,
        )
    return GeminiStatus(
        ready=True,
        reason="Ready (BYOK · store=off)",
        model=clean_model,
        has_key=True,
        sdk_installed=True,
    )


def classify_file_mime(filename: str | None) -> str | None:
    """Return a native Gemini MIME type for image/PDF files, or ``None``."""
    if not filename:
        return None
    ext = os.path.splitext(str(filename).strip())[1].lower()
    return _EXT_TO_MIME.get(ext)


def encode_media_bytes(
    raw_bytes: bytes | bytearray,
    *,
    name: str,
    mime_type: str,
    width: int = 0,
    height: int = 0,
    source: str = "file",
    max_bytes: int | None = None,
) -> tuple[MediaAttachment | None, str]:
    """Validate and base64-encode raw image or PDF bytes.

    Returns ``(MediaAttachment, "")`` on success, or ``(None, plain_error)``.
    """
    mime = (mime_type or "").strip().lower()
    if mime not in SUPPORTED_IMAGE_MIMES and mime not in SUPPORTED_DOC_MIMES:
        return None, f"Unsupported attachment type ({mime or 'unknown'})."
    if not raw_bytes:
        return None, f"Attachment '{name or 'file'}' is empty."
    raw = bytes(raw_bytes)
    cap = (
        int(max_bytes)
        if max_bytes is not None
        else (MAX_DOC_BYTES if mime in SUPPORTED_DOC_MIMES else MAX_IMAGE_BYTES)
    )
    if len(raw) > cap:
        mb_cap = cap / (1024 * 1024)
        mb_got = len(raw) / (1024 * 1024)
        return (
            None,
            f"'{name or 'Attachment'}' is {mb_got:.1f} MB, over the {mb_cap:.0f} MB inline limit.",
        )
    b64 = base64.b64encode(raw).decode("ascii")
    clean_name = (name or ("Screenshot.png" if mime == "image/png" else "attachment")).strip()
    return (
        MediaAttachment(
            name=clean_name,
            mime_type=mime,
            data_b64=b64,
            size_bytes=len(raw),
            width=max(0, int(width or 0)),
            height=max(0, int(height or 0)),
            source=source,
        ),
        "",
    )


def format_attachment_chip(att: MediaAttachment) -> str:
    """Short human-readable chip shown beside the AI Chat attach controls."""
    kb = max(1, (att.size_bytes + 512) // 1024)
    size_str = f"{kb} KB" if kb < 1024 else f"{kb / 1024:.1f} MB"
    if att.is_image:
        dims = f"{att.width}×{att.height} · " if (att.width and att.height) else ""
        return f"🖼 {att.name} ({dims}{size_str})    ✕ remove"
    return f"📄 {att.name} ({size_str})    ✕ remove"


def _normalize_history_turns(
    history_turns: Sequence[Any] | None,
    max_turns: int,
) -> list[tuple[str, str]]:
    """Normalize either ``[(user, assistant), ...]`` pairs or flat
    ``[('user', txt), ('assistant', txt), ...]`` into clean ``(user, assistant)`` pairs.
    """
    if not history_turns or max_turns <= 0:
        return []
    items = list(history_turns)
    # Detect flat role-tagged sequence: ('user', ...) / ('assistant', ...)
    first = items[0]
    if (
        isinstance(first, (tuple, list))
        and len(first) == 2
        and str(first[0]).strip().lower() in ("user", "assistant", "model")
    ):
        pairs: list[tuple[str, str]] = []
        pending_user = ""
        for item in items:
            try:
                role, txt = item
            except (TypeError, ValueError):
                continue
            r = str(role or "").strip().lower()
            t = str(txt or "").strip()
            if not t:
                continue
            if r == "user":
                pending_user = t
            elif r in ("assistant", "model") and pending_user:
                pairs.append((pending_user, t))
                pending_user = ""
        return pairs[-int(max_turns):]

    pairs = []
    for item in items:
        try:
            u_txt, a_txt = item
        except (TypeError, ValueError):
            continue
        u_clean = str(u_txt or "").strip()
        a_clean = str(a_txt or "").strip()
        if u_clean and a_clean:
            pairs.append((u_clean, a_clean))
    return pairs[-int(max_turns):]


def build_interaction_payload(
    *,
    prompt: str,
    system_text: str = CLOUD_SYSTEM_PROMPT,
    context_text: str = "",
    history_turns: Sequence[Any] = (),
    attachments: Sequence[MediaAttachment] = (),
    model: str = DEFAULT_GEMINI_MODEL,
    thinking_level: str = DEFAULT_THINKING_LEVEL,
    max_history_turns: int = 6,
) -> dict[str, Any]:
    """Build a valid Gemini Interactions API request dictionary.

    Invariants:
      - ``store`` is ALWAYS ``False`` (no server-side conversation retention).
      - ``generation_config`` uses ``thinking_level`` and NEVER sends deprecated
        ``temperature``, ``top_p``, or ``top_k``.
      - Multimodal attachments use ``{"type": "image"|"document", ...}`` blocks
        paired with a ``{"type": "text", ...}`` block.
    """
    sections: list[str] = []
    ctx = (context_text or "").strip()
    if ctx:
        sections.append(f"Context from Sentinel:\n{ctx}")

    turns = _normalize_history_turns(history_turns, max_history_turns)
    if turns:
        lines = ["Recent conversation:"]
        for u_txt, a_txt in turns:
            lines.append(f"User: {u_txt}")
            lines.append(f"Assistant: {a_txt}")
        sections.append("\n".join(lines))

    user_text = (prompt or "").strip()
    if not user_text and attachments:
        user_text = DEFAULT_MEDIA_PROMPT
    if user_text:
        sections.append(user_text)

    assembled = "\n\n".join(sections).strip()
    if not assembled:
        raise ValueError("Cannot build Gemini request with empty prompt and no attachments.")

    att_list = [a for a in (attachments or ()) if isinstance(a, MediaAttachment)]
    if att_list:
        blocks: list[dict[str, Any]] = []
        for att in att_list:
            block_type = "document" if att.is_document else "image"
            blocks.append({
                "type": block_type,
                "mime_type": att.mime_type,
                "data": att.data_b64,
            })
        blocks.append({"type": "text", "text": assembled})
        input_value: Any = blocks
    else:
        input_value = assembled

    return {
        "model": validate_model(model),
        "input": input_value,
        "system_instruction": (system_text or CLOUD_SYSTEM_PROMPT).strip(),
        "store": False,
        "generation_config": {
            "thinking_level": validate_thinking_level(thinking_level),
        },
    }


def extract_output_text(response: Any) -> str:
    """Extract reply text from a ``google-genai`` Interaction response object or dict."""
    if response is None:
        return ""
    direct = (
        response.get("output_text")
        if isinstance(response, dict)
        else getattr(response, "output_text", None)
    )
    if isinstance(direct, str) and direct.strip():
        return direct.strip()

    steps = (
        response.get("steps")
        if isinstance(response, dict)
        else getattr(response, "steps", None)
    )
    chunks: list[str] = []
    for step in (steps or ()):
        s_type = step.get("type") if isinstance(step, dict) else getattr(step, "type", None)
        if s_type != "model_output":
            continue
        content = step.get("content") if isinstance(step, dict) else getattr(step, "content", None)
        for item in (content or ()):
            i_type = item.get("type") if isinstance(item, dict) else getattr(item, "type", None)
            if i_type != "text":
                continue
            txt = item.get("text") if isinstance(item, dict) else getattr(item, "text", None)
            if isinstance(txt, str) and txt:
                chunks.append(txt)
    return "".join(chunks).strip()


def cloud_budget_label(
    prompt: str,
    attachments: Sequence[MediaAttachment] = (),
    *,
    ready: bool = True,
) -> str:
    """Calm status readout on Row 3 when AI Chat is in Cloud (Gemini Helium) mode."""
    words = len((prompt or "").split())
    parts = [f"{words:,} words"]
    att_list = [a for a in (attachments or ()) if isinstance(a, MediaAttachment)]
    if att_list:
        imgs = sum(1 for a in att_list if a.is_image)
        pdfs = sum(1 for a in att_list if a.is_document)
        if imgs:
            parts.append(f"{imgs} image" if imgs == 1 else f"{imgs} images")
        if pdfs:
            parts.append(f"{pdfs} PDF" if pdfs == 1 else f"{pdfs} PDFs")
    parts.append("Gemini Helium · store=off" if ready else "Gemini setup needed")
    return " · ".join(parts)


def format_api_error(exc: BaseException, *, api_key: str = "") -> str:
    """Turn an API or network exception into calm plain English without leaking secrets."""
    raw = f"{type(exc).__name__}: {exc}"
    secret = (api_key or "").strip()
    if secret:
        raw = raw.replace(secret, "[REDACTED]")
    low = raw.lower()

    if any(tok in low for tok in ("401", "403", "api_key_invalid", "invalid api key", "permission_denied", "unauthenticated")):
        return (
            "Gemini rejected the API key (check your GEMINI_API_KEY in Windows "
            "Environment Variables and make sure the key is active in Google AI Studio)."
        )
    if any(tok in low for tok in ("429", "resource_exhausted", "rate limit", "quota")):
        return (
            "Gemini rate limit or quota reached — wait a moment and try again, "
            "or check your budget/quota in Google AI Studio."
        )
    if any(tok in low for tok in ("timeout", "timed out", "deadline")):
        return "Gemini timed out waiting for a reply — try again in a moment."
    if any(tok in low for tok in ("connection", "gaierror", "nameresolution", "unreachable", "offline", "dns", "network")):
        return (
            "Could not reach Google's Gemini API (check your internet connection, "
            "or switch back to 💻 Local (Offline) anytime)."
        )
    if "400" in low or "invalid_argument" in low:
        return f"Gemini could not read that request ({raw[:180]})."
    return f"Gemini request failed ({raw[:180]})."


def setup_instructions(status: GeminiStatus) -> str:
    """Friendly, copy-ready setup note when Cloud mode is selected before setup."""
    steps: list[str] = []
    if not status.sdk_installed:
        steps.append("1. Install Google's official SDK:  pip install -U google-genai")
    if not status.has_key:
        n = len(steps) + 1
        steps.append(
            f"{n}. Get a key at https://aistudio.google.com/apikey, then open "
            "📊 Track → 🔑 Keys & Vault and save it in the 'Gemini API Key' slot "
            f"(encrypted in Windows Credential Manager) — or set {ENV_API_KEY} "
            "in Windows Environment Variables."
        )
    body = "\n".join(steps) if steps else status.reason
    return (
        f"✦ Gemini Helium isn't ready yet ({status.reason}).\n\n"
        f"{body}\n\n"
        "Once saved, Sentinel reads your key automatically every time. "
        "Your draft is still safely in the box — or switch back to "
        "💻 Local (Offline) anytime."
    )
