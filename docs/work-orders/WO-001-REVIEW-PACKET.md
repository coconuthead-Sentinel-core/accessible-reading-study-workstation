# WO-001 — INDEPENDENT REVIEW REQUEST

You are acting as an independent reviewer. You have **no push rights** and
are not being asked to fix anything. Your job is verification only.

Below are (A) the acceptance rubric the work was commissioned against, and
(B) the complete diff. For EACH rubric line, answer exactly one of:

  MET      — and name the specific line of the diff that proves it
  NOT MET  — and name what is missing or wrong
  CANNOT TELL — and name what you would need to see

Do not rewrite the code. Do not suggest style changes. Partial credit does
not exist. If you believe a rubric line is itself wrong, say so separately
at the end, under a heading "CHALLENGES TO THE RUBRIC".

Two things the maintainer states up front, so you can check them rather
than take them on trust:

  1. The maintainer originally claimed all 13 test failures shared one
     cause. They were 12 and 1. Verify the diff actually addresses BOTH.
  2. The second commit is the maintainer correcting his own instruction,
     not the contributor's work. Review it at least as hard as the first.

---

## A. RUBRIC

  [ ] R1  `python -m unittest discover -s tests` reports zero errors
          attributable to tests/test_srs.py
  [ ] R2  `lyceum/srs.py` contains no tier string literal, proven by a
          test in the suite and not by inspection
  [ ] R3  A fresh temp database accepts a default-zone card, with the
          isolation redirects the code under test can actually reach
  [ ] R4  No file outside IN SCOPE (lyceum/srs.py, tests/) is modified
  [ ] R5  The fix references lyceum.zones.DEFAULT rather than
          re-declaring the tier vocabulary anywhere

## B. DIFF

```diff
diff --git a/lyceum/srs.py b/lyceum/srs.py
index a40e084..5af6152 100644
--- a/lyceum/srs.py
+++ b/lyceum/srs.py
@@ -84,8 +84,9 @@ class SRSStats:
 
 # QA-19: tiers renamed off colour words (see lyceum/zones.py).
 # Imported rather than retyped -- a second copy of a vocabulary is
-# the copy that drifts.
-from lyceum.zones import TIERS as _VALID_ZONES
+# the copy that drifts. The add_card default is the zones default for
+# the same reason: a tier literal here is how that rename missed one call.
+from lyceum.zones import DEFAULT as _DEFAULT_ZONE, TIERS as _VALID_ZONES
 _MIN_HISTORY_FOR_RETENTION = 20
 
 
@@ -172,7 +173,7 @@ class SRSService:
     def add_card(self, deck_id: int, front: str, back: str, *,
                  media_path: str | None = None,
                  source_kind: str = "manual", source_ref: str | None = None,
-                 zone: str = "GREEN", cognitive_load: int | None = None,
+                 zone: str = _DEFAULT_ZONE, cognitive_load: int | None = None,
                  tags: list[str] | None = None,
                  now: datetime | None = None) -> int:
         """Creates a new py-fsrs Card, serializes to fsrs_card_json,
diff --git a/tests/test_srs.py b/tests/test_srs.py
index bdb4be6..4cfd1ce 100644
--- a/tests/test_srs.py
+++ b/tests/test_srs.py
@@ -3,13 +3,19 @@
 
 Run from the repo root:   python -m unittest discover -s tests
 """
+import ast
+import inspect
 import json
 import os
+import re
 import tempfile
 import unittest
 from datetime import datetime, timedelta, timezone
+from pathlib import Path
 
 from lyceum import srs
+from lyceum import zones
+from lyceum.db import db_location
 from lyceum.db import study_db
 
 NOW = datetime(2026, 7, 7, 12, 0, 0, tzinfo=timezone.utc)
@@ -18,14 +24,32 @@ NOW = datetime(2026, 7, 7, 12, 0, 0, tzinfo=timezone.utc)
 @unittest.skipIf(not srs.SRS_AVAILABLE, "py-fsrs not installed")
 class SRSBase(unittest.TestCase):
     def setUp(self):
+        # TWO redirects here, not three -- and the count is a decision,
+        # not an oversight.
+        #
+        # Law 11 says a guard that names one path must name every path to
+        # the same data. The paths that exist are the ones the code under
+        # test can actually reach. This module exercises lyceum/srs.py,
+        # which is a pure kernel: no Tk, no app module, and `grep -rn
+        # HANDOFF lyceum/` finds one comment and no code. So the reachable
+        # writes are the database itself and the legacy-migration copy.
+        #
+        # HANDOFF_STATE_PATH is reachable only when APP code runs, and
+        # redirecting it here would mean importing the ~31,700-line
+        # monolith into a kernel test -- coupling a fast test to the whole
+        # application to guard a file it cannot touch. A test that opens a
+        # room (see tests/test_rooms_smoke.py) genuinely needs all three.
         self._orig_db = study_db.STUDY_DB
         fd, self._path = tempfile.mkstemp(suffix=".db")
         os.close(fd)
         study_db.STUDY_DB = self._path
-        con = study_db.connect()
-        con.executescript(study_db.STUDY_SCHEMA)
-        con.commit()
-        con.close()
+        # Not the live database, so the legacy-migration gate must not
+        # copy the OneDrive file into this temp path.
+        db_location.assert_not_live_db(study_db.STUDY_DB)
+        # Raw STUDY_SCHEMA still creates the pre-QA-19 check. The
+        # migration inside init_study_db() is what makes a fresh file
+        # accept a current tier. Applying the script alone does not.
+        study_db.init_study_db()
         self.svc = srs.SRSService(study_db)
 
     def tearDown(self):
@@ -226,6 +250,73 @@ class ResyncTest(SRSBase):
         self.assertEqual(self.svc.resync(), 0)   # second pass: nothing to fix
 
 
+class ZoneDefaultTest(SRSBase):
+    """QA-19 left add_card's default on the old vocabulary. The validator
+    already speaks the new one, so an omitted zone must follow zones.DEFAULT
+    and the module must not keep a tier literal of its own."""
+
+    def test_omitted_zone_is_a_member_of_tiers(self):
+        cid = self.svc.add_card(self._deck(), "front", "back", now=NOW)
+        self.assertIn(self.svc.get_card(cid).zone, zones.TIERS)
+
+    def test_default_is_the_zones_constant_not_a_literal(self):
+        default = inspect.signature(
+            srs.SRSService.add_card).parameters["zone"].default
+        self.assertEqual(default, zones.DEFAULT)
+        expr = _add_card_zone_default_expr()
+        self.assertNotIsInstance(expr, ast.Constant)
+        if isinstance(expr, ast.Name):
+            self.assertIn(expr.id, {"_DEFAULT_ZONE", "DEFAULT"})
+        elif isinstance(expr, ast.Attribute):
+            self.assertEqual(expr.attr, "DEFAULT")
+        else:
+            self.fail(f"zone default must reference zones.DEFAULT, got {ast.dump(expr)}")
+        cid = self.svc.add_card(self._deck(), "front", "back", now=NOW)
+        self.assertEqual(self.svc.get_card(cid).zone, zones.DEFAULT)
+
+    def test_explicit_tiers_still_validate(self):
+        deck = self._deck()
+        for tier in zones.TIERS:
+            with self.subTest(tier=tier):
+                cid = self.svc.add_card(deck, tier, "back", zone=tier, now=NOW)
+                self.assertEqual(self.svc.get_card(cid).zone, tier)
+        with self.assertRaises(ValueError):
+            self.svc.add_card(deck, "front", "back", zone="BLUE", now=NOW)
+
+    def test_fresh_database_accepts_the_default_zone(self):
+        # The schema text still declares the old check. init_study_db()
+        # has already run in setUp; the table that was actually created
+        # must have been rebuilt, and a default-zone insert must land.
+        self.assertFalse(db_location.is_live_db(study_db.STUDY_DB))
+        self.assertIn("'GREEN'", study_db.STUDY_SCHEMA)
+        sql = study_db.db_query(
+            "SELECT sql FROM sqlite_master WHERE type='table' "
+            "AND name='memory_cards'")[0][0]
+        self.assertNotIn("'GREEN'", sql)
+        habits = study_db.db_query("SELECT COUNT(*) FROM habits")[0][0]
+        self.assertEqual(habits, 0)
+        cid = self.svc.add_card(self._deck(), "front", "back", now=NOW)
+        self.assertIn(self.svc.get_card(cid).zone, zones.TIERS)
+
+    def test_srs_module_has_no_tier_literals(self):
+        text = Path(srs.__file__).read_text(encoding="utf-8")
+        for word in ("GREEN", "YELLOW", "RED", "LIGHT", "MEDIUM", "HEAVY"):
+            with self.subTest(word=word):
+                self.assertIsNone(
+                    re.search(rf"\b{word}\b", text),
+                    f"{word} still appears in lyceum/srs.py")
+
+
+def _add_card_zone_default_expr():
+    tree = ast.parse(Path(srs.__file__).read_text(encoding="utf-8"))
+    for node in ast.walk(tree):
+        if isinstance(node, ast.FunctionDef) and node.name == "add_card":
+            for arg, expr in zip(node.args.kwonlyargs, node.args.kw_defaults):
+                if arg.arg == "zone" and expr is not None:
+                    return expr
+    raise AssertionError("add_card has no zone default")
+
+
 class UnavailableTest(unittest.TestCase):
     def test_construction_raises_cleanly_when_fsrs_missing(self):
         orig = srs.SRS_AVAILABLE
```
