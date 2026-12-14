"""Checks the formal model of question E006 the way question 001's check.py checks its own: it builds, rests only on
Lean's standard axioms, and each mutant of a premise breaks the declaration that depends on that premise.

Run from anywhere once `lake build` has fetched Mathlib and built question E002's model (README.md):
    python3 -I check.py
Each mutant turns one premise around. It counts as caught only if Lean rejects the declaration named for it.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "check001", HERE.parent.parent / "001-what-is-it-called" / "formal" / "check.py")
check001 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check001)

MUTANTS = {
    "late override": ("n ≤ prior + 1", "n < prior + 1", "finite_fails"),
    "always release": ("| none => false", "| none => true", "sound_iff_no_override"),
    "include the limit": ("prior + 1 < n", "prior + 1 ≤ n", "early_agreement"),
}

if __name__ == "__main__":
    sys.exit(check001.check(HERE, HERE / "Retries.lean", "Release.Retries", MUTANTS))
