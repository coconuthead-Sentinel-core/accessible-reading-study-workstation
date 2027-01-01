"""Headless unit tests for lyceum/gemini_client.py and gemini_brain.py.

Zero Tkinter, zero network, zero live API key required. Proves:
- Pure model/thinking validation rejects deprecated models and falls back safely.
- Status checks and error formatting NEVER leak API key values.
- Media attachment encoding validates MIME types, empties, and size caps, and
  repr() never dumps base64 payloads.
- Interactions API payloads enforce store=False, never include deprecated
  temperature/top_p/top_k keys, and pack image/PDF/history/context cleanly.
- GeminiBrain recheck() picks up GEMINI_API_KEY live, calls mocked
  client.interactions.create(), streams step.delta text chunks, and degrades
  cleanly when google-genai or GEMINI_API_KEY is absent.
"""
from __future__ import annotations

import os
import sys
import types
import unittest
from unittest import mock

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

import gemini_brain
from lyceum import gemini_client as gc


class _FakeInteractions:
    def __init__(self, reply_text="Verified: 486 + 100 + 300 + 200 = 1,086.",
                 stream_chunks=("Hello ", "Sentinel!"), error=None):
        self.calls = []
        self.reply_text = reply_text
        self.stream_chunks = stream_chunks
        self.error = error

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error is not None:
            raise self.error
        if kwargs.get("stream"):
            return [
                types.SimpleNamespace(
                    event_type="step.delta",
                    delta=types.SimpleNamespace(type="text", text=chunk),
                )
                for chunk in self.stream_chunks
            ]
        return types.SimpleNamespace(output_text=self.reply_text, steps=[])


class _FakeClient:
    def __init__(self, interactions):
        self.interactions = interactions


class GeminiClientPureCoreTest(unittest.TestCase):
    def test_validate_model_rejects_deprecated_and_invalid(self):
        self.assertEqual(gc.validate_model(None), "gemini-helium")
        self.assertEqual(gc.validate_model(""), "gemini-helium")
        self.assertEqual(gc.validate_model("gemini-2.5-flash"), "gemini-helium")
        self.assertEqual(gc.validate_model("gemini-2.0-flash"), "gemini-helium")
        self.assertEqual(gc.validate_model("gemini-1.5-pro"), "gemini-helium")
        self.assertEqual(gc.validate_model("gemini-4-argon"), "gemini-helium")
        self.assertEqual(gc.validate_model("bad model with spaces"), "gemini-helium")
        self.assertEqual(gc.validate_model("gemini-helium"), "gemini-helium")
        self.assertEqual(gc.validate_model("gemini-4-neon"), "gemini-4-neon")

    def test_validate_thinking_level(self):
        for lvl in ("minimal", "low", "medium", "high", "xhigh"):
            self.assertEqual(gc.validate_thinking_level(lvl.upper()), lvl)
        self.assertEqual(gc.validate_thinking_level("invalid"), "medium")
        self.assertEqual(gc.validate_thinking_level(None), "medium")

    def test_mode_label_roundtrip(self):
        for key, label in gc.CHAT_MODES:
            self.assertEqual(gc.mode_key_for_label(label), key)
            self.assertEqual(gc.mode_label_for_key(key), label)
        self.assertEqual(gc.mode_key_for_label("unknown"), "local")

    def test_check_status_never_leaks_api_key(self):
        secret = "AIzaSySUPER_SECRET_TEST_KEY_999"
        s1 = gc.check_status(secret, sdk_installed=False)
        self.assertFalse(s1.ready)
        self.assertTrue(s1.has_key)
        self.assertFalse(s1.sdk_installed)
        self.assertNotIn(secret, s1.reason)
        self.assertNotIn(secret, repr(s1))

        s2 = gc.check_status("", sdk_installed=True)
        self.assertFalse(s2.ready)
        self.assertFalse(s2.has_key)
        self.assertIn("GEMINI_API_KEY", s2.reason)

        s3 = gc.check_status(secret, sdk_installed=True)
        self.assertTrue(s3.ready)
        self.assertNotIn(secret, s3.reason)
        self.assertNotIn(secret, repr(s3))

    def test_encode_media_bytes_validation_and_repr_safety(self):
        att, err = gc.encode_media_bytes(
            b"\x89PNG\r\n\x1a\nfake-png-bytes",
            name="audit_screen.png",
            mime_type="image/png",
            width=1280,
            height=720,
            source="clipboard",
        )
        self.assertEqual(err, "")
        self.assertIsNotNone(att)
        self.assertTrue(att.is_image)
        self.assertFalse(att.is_document)
        self.assertNotIn(att.data_b64, repr(att))
        self.assertIn("1280×720", gc.format_attachment_chip(att))

        pdf, err = gc.encode_media_bytes(
            b"%PDF-1.7 sample", name="auto_policy.pdf", mime_type="application/pdf"
        )
        self.assertEqual(err, "")
        self.assertTrue(pdf.is_document)
        self.assertIn("auto_policy.pdf", gc.format_attachment_chip(pdf))

        # Rejections: empty, unsupported MIME, oversized
        bad_empty, err_e = gc.encode_media_bytes(b"", name="x.png", mime_type="image/png")
        self.assertIsNone(bad_empty)
        self.assertIn("empty", err_e.lower())

        bad_mime, err_m = gc.encode_media_bytes(b"abc", name="x.exe", mime_type="application/octet-stream")
        self.assertIsNone(bad_mime)
        self.assertIn("unsupported", err_m.lower())

        bad_big, err_b = gc.encode_media_bytes(b"a" * 2048, name="big.png", mime_type="image/png", max_bytes=1024)
        self.assertIsNone(bad_big)
        self.assertIn("limit", err_b.lower())

    def test_build_interaction_payload_invariants_text_and_multimodal(self):
        # Text-only with history & context
        payload = gc.build_interaction_payload(
            prompt="Check my Core budget math.",
            context_text="Rent 486, Utilities 100",
            history_turns=[("Hi", "Hello!"), ("Is rent 486?", "Yes, 486.")],
        )
        self.assertEqual(payload["model"], "gemini-helium")
        self.assertIs(payload["store"], False)
        self.assertEqual(payload["generation_config"], {"thinking_level": "medium"})
        for forbidden in ("temperature", "top_p", "top_k"):
            self.assertNotIn(forbidden, payload["generation_config"])
        self.assertIsInstance(payload["input"], str)
        self.assertIn("Rent 486", payload["input"])
        self.assertIn("Recent conversation:", payload["input"])
        self.assertIn("Check my Core budget math.", payload["input"])

        # Multimodal: image + PDF with empty prompt uses DEFAULT_MEDIA_PROMPT
        img, _ = gc.encode_media_bytes(b"pngdata", name="screen.png", mime_type="image/png")
        pdf, _ = gc.encode_media_bytes(b"%PDF", name="form.pdf", mime_type="application/pdf")
        mm = gc.build_interaction_payload(prompt="", attachments=[img, pdf])
        self.assertIs(mm["store"], False)
        self.assertIsInstance(mm["input"], list)
        self.assertEqual(len(mm["input"]), 3)
        self.assertEqual(mm["input"][0]["type"], "image")
        self.assertEqual(mm["input"][0]["mime_type"], "image/png")
        self.assertEqual(mm["input"][1]["type"], "document")
        self.assertEqual(mm["input"][1]["mime_type"], "application/pdf")
        self.assertEqual(mm["input"][2]["type"], "text")
        self.assertIn("examine the attached", mm["input"][2]["text"])

        with self.assertRaises(ValueError):
            gc.build_interaction_payload(prompt="   ")

    def test_extract_output_text_supports_output_text_and_steps_fallback(self):
        r1 = types.SimpleNamespace(output_text="  Clean answer.  ")
        self.assertEqual(gc.extract_output_text(r1), "Clean answer.")

        r2 = {
            "steps": [
                {"type": "thought", "summary": "thinking..."},
                {
                    "type": "model_output",
                    "content": [
                        {"type": "text", "text": "Part 1. "},
                        {"type": "text", "text": "Part 2."},
                    ],
                },
            ]
        }
        self.assertEqual(gc.extract_output_text(r2), "Part 1. Part 2.")
        self.assertEqual(gc.extract_output_text(None), "")

    def test_format_api_error_scrubs_secret_and_explains_cleanly(self):
        secret = "AIzaSyDO_NOT_LEAK_ME"
        msg401 = gc.format_api_error(RuntimeError(f"401 API_KEY_INVALID {secret}"), api_key=secret)
        self.assertNotIn(secret, msg401)
        self.assertIn("GEMINI_API_KEY", msg401)

        msg429 = gc.format_api_error(RuntimeError("429 RESOURCE_EXHAUSTED"))
        self.assertIn("quota", msg429.lower())

        msg_net = gc.format_api_error(ConnectionError("DNS resolution failed"))
        self.assertIn("Local (Offline)", msg_net)

        msg_misc = gc.format_api_error(RuntimeError(f"Unexpected boom {secret}"), api_key=secret)
        self.assertNotIn(secret, msg_misc)
        self.assertIn("[REDACTED]", msg_misc)


class GeminiBrainAdapterTest(unittest.TestCase):
    def test_recheck_picks_up_env_var_live_and_ask_sends_store_false(self):
        fake_ix = _FakeInteractions(reply_text="Total is $1,086.00.")
        created_with = []

        def factory(key, timeout_ms):
            created_with.append((key, timeout_ms))
            return _FakeClient(fake_ix)

        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GEMINI_API_KEY", None)
            brain = gemini_brain.GeminiBrain(client_factory=factory)
            self.assertFalse(brain.available)
            self.assertIn("GEMINI_API_KEY", brain.last_error)
            self.assertIsNone(brain.ask("Hello"))

            # User sets GEMINI_API_KEY later -> recheck picks it up!
            os.environ["GEMINI_API_KEY"] = "test-live-key-123"
            self.assertTrue(brain.recheck())
            self.assertTrue(brain.available)
            self.assertIsNone(brain.last_error)

            img, _ = gc.encode_media_bytes(b"imgbytes", name="shot.png", mime_type="image/png")
            reply = brain.ask("Check my numbers", attachments=[img])
            self.assertEqual(reply, "Total is $1,086.00.")
            self.assertEqual(len(fake_ix.calls), 1)
            call = fake_ix.calls[0]
            self.assertEqual(call["model"], "gemini-helium")
            self.assertIs(call["store"], False)
            self.assertEqual(call["input"][0]["type"], "image")
            # Key was never stored as a public attribute on brain
            self.assertNotIn("test-live-key-123", repr(brain.__dict__))

    def test_stream_yields_text_deltas_and_handles_errors_cleanly(self):
        fake_ix = _FakeInteractions(stream_chunks=("First ", "second."))
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test-stream-key"}):
            brain = gemini_brain.GeminiBrain(
                client_factory=lambda _k, _t: _FakeClient(fake_ix)
            )
            chunks = list(brain.stream("Say hello"))
            self.assertEqual("".join(chunks), "First second.")

        err_ix = _FakeInteractions(error=TimeoutError("request timed out"))
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test-err-key"}):
            brain2 = gemini_brain.GeminiBrain(
                client_factory=lambda _k, _t: _FakeClient(err_ix)
            )
            self.assertIsNone(brain2.ask("Hello"))
            self.assertIn("timed out", brain2.last_error.lower())


    def test_recheck_picks_up_key_from_windows_vault_without_env_var(self):
        from lyceum import secret_store as ss

        fake_ix = _FakeInteractions(reply_text="Vault key worked!")
        seen_keys = []

        def factory(key, timeout_ms):
            seen_keys.append(key)
            return _FakeClient(fake_ix)

        with ss.temp_vault() as vault, mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GEMINI_API_KEY", None)
            brain = gemini_brain.GeminiBrain(client_factory=factory)
            self.assertFalse(brain.available)

            # Saving Gemini API Key in Keys & Vault unlocks GeminiBrain immediately!
            ok, err = vault.save(ss.GEMINI_KEY_NAME, "vault-saved-key-777", "Google AI Studio")
            self.assertTrue(ok, err)
            self.assertTrue(brain.recheck())
            self.assertTrue(brain.available)

            reply = brain.ask("Verify 1 + 1")
            self.assertEqual(reply, "Vault key worked!")
            self.assertEqual(seen_keys, ["vault-saved-key-777"])
            self.assertNotIn("vault-saved-key-777", repr(brain.__dict__))


if __name__ == "__main__":
    unittest.main()
