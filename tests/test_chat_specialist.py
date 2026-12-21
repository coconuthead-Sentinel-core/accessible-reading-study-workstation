"""Headless unit tests for Batch 14 (Q54 Path 1 — Local Specialist AI Chat kernel & multi-turn ai_brain)."""
import os
import sys
import unittest

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

import ai_brain
from lyceum import chat_specialist as cs
from lyceum import prompt_budget as pb


class TestSourcesAndQuickJobs(unittest.TestCase):
    def test_look_in_sources_round_trip(self):
        self.assertEqual(len(cs.LOOK_IN_SOURCES), 4)
        self.assertEqual(cs.LOOK_IN_SOURCES[0][0], "none")
        for key, label in cs.LOOK_IN_SOURCES:
            self.assertEqual(cs.source_key_for_label(label), key)
            self.assertEqual(cs.source_label_for_key(key), label)
        self.assertEqual(cs.source_key_for_label("unknown"), "none")

    def test_quick_jobs_preserve_draft_and_swap_prefixes_cleanly(self):
        self.assertEqual(len(cs.QUICK_JOBS), 4)
        # Empty draft -> starter text + target source.
        draft, src = cs.apply_quick_job("tidy", "")
        self.assertIn("Fix spelling", draft)
        self.assertEqual(src, "none")

        # Existing draft -> starter prepended cleanly without losing words.
        draft2, src2 = cs.apply_quick_job("keypoints", "My rent is due Friday and car insurance Monday.")
        self.assertIn("3 short, plain-English key points", draft2)
        self.assertIn("My rent is due Friday", draft2)
        self.assertEqual(src2, "none")

        # Switching quick job swaps prefix instead of stacking two prefixes!
        draft3, src3 = cs.apply_quick_job("find_card", draft2)
        self.assertNotIn("3 short, plain-English key points", draft3)
        self.assertIn("Look on my cards", draft3)
        self.assertIn("My rent is due Friday", draft3)
        self.assertEqual(src3, "cards")

        with self.assertRaises(ValueError):
            cs.apply_quick_job("bogus", "hi")

    def test_input_legibility_spec_honors_family_and_caps_composer_size(self):
        big = {
            "family": "OpenDyslexic",
            "size": 32,
            "spacing1": 6,
            "spacing3": 6,
            "wrap": "word",
        }
        out = cs.input_legibility_spec(big)
        self.assertEqual(out["family"], "OpenDyslexic")
        self.assertEqual(out["size"], cs.INPUT_MAX_FONT_SIZE)
        self.assertEqual((out["spacing1"], out["spacing3"]), (2, 2))

        small = {"family": "Verdana", "size": 14, "spacing1": 6, "spacing3": 6}
        out_small = cs.input_legibility_spec(small)
        self.assertEqual(out_small["family"], "Verdana")
        self.assertEqual(out_small["size"], 14)

        tiny = {"family": "Segoe UI", "size": 8}
        self.assertEqual(cs.input_legibility_spec(tiny)["size"], 12)


class TestBudgetAndTurnAssembly(unittest.TestCase):
    def setUp(self):
        self.budget = pb.budget(2048, cs.LOCAL_SPECIALIST_SYSTEM)

    def test_trim_to_token_budget_never_exceeds_cap_and_marks_cut(self):
        big = " ".join(f"word{i}" for i in range(2500))
        trimmed, was_trimmed = cs.trim_to_token_budget(big, 300)
        self.assertTrue(was_trimmed)
        self.assertLessEqual(pb.estimate_tokens(trimmed), 300)
        self.assertTrue(trimmed.endswith(cs.TRIM_MARKER))

        short = "Short note about my doctor appointment."
        same, was_trimmed2 = cs.trim_to_token_budget(short, 300)
        self.assertFalse(was_trimmed2)
        self.assertEqual(same, short)

    def test_oversized_user_prompt_is_refused_before_calling_model(self):
        huge_prompt = " ".join(["budget"] * 2500)
        plan = cs.assemble_local_turn(
            huge_prompt,
            budget=self.budget,
            system_text=cs.LOCAL_SPECIALIST_SYSTEM,
        )
        self.assertFalse(plan.fits)
        self.assertIn("words", plan.refusal_text)
        self.assertEqual(plan.history, ())
        self.assertEqual(plan.context_text, "")

    def test_giant_context_is_strictly_clamped_and_never_overflows_cup(self):
        giant_library = " ".join(f"passage{i}" for i in range(4000))
        history = [
            ("What is on card A3?", "Card A3 lists Dr. Patel — 555-0194."),
            ("Turn that into a reminder.", "Call Dr. Patel at 555-0194."),
        ]
        plan = cs.assemble_local_turn(
            "Summarize what matters here.",
            budget=self.budget,
            system_text=cs.LOCAL_SPECIALIST_SYSTEM,
            context_text=giant_library,
            history_turns=history,
            max_history_turns=2,
        )
        self.assertTrue(plan.fits)
        self.assertTrue(plan.context_trimmed)
        self.assertIn(cs.TRIM_MARKER, plan.context_text)
        self.assertLessEqual(plan.used_tokens, self.budget.prompt_tokens)
        self.assertEqual(plan.history_turns_kept, 2)
        self.assertEqual(len(plan.history), 4)

    def test_history_keeps_only_last_two_turns_and_drops_oldest_if_tight(self):
        turns = [
            ("Turn 1 question", "Turn 1 reply"),
            ("Turn 2 question", "Turn 2 reply"),
            ("Turn 3 question", "Turn 3 reply"),
        ]
        plan = cs.assemble_local_turn(
            "Now say that simpler.",
            budget=self.budget,
            system_text=cs.LOCAL_SPECIALIST_SYSTEM,
            history_turns=turns,
            max_history_turns=2,
        )
        self.assertTrue(plan.fits)
        self.assertEqual(plan.history_turns_kept, 2)
        flat_text = " ".join(m for _r, m in plan.history)
        self.assertNotIn("Turn 1", flat_text)
        self.assertIn("Turn 2", flat_text)
        self.assertIn("Turn 3", flat_text)

    def test_budget_meter_state_reports_ok_warn_and_over(self):
        lbl0, lv0 = cs.budget_meter_state("", self.budget)
        self.assertEqual(lv0, "ok")
        self.assertIn("0 / ~", lbl0)

        # ~85% of prompt tokens -> warn
        near_words = int(self.budget.prompt_tokens * 0.85)
        lbl_w, lv_w = cs.budget_meter_state(" ".join(["a"] * near_words), self.budget)
        self.assertEqual(lv_w, "warn")
        self.assertIn("nearly full", lbl_w)

        lbl_o, lv_o = cs.budget_meter_state(" ".join(["word"] * 2500), self.budget)
        self.assertEqual(lv_o, "over")
        self.assertIn("too long", lbl_o)


class TestLocalBrainMultiTurn(unittest.TestCase):
    def setUp(self):
        self._saved = (ai_brain.ollama if ai_brain._OLLAMA_IMPORTED else None,
                       ai_brain._OLLAMA_IMPORTED)

    def tearDown(self):
        saved_ollama, saved_imported = self._saved
        ai_brain._OLLAMA_IMPORTED = saved_imported
        if saved_ollama is not None:
            ai_brain.ollama = saved_ollama

    def test_ask_splices_prior_history_between_system_and_user(self):
        captured = {}

        class _FakeOllama:
            @staticmethod
            def list():
                return {"models": [{"model": ai_brain.DEFAULT_MODEL}]}

            @staticmethod
            def chat(**kwargs):
                captured["messages"] = kwargs["messages"]
                return {"message": {"content": "Call Dr. Patel at 555-0194."}}

        ai_brain._OLLAMA_IMPORTED = True
        ai_brain.ollama = _FakeOllama
        brain = ai_brain.LocalBrain()
        reply = brain.ask(
            "Make that a 1-line reminder.",
            system=cs.LOCAL_SPECIALIST_SYSTEM,
            context="[A3] Dr. Patel 555-0194",
            history=[("user", "What is on A3?"), ("assistant", "Dr. Patel — 555-0194.")],
        )
        self.assertEqual(reply, "Call Dr. Patel at 555-0194.")
        roles = [m["role"] for m in captured["messages"]]
        self.assertEqual(roles, ["system", "user", "assistant", "user"])
        self.assertIn("[A3]", captured["messages"][0]["content"])
        self.assertEqual(captured["messages"][1]["content"], "What is on A3?")
        self.assertEqual(captured["messages"][2]["content"], "Dr. Patel — 555-0194.")
        self.assertEqual(captured["messages"][3]["content"], "Make that a 1-line reminder.")


if __name__ == "__main__":
    unittest.main()
