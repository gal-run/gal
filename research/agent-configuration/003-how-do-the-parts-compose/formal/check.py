"""Checks the formal model of question 003 the way question 001's check.py checks its own: it builds, rests only on
Lean's standard axioms, and each mutant of a premise breaks the declaration that depends on that premise.

Run from anywhere once `lake build` has fetched Mathlib (README.md, Checking it yourself):
    python3 -I check.py
Each mutant swaps one rule of composition for its opposite (the strictest decision for the least strict, any hook for
every hook, an intersection for a union, the first match for the last). It counts as caught only if Lean rejects the
theorem named for it.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "check001", HERE.parent.parent / "001-what-is-it-called" / "formal" / "check.py")
check001 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check001)

MUTANTS = {  # name: (text in the model, replacement, the declaration it must break)
    "the least strict rule decides": ("  d ⊔ (R.filter fun i => applies i a).sup decision",
                                      "  d ⊓ (R.filter fun i => applies i a).inf decision", "deny_holds"),
    "a hook blocks only if every hook blocks": ("  H.sup fun h => blocks h a", "  H.inf fun h => blocks h a",
                                                "block_holds"),
    "confinements add up": ("  S.inf allows", "  S.sup allows", "confined_shrinks"),
    "the last matching rule decides": ("  ((L.find? fun i => applies i a).map decision).getD d",
                                       "  ((L.reverse.find? fun i => applies i a).map decision).getD d",
                                       "firstMatch_can_loosen"),
    "a lower scope's list is kept": ("  (L.findSome? sets).getD ∅", "  (L.reverse.findSome? sets).getD ∅",
                                     "replaced_can_drop"),
}

if __name__ == "__main__":
    sys.exit(check001.check(HERE, HERE / "Composition.lean", "Composition", MUTANTS))
