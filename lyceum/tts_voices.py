"""The curated offline Piper voices and download URLs.

GATE-04 came back on 2026-12-15 asking for US female + male offline voices;
Q33 (2026-12-18) added British female + male voices; Q37 (2026-12-19)
retired the unstable ``en_US-ryan-medium`` v1.0.0 checkpoint (whose VITS
duration predictor collapsed to ~5 w/s) in favor of ``en_US-ryan-high``
and added ``en_US-joe-medium`` for five rock-solid offline voices.

Pseudocode
    the default pack is Amy, Ryan (high), Joe, Cori, and Alan
    retired unstable voice files are filtered out of the Voice picker
    a voice id is locale, speaker, and quality
    the download URL is built from those three parts (pinned to v1.0.0)
    a bad id is refused
"""
from __future__ import annotations

import re

FEMALE_VOICE = "en_US-amy-medium"
MALE_VOICE = "en_US-ryan-high"
US_MALE_VOICE_2 = "en_US-joe-medium"
UK_FEMALE_VOICE = "en_GB-cori-medium"
UK_MALE_VOICE = "en_GB-alan-medium"
DEFAULT_VOICES = (
    FEMALE_VOICE,
    MALE_VOICE,
    US_MALE_VOICE_2,
    UK_FEMALE_VOICE,
    UK_MALE_VOICE,
)

# Q37 (2026-12-19): en_US-ryan-medium (v1.0.0) collapses its VITS duration
# predictor into rapid garbled speech (~5 w/s) even on clean 17-word clauses.
# Excluded from the picker and removed by scripts/install_tts.ps1.
RETIRED_VOICES: tuple[str, ...] = ("en_US-ryan-medium",)

# Friendly toolbar labels for curated voices (Q33 + Q37).
VOICE_LABELS: dict[str, str] = {
    FEMALE_VOICE: "Amy (US Female)",
    MALE_VOICE: "Ryan (US Male)",
    US_MALE_VOICE_2: "Joe (US Male)",
    UK_FEMALE_VOICE: "Cori (UK Female)",
    UK_MALE_VOICE: "Alan (UK Male)",
}

# Region code -> short human label for any extra .onnx voice dropped in tts/voices.
_REGION_SHORT: dict[str, str] = {
    "US": "US",
    "GB": "UK",
    "AU": "AU",
    "MX": "MX",
    "ES": "ES",
    "AR": "AR",
}

# Q24 (2026-12-18): pin to v1.0.0 rather than main — upstream main upgraded
# en_US-amy-medium and en_US-ryan-medium to Piper 1.5.0 with 2-character
# vowel-cluster keys ("aɪ", "aʊ", ...), which abort piper.exe 2023.11.14-2
# with '"aɪ" is not a single codepoint' and leave Read highlighting silently.
_HUB = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0"
_VOICE_ID = re.compile(
    r"^([a-z]{2})_([A-Z]{2})-([a-z0-9_]+)-(x_low|low|medium|high)$")


def voice_display_label(voice_id_or_filename: str) -> str:
    """Clean, readable Voice picker label for a Piper voice id or .onnx filename."""
    stem = (voice_id_or_filename or "").strip()
    if stem.endswith(".onnx.json"):
        stem = stem[:-10]
    elif stem.endswith(".onnx"):
        stem = stem[:-5]
    if stem in VOICE_LABELS:
        return VOICE_LABELS[stem]
    match = _VOICE_ID.fullmatch(stem)
    if match is not None:
        _lang, region, speaker, _quality = match.groups()
        pretty = " ".join(part.capitalize() for part in speaker.split("_") if part)
        tag = _REGION_SHORT.get(region, region)
        return f"{pretty} ({tag})"
    return stem.replace("en_US-", "").replace("en_GB-", "").replace("_", " ").title()


def sort_voice_filenames(filenames: list[str] | tuple[str, ...]) -> list[str]:
    """Order curated DEFAULT_VOICES first (US, then UK), then extras A-Z.

    Excludes any model in RETIRED_VOICES so retired unstable checkpoints
    disappear from the Voice picker even before disk cleanup runs.
    """
    retired = {f"{vid}.onnx" for vid in RETIRED_VOICES}
    rank = {f"{vid}.onnx": i for i, vid in enumerate(DEFAULT_VOICES)}
    onnx_only = [
        f for f in filenames
        if str(f).endswith(".onnx") and str(f) not in retired
    ]
    return sorted(onnx_only, key=lambda f: (rank.get(f, len(rank)), f.lower()))


def voice_config_compatible(config: dict | None) -> tuple[bool, str]:
    """Check whether a parsed ``.onnx.json`` config works with piper.exe 2023.11.14-2.

    The Windows C++ binary requires every key in ``phoneme_id_map`` to be a
    single Unicode codepoint. Piper 1.5.0 configs add multi-codepoint keys
    such as ``"aɪ"`` that cause an immediate abort (exit -1073740791).
    """
    if not isinstance(config, dict):
        return False, "voice config is not a JSON object"
    pmap = config.get("phoneme_id_map")
    if not isinstance(pmap, dict) or not pmap:
        return False, "voice config is missing phoneme_id_map"
    bad = [k for k in pmap.keys() if not isinstance(k, str) or len(k) != 1]
    if bad:
        sample = ", ".join(repr(k) for k in bad[:4])
        ver = config.get("piper_version") or "unknown"
        return (
            False,
            f"incompatible Piper {ver} voice config (multi-codepoint phonemes: {sample})",
        )
    return True, ""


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
    """The voices the installer fetches plus retired unstable ids to clean up.

    None means the curated DEFAULT_VOICES pack. An explicit empty list is
    refused, so a blank argument cannot quietly install nothing.
    """
    if voice_ids is None:
        chosen = DEFAULT_VOICES
    else:
        chosen = tuple(voice_ids)
        if not chosen:
            raise ValueError("the installer needs at least one voice id")
    return {
        "voices": [voice_record(voice_id) for voice_id in chosen],
        "retired": list(RETIRED_VOICES),
    }
