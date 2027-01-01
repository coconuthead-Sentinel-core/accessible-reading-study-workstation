#!/usr/bin/env python3
"""gemini_brain.py — optional BYOK Google Gemini API adapter for Sentinel Forge.

Sibling to ``ai_brain.py``. Imports ``google.genai`` inside ``try/except`` so
Sentinel runs 100% offline when the SDK or ``GEMINI_API_KEY`` is absent.

Privacy & safety invariants:
  - Reads ``GEMINI_API_KEY`` live from the process environment; never stores
    the key on ``self``, in ``HANDOFF_STATE.json``, in ``study.db``, or in logs.
  - Delegates payload construction to ``lyceum.gemini_client`` which forces
    ``store=False`` on every Interactions API request.
  - Uses ``gemini-helium`` by default (overrideable via ``SENTINEL_GEMINI_MODEL``,
    with deprecated model names automatically rejected).

Smoke test from this folder:
    python gemini_brain.py "Check 486 + 100 + 300 + 200"
"""
from __future__ import annotations

import os
import sys
from typing import Callable, Iterator, Optional, Sequence

from lyceum import gemini_client as _gc

# Optional dependency: importing must never break the app when google-genai is absent.
try:
    from google import genai as _genai
    _GENAI_IMPORTED = True
    _GENAI_ERR: Optional[str] = None
except Exception as _exc:
    _genai = None
    _GENAI_IMPORTED = False
    _GENAI_ERR = str(_exc)

EXPLAIN_SYSTEM = (
    "You are a patient study tutor. Explain the user's selected passage in "
    "plain, clear language (2-4 sentences), define any jargon in the selection, "
    "and stay grounded in what was provided."
)


class GeminiBrain:
    """Optional BYOK Gemini Interactions API client (``gemini-helium`` default)."""

    def __init__(
        self,
        model: Optional[str] = None,
        thinking_level: Optional[str] = None,
        client_factory: Optional[Callable[[str, int], object]] = None,
    ):
        self.model = _gc.validate_model(model or os.environ.get(_gc.ENV_MODEL))
        self.thinking_level = _gc.validate_thinking_level(
            thinking_level or os.environ.get(_gc.ENV_THINKING)
        )
        self._client_factory = client_factory
        self.available: bool = False
        self.last_error: Optional[str] = None
        self.recheck()

    @staticmethod
    def _resolve_key() -> tuple[str, str]:
        """Resolve API key live: OS env var first, then Windows Credential Manager Vault."""
        env_key = (os.environ.get(_gc.ENV_API_KEY) or "").strip()
        try:
            from lyceum import secret_store as _ss
            return _ss.resolve_gemini_api_key(env_key)
        except Exception:
            return (env_key, "env") if env_key else ("", "none")

    @classmethod
    def _env_key(cls) -> str:
        key, _src = cls._resolve_key()
        return key

    def _sdk_ready(self) -> bool:
        return bool(_GENAI_IMPORTED or self._client_factory is not None)

    def status(self) -> _gc.GeminiStatus:
        """Live readiness status (re-reads env & Windows Vault; never exposes the key)."""
        key, _src = self._resolve_key()
        return _gc.check_status(
            key,
            sdk_installed=self._sdk_ready(),
            model=self.model,
        )

    def recheck(self) -> bool:
        """Re-probe SDK availability and ``GEMINI_API_KEY`` live."""
        st = self.status()
        self.available = st.ready
        self.last_error = None if st.ready else st.reason
        return self.available

    def _make_client(self, api_key: str, timeout_ms: int):
        if self._client_factory is not None:
            return self._client_factory(api_key, timeout_ms)
        return _genai.Client(
            api_key=api_key,
            http_options={"timeout": int(timeout_ms)},
        )

    def ask(
        self,
        prompt: str,
        *,
        system: Optional[str] = None,
        context: str = "",
        history: Sequence = (),
        attachments: Sequence[_gc.MediaAttachment] = (),
        timeout_ms: int = 120_000,
    ) -> Optional[str]:
        """Send one stateless (`store=False`) turn to Gemini Interactions API."""
        if not self.recheck():
            return None
        api_key = self._env_key()
        try:
            payload = _gc.build_interaction_payload(
                prompt=prompt,
                system_text=system or _gc.CLOUD_SYSTEM_PROMPT,
                context_text=context,
                history_turns=history,
                attachments=attachments,
                model=self.model,
                thinking_level=self.thinking_level,
            )
            client = self._make_client(api_key, timeout_ms)
            resp = client.interactions.create(**payload)
            text = _gc.extract_output_text(resp)
            if not text:
                self.last_error = "Gemini returned an empty reply."
                return None
            self.last_error = None
            return text
        except Exception as exc:
            self.last_error = _gc.format_api_error(exc, api_key=api_key)
            return None

    def stream(
        self,
        prompt: str,
        *,
        system: Optional[str] = None,
        context: str = "",
        history: Sequence = (),
        attachments: Sequence[_gc.MediaAttachment] = (),
        timeout_ms: int = 120_000,
    ) -> Iterator[str]:
        """Yield incremental text deltas from ``interactions.create(..., stream=True)``."""
        if not self.recheck():
            return
        api_key = self._env_key()
        try:
            payload = _gc.build_interaction_payload(
                prompt=prompt,
                system_text=system or _gc.CLOUD_SYSTEM_PROMPT,
                context_text=context,
                history_turns=history,
                attachments=attachments,
                model=self.model,
                thinking_level=self.thinking_level,
            )
            client = self._make_client(api_key, timeout_ms)
            for event in client.interactions.create(**payload, stream=True):
                ev_type = (
                    event.get("event_type")
                    if isinstance(event, dict)
                    else getattr(event, "event_type", None)
                )
                if ev_type != "step.delta":
                    continue
                delta = (
                    event.get("delta")
                    if isinstance(event, dict)
                    else getattr(event, "delta", None)
                )
                d_type = (
                    delta.get("type")
                    if isinstance(delta, dict)
                    else getattr(delta, "type", None)
                )
                if d_type != "text":
                    continue
                chunk = (
                    delta.get("text")
                    if isinstance(delta, dict)
                    else getattr(delta, "text", "")
                )
                if chunk:
                    yield chunk
            self.last_error = None
        except Exception as exc:
            self.last_error = _gc.format_api_error(exc, api_key=api_key)
            return

    def explain(self, text: str, context: str = "") -> Optional[str]:
        """Plain-language explanation of a selected passage."""
        return self.ask(
            f"Explain this selection:\n\n{text}",
            system=EXPLAIN_SYSTEM,
            context=context,
        )


_GEMINI_BRAIN: Optional[GeminiBrain] = None


def get_gemini_brain() -> GeminiBrain:
    global _GEMINI_BRAIN
    if _GEMINI_BRAIN is None:
        _GEMINI_BRAIN = GeminiBrain()
    return _GEMINI_BRAIN


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "In one sentence, confirm you are ready to help."
    brain = get_gemini_brain()
    st = brain.status()
    print(f"[gemini ready: {st.ready} | model: {st.model} | reason: {st.reason}]")
    if not st.ready:
        print(_gc.setup_instructions(st))
    else:
        reply = brain.ask(question)
        print(reply if reply is not None else f"[error: {brain.last_error}]")
