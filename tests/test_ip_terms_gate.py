"""Static gate for `modern-hci-ux` §2.5 — clean IP in shipped strings.

Why this gate exists
--------------------
Batch 16 scrubbed the 4DX *lead/lag measure* wording out of
`lyceum/first_screen.py`, shipped, and left three of the same strings
standing in the main file. That is the red-plum class *cross-cutting
affordance missed* doing exactly what its own standing law says it does:
**hand-applied sweeps always miss one, and every sweep must end with a
static gate.** Batch 16's sweep shipped without one. This is it.

A ratchet, not an allowlist
---------------------------
Twenty-eight violations are real, known, and ticketed as punch 31 — the
`💰 Treasury` surface, which Batch 17 renames wholesale. Failing the
build on all of them today would paint the gate permanently red, and a
gate that is always red gets scrolled past. That is the disease
`scripts/ci_test_gate.py` was built to cure, so it is not repeated here.

Instead each `(file, term)` carries a COUNT that can only shrink:

* more than the recorded count -> a NEW banned term shipped. Fail.
* fewer than the recorded count -> debt was paid. Fail, and say so, so
  the number is lowered in the same commit that paid it. A stale
  allowlist is how a pardon outlives the thing it pardoned.

Lowering a number is routine. Raising one needs a sentence saying who
decided and why — the same nuisance `ALLOWED_SKIPS` deliberately imposes.
"""
import os
import unittest

from lyceum.ip_terms import BANNED_TERMS, scan_source, tally

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: Source files whose shipped strings this gate guards.
SCANNED = (
    "sentinel_personal_development.py",
    "lyceum/treasury_board.py",
    "lyceum/first_screen.py",
    "lyceum/reward_engine.py",
    "lyceum/util.py",
)

#: Known, ticketed debt. `(file, term) -> (count, ticket)`.
#:
#: Every entry below is the `💰 Treasury` surface, measured at `fdb0069`
#: and filed as punch 31 plus
#: `docs/foreman/BATCH17_INTAKE_AUDIT_2026-12-24.md`. Batch 17 renames
#: these as part of the six-pillar consolidation; each line is deleted
#: as its door is renamed.
#:
#: `Lead Measure` is deliberately NOT here. Those three strings are the
#: Batch 16 escape and were fixed in the same commit that added this
#: gate — the gate was run red against them first, to prove it bites.
ALLOWED_DEBT: dict[tuple[str, str], tuple[int, str]] = {
    ("sentinel_personal_development.py", "All Seasons"):        (2, "punch 31"),
    ("sentinel_personal_development.py", "Core Four"):          (4, "punch 31"),
    ("sentinel_personal_development.py", "Critical Mass"):      (2, "punch 31"),
    ("sentinel_personal_development.py", "Dream Bucket"):       (5, "punch 31"),
    ("sentinel_personal_development.py", "Latte Factor"):       (3, "punch 31"),
    ("sentinel_personal_development.py", "PAW"):                (4, "punch 31"),
    ("sentinel_personal_development.py", "Save More Tomorrow"): (2, "punch 31"),
    ("sentinel_personal_development.py", "UAW"):                (2, "punch 31"),
    ("lyceum/treasury_board.py", "All Seasons"):                (1, "punch 31"),
    ("lyceum/treasury_board.py", "Core Four"):                  (1, "punch 31"),
    ("lyceum/treasury_board.py", "Critical Mass"):              (1, "punch 31"),
    ("lyceum/treasury_board.py", "Dream Bucket"):               (1, "punch 31"),
}


def _scan_repo():
    violations = []
    for rel in SCANNED:
        path = os.path.join(_REPO_ROOT, rel)
        with open(path, encoding="utf-8") as fh:
            violations.extend(scan_source(fh.read(), rel))
    return tuple(violations)


class TestScannerItself(unittest.TestCase):
    """Positive controls. A gate nobody has seen fail is not a gate."""

    def test_catches_a_banned_term_in_a_window_title(self):
        found = scan_source('win.title("Latte Factor")', "probe.py")
        self.assertEqual(len(found), 1, "gate blind to a banned window title")
        self.assertEqual(found[0].term, "Latte Factor")

    def test_catches_a_banned_term_inside_an_fstring(self):
        found = scan_source('x = tk.Label(text=f"Core Four secured {n}")',
                            "probe.py")
        self.assertEqual(len(found), 1, "gate blind to f-string content")

    def test_catches_a_plural_of_a_banned_term(self):
        found = scan_source('b = tk.Button(text="Open Dream Buckets")',
                            "probe.py")
        self.assertEqual(len(found), 1,
                         "a plural is the same trademark wearing an s")

    def test_ignores_comments_and_identifiers(self):
        """SCOPE.md's additive-only law: internal names stay put."""
        clean = (
            "# Latte Factor expense auditor (David Bach)\n"
            "def open_latte_factor(self):\n"
            "    self._latte_win = None\n"
            'ACCENT = "#0d9488"  # Save More Tomorrow\n'
        )
        self.assertEqual(scan_source(clean, "probe.py"), (),
                         "comments and identifiers are not shipped strings")

    def test_ignores_the_stored_door_primary_key(self):
        """`Door()` arg 0 is `treasury_doors.door`, a PRIMARY KEY."""
        found = scan_source('D = Door("latte", "Small Purchases", "SPEND", "x")',
                            "probe.py")
        self.assertEqual(found, (),
                         "renaming a stored key is a migration, not an IP fix")

    def test_flags_the_door_display_name(self):
        found = scan_source('D = Door("latte", "Latte Factor", "SPEND", "x")',
                            "probe.py")
        self.assertEqual(len(found), 1, "the Door display name IS shipped")

    def test_short_acronyms_do_not_cry_wolf(self):
        self.assertEqual(scan_source('x = tk.Label(text="spawn paws")',
                                     "probe.py"), (),
                         "PAW must not match inside 'spawn' or 'paws'")

    def test_unparseable_source_is_an_error_not_a_pass(self):
        with self.assertRaises(SyntaxError):
            scan_source("def (:", "probe.py")


class TestCleanIPRatchet(unittest.TestCase):

    def test_no_unticketed_banned_term_reaches_the_screen(self):
        counts = tally(_scan_repo())
        new = []
        for key, found in sorted(counts.items()):
            allowed = ALLOWED_DEBT.get(key, (0, ""))[0]
            if found > allowed:
                new.append(f"{key[0]} :: {key[1]!r} "
                           f"({found} shipped, {allowed} ticketed)")
        self.assertEqual(
            new, [],
            "modern-hci-ux 2.5: banned term(s) in shipped strings with no "
            "ticket:\n  " + "\n  ".join(new) +
            "\nRename the string, or add it to ALLOWED_DEBT with the ticket "
            "and a sentence saying who decided.")

    def test_paid_down_debt_is_removed_from_the_ratchet(self):
        counts = tally(_scan_repo())
        stale = []
        for key, (allowed, ticket) in sorted(ALLOWED_DEBT.items()):
            found = counts.get(key, 0)
            if found < allowed:
                stale.append(f"{key[0]} :: {key[1]!r} "
                             f"({found} left, {allowed} still ticketed "
                             f"under {ticket})")
        self.assertEqual(
            stale, [],
            "the ratchet only turns one way — debt was paid but the count "
            "was not lowered:\n  " + "\n  ".join(stale) +
            "\nLower the number (or delete the line) in this same commit.")

    def test_every_ticketed_file_is_actually_scanned(self):
        for (rel, _term) in ALLOWED_DEBT:
            self.assertIn(rel, SCANNED,
                          f"{rel} carries ticketed debt but is not scanned")

    def test_banned_terms_each_name_a_source(self):
        for term, source in BANNED_TERMS:
            self.assertTrue(term.strip(), "empty banned term")
            self.assertTrue(source.strip(),
                            f"{term!r} bans a word with no source named")


if __name__ == "__main__":
    unittest.main()
