"""Unit tests for the design-law linter (lyceum.lint_designlaws).

Pure static analysis — no GUI. Verifies the linter catches the two recurring
UI traps and, as a regression gate, that the live app file stays free of the
constructor-tuple-pad crash that was swept project-wide.

Run from the repo root:   python -m unittest discover -s tests
"""
import os
import pathlib
import re
import unittest

from lyceum import lint_designlaws as lint

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_APP = os.path.join(_REPO, "sentinel_personal_development.py")


class RuleDetectionTest(unittest.TestCase):
    def test_flags_tuple_pady_in_constructor(self):
        src = "import tkinter as tk\ntk.Label(root, text='x', pady=(12, 2))\n"
        self.assertIn("A", [f.rule for f in lint.scan_source(src)])

    def test_flags_tuple_padx_in_constructor(self):
        src = "import tkinter as tk\ntk.Frame(root, padx=(8, 0))\n"
        self.assertIn("A", [f.rule for f in lint.scan_source(src)])

    def test_allows_tuple_pady_in_pack(self):
        self.assertEqual(lint.scan_source("lbl.pack(fill='x', pady=(12, 2))\n"), [])

    def test_allows_scalar_pady_in_constructor(self):
        src = "import tkinter as tk\ntk.Label(root, pady=6)\n"
        self.assertEqual(lint.scan_source(src), [])

    def test_flags_hardcoded_geometry(self):
        self.assertIn("B", [f.rule for f in lint.scan_source("root.geometry('800x600')\n")])

    def test_allows_computed_geometry(self):
        self.assertEqual(lint.scan_source("root.geometry(f'{w}x{h}')\n"), [])


class LiveSourceRegressionTest(unittest.TestCase):
    """The real app file must stay free of Rule A — the constructor-tuple-pad
    crash was fixed project-wide and must never regress."""

    def test_app_has_no_constructor_tuple_pad(self):
        if not os.path.exists(_APP):
            self.skipTest("app file not found")
        offenders = [f for f in lint.scan_file(_APP) if f.rule == "A"]
        self.assertEqual(
            offenders, [],
            "constructor-tuple pad regressed:\n" +
            "\n".join(f"  line {f.line}: {f.message}" for f in offenders))

    def test_app_has_no_hardcoded_geometry(self):
        """Windows must size from winfo_screenwidth/height (Design Law #1) —
        hardcoded .geometry('WxH') clips the owner's screen. The 4 original
        offenders now route through _fit_dialog; this locks Rule B at zero."""
        if not os.path.exists(_APP):
            self.skipTest("app file not found")
        offenders = [f for f in lint.scan_file(_APP) if f.rule == "B"]
        self.assertEqual(
            offenders, [],
            "hardcoded geometry regressed (use _fit_dialog / winfo_screen*):\n" +
            "\n".join(f"  line {f.line}: {f.message}" for f in offenders))


if __name__ == "__main__":
    unittest.main()


class EisenhowerQuadrantVocabularyTest(unittest.TestCase):
    """The app may only offer quadrant KEYS the app actually has.

    2026-12-01. Falcon One described the matrix as "do now, defer,
    schedule, and delegate". The foreman corrected him to "eliminate"
    off the schema -- and the correction was wrong. The shell labels
    that quadrant **"⏳ Do Later"** with the help text "Lower priority /
    can wait". He was reading the screen accurately; the schema key is
    the odd one out.

    Two separate things turned up, and only one is a defect:

    1. DEFECT, fixed in this commit. One status message read "Sort the
       rest: defer / delegate / schedule." ``defer`` is not a key, not a
       label, and not anywhere else in the shell -- it offered a bucket
       that does not exist in any form. Now reads schedule / delegate /
       eliminate.

    2. OPEN DESIGN QUESTION -- **DECIDED by Falcon One 2026-12-03,
       OPTION (a).** The key ``eliminate`` meant DELETE in Eisenhower's
       own matrix; the label "Do Later" meant DEFER. He chose to keep the
       gentler label and move the schema to match it, so the stored key
       is now ``later``.

       He was right from the start and the record should say so: he twice
       described his own matrix as "do now, defer, schedule, delegate",
       and the foreman corrected him off the schema. The correction was
       wrong. He was reading the screen accurately and the schema was the
       thing out of step. A personal-development tool wanting the gentler
       bucket on purpose is exactly what this is.

       Migration lives in ``init_study_db()``: 16 ``matrix_task_log``
       rows and one empty ``eisenhower`` row moved, verified against a
       COPY of the live database before shipping, and idempotent.

    This gate polices KEYS only. It deliberately does not police English
    labels, because the label is a design decision -- and now that the
    decision is made, the gate's job changes from "record the
    disagreement" to "hold the resolution", which is what the tests below
    do.
    """

    #: The only four. Source of truth is the column comment on the
    #: matrix tables in lyceum/db/study_db.py.
    QUADRANTS = ("do", "schedule", "delegate", "later")

    #: Keys that look real and are not. These are what a status message
    #: written from memory reaches for.
    IMPOSTOR_KEYS = ("defer", "deferred", "postpone", "discard")

    def _shell_source(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        return (root / "sentinel_personal_development.py").read_text(
            encoding="utf-8", errors="replace")

    def test_no_impostor_key_is_offered_beside_real_quadrant_keys(self):
        src = self._shell_source()
        offenders = []
        for n, line in enumerate(src.splitlines(), 1):
            low = line.lower()
            # Only lines that are talking about quadrants at all.
            if sum(q in low for q in ("delegate", "schedule", "eliminate")) < 2:
                continue
            for bad in self.IMPOSTOR_KEYS:
                if re.search(rf"\b{bad}\b", low):
                    offenders.append(f"line {n}: {bad!r} in {line.strip()[:80]}")
        self.assertEqual(offenders, [], nl_join(offenders))

    def test_the_four_real_quadrants_are_what_the_schema_stores(self):
        from lyceum.db import study_db
        # The module exports STUDY_SCHEMA. It has never exported SCHEMA, so
        # the old getattr(study_db, "SCHEMA", "") resolved to "" and this
        # test skipped itself on EVERY run it ever had -- a gate that was
        # green because it never opened. Read the real name, and assert the
        # column is there rather than skipping past its absence.
        schema = study_db.STUDY_SCHEMA
        self.assertIn("quadrant", schema,
                      "the schema no longer declares a quadrant column")
        for q in self.QUADRANTS:
            self.assertIn(q, schema)

    def test_the_label_and_the_key_now_agree(self):
        """The tripwire fired as designed, and this is its answer.

        It used to assert that BOTH "Do Later" and "eliminate" were
        present, so that resolving the mismatch in either direction would
        fail the suite and force whoever did it to say which option won
        in the commit message. That is exactly what happened: option (a),
        2026-12-03, owner's decision.

        Its job is now the opposite -- hold the resolution so the
        mismatch cannot creep back.
        """
        src = self._shell_source()
        self.assertIn("Do Later", src,
                      "option (a) keeps the gentler label; losing it "
                      "would silently re-decide a settled question")
        self.assertIn('("later",', src,
                      "the stored key must be `later`, matching the label")

    def test_the_old_key_is_gone_as_a_quadrant(self):
        """`eliminate` survives ONLY in the unrelated ABCDE feature.

        ABCDE priorities are a different system in the same app, where
        E genuinely does mean eliminate. That is not the quadrant key and
        must not be swept up by this rename -- so the gate names the
        exception rather than banning the word.
        """
        src = self._shell_source()
        offenders = []
        for n, line in enumerate(src.splitlines(), 1):
            if "eliminate" not in line.lower():
                continue
            low = line.lower()
            if "abcde" in low or '("e",' in low or "e·eliminate" in low:
                continue          # the ABCDE priority system
            if line.lstrip().startswith("#"):
                continue          # the comment recording this very rename
            offenders.append("line %d: %s" % (n, line.strip()[:80]))
        self.assertEqual(
            offenders, [],
            "`eliminate` is no longer a quadrant key: " + nl_join(offenders))


def nl_join(items):
    """Join with a newline. Built via chr(10) on purpose: this
    file is written by generated Python, and a literal backslash-n
    in generated source is exactly the trap that broke it once.
    """
    return chr(10).join(items)
