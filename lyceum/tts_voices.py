"""The two Piper voices the toolbar is supposed to offer.

GATE-04 came back on 2026-12-15. The installer fetched one female
voice. The owner asked for a female voice and a male voice. Amy is
the female file the installer already named. Ryan is the male file
named in the 2026-12-04 note. No other male file was written down.

Pseudocode
    the default pair is Amy, then Ryan
    a voice id is locale, speaker, and quality
    the download URL is built from those three parts
    a bad id is refused
"""
from __future__ import annotations

import re

FEMALE_VOICE = "en_US-amy-medium"
MALE_VOICE = "en_US-ryan-medium"
DEFAULT_VOICES = (FEMALE_VOICE, MALE_VOICE)

_HUB = "https://huggingface.co/rhasspy/piper-voices/resolve/main"
_VOICE_ID = re.compile(
    r"^([a-z]{2})_([A-Z]{2})-([a-z0-9]+)-(low|medium|high)$")


def split_voice_id(voice_id: str) -> tuple[str, str, str, str]:
    """Language, locale, speaker, and quality. A bad id is refused."""
    match = _VOICE_ID.fullmatch(voice_id or "")
    if match is None:
        raise ValueError(f"not a Piper voice id: {voice_id!r}")
    language, region, speaker, quality = match.groups()
    return language, f"{language}_{region}", speaker, quality


def voice_urls(voice_id: str) -> tuple[str, str]:
    """The model URL and the config URL for one Piper voice id."""
    language, locale, speaker, quality = split_voice_id(voice_id)
    stem = f"{_HUB}/{language}/{locale}/{speaker}/{quality}/{voice_id}"
    return f"{stem}.onnx", f"{stem}.onnx.json"


def voice_record(voice_id: str) -> dict:
    """One download row: id, both URLs, and the file names on disk."""
    onnx_url, json_url = voice_urls(voice_id)
    return {
        "id": voice_id,
        "onnx_url": onnx_url,
        "json_url": json_url,
        "onnx_name": f"{voice_id}.onnx",
        "json_name": f"{voice_id}.onnx.json",
    }


def install_manifest(voice_ids: tuple[str, ...] | None = None) -> dict:
    """The voices the installer fetches. The default is Amy and Ryan.

    None means the default pair. An explicit empty list is refused,
    so a blank argument cannot quietly install nothing.
    """
    if voice_ids is None:
        chosen = DEFAULT_VOICES
    else:
        chosen = tuple(voice_ids)
        if not chosen:
            raise ValueError("the installer needs at least one voice id")
    return {"voices": [voice_record(voice_id) for voice_id in chosen]}
