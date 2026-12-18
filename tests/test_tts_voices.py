"""The installer names both Piper voices, and the URL follows the id."""
import os
import unittest

from lyceum import tts_voices

_INSTALLER = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "scripts", "install_tts.ps1")


class DefaultPairTest(unittest.TestCase):
    def test_the_default_pair_is_amy_then_ryan(self):
        self.assertEqual(
            tts_voices.DEFAULT_VOICES,
            ("en_US-amy-medium", "en_US-ryan-medium"))

    def test_the_manifest_lists_both_files(self):
        rows = tts_voices.install_manifest()["voices"]
        self.assertEqual(
            [row["id"] for row in rows],
            ["en_US-amy-medium", "en_US-ryan-medium"])
        self.assertEqual(rows[0]["onnx_name"], "en_US-amy-medium.onnx")
        self.assertEqual(rows[1]["json_name"], "en_US-ryan-medium.onnx.json")


class VoiceUrlTest(unittest.TestCase):
    def test_amy_url_uses_amy_not_a_hardcoded_neighbor(self):
        onnx, config = tts_voices.voice_urls("en_US-amy-medium")
        self.assertTrue(onnx.endswith(
            "/en/en_US/amy/medium/en_US-amy-medium.onnx"))
        self.assertTrue(config.endswith(
            "/en/en_US/amy/medium/en_US-amy-medium.onnx.json"))

    def test_ryan_url_uses_ryan(self):
        onnx, config = tts_voices.voice_urls("en_US-ryan-medium")
        self.assertIn("/en/en_US/ryan/medium/en_US-ryan-medium.onnx", onnx)
        self.assertTrue(config.endswith(".onnx.json"))
        self.assertNotIn("/amy/", onnx)

    def test_a_bad_id_is_refused(self):
        for bad in ("", "amy", "en_US-amy-medium.onnx", "../amy",
                    "en_US-Amy-medium"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    tts_voices.voice_urls(bad)

    def test_one_requested_id_does_not_silently_add_the_other(self):
        rows = tts_voices.install_manifest(("en_US-ryan-medium",))["voices"]
        self.assertEqual([row["id"] for row in rows], ["en_US-ryan-medium"])

    def test_an_empty_request_is_refused(self):
        with self.assertRaises(ValueError):
            tts_voices.install_manifest(())


class InstallerScriptTest(unittest.TestCase):
    def test_the_script_asks_the_kernel_for_the_list(self):
        with open(_INSTALLER, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("install_manifest", text)
        self.assertIn("voice_config_compatible", text)
        self.assertNotIn("/en/en_US/amy/medium/", text)
        self.assertNotIn("tts/ already exists", text)


class VoiceConfigCompatibilityTest(unittest.TestCase):
    """Q24 (2026-12-18): piper.exe 2023.11.14-2 aborts on multi-codepoint keys."""

    def test_urls_pin_to_v1_0_0_not_moving_main(self):
        onnx, config = tts_voices.voice_urls("en_US-amy-medium")
        self.assertIn("/resolve/v1.0.0/", onnx)
        self.assertIn("/resolve/v1.0.0/", config)

    def test_single_codepoint_map_is_compatible(self):
        ok, reason = tts_voices.voice_config_compatible({
            "piper_version": "1.0.0",
            "phoneme_id_map": {"_": [0], "a": [14], "ɪ": [74]},
        })
        self.assertTrue(ok)
        self.assertEqual(reason, "")

    def test_piper_1_5_multi_codepoint_vowel_cluster_is_rejected(self):
        ok, reason = tts_voices.voice_config_compatible({
            "piper_version": "1.5.0",
            "phoneme_id_map": {"_": [0], "aɪ": [161], "oʊ": [165]},
        })
        self.assertFalse(ok)
        self.assertIn("1.5.0", reason)
        self.assertIn("aɪ", reason)

    def test_missing_or_malformed_config_is_rejected(self):
        for bad in (None, {}, {"phoneme_id_map": {}}):
            ok, reason = tts_voices.voice_config_compatible(bad)
            self.assertFalse(ok)
            self.assertTrue(reason)


if __name__ == "__main__":
    unittest.main()
