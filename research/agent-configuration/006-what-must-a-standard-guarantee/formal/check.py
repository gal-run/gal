"""Checks the formal model of question 006 the way question 001's check.py checks its own: it builds, rests only on
Lean's standard axioms, and each mutant of a premise breaks the declaration that depends on that premise.

Run from anywhere once `lake build` has fetched Mathlib (README.md, Checking it yourself):
    python3 -I check.py
Each mutant turns one premise around. It counts as caught only if Lean rejects the theorem named for it.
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
    "an action the controls are not asked about is denied": (
        "(fun r => H.applies r a = true))) else allow", "(fun r => H.applies r a = true))) else deny",
        "without_mediation"),
    "a guarantee bounds the decision from above": (
        "  ∀ C, R ⊆ C → ∀ a, Reaches H X a → d ≤ outcome H C a", "  ∀ C, R ⊆ C → ∀ a, Reaches H X a → outcome H C a ≤ d",
        "four_suffice"),
    "the protocol may carry out a looser decision": (
        "  ∀ x, d ≤ x → d ≤ H.enforce x", "  ∀ x, d ≤ x → H.enforce x ≤ x", "four_suffice"),
    "the law may loosen as rules are added": (
        "(hL : Monotone H.law)", "(hL : Antitone H.law)", "four_suffice"),
    "rules see more than the observation": (
        "  ∀ r a b, obs a = obs b → H.applies r a = H.applies r b", "  ∀ r a b, obs a = obs b → True",
        "sound_precise_needs_determination"),
    "precise rules may apply outside the scope": (
        "  ∀ a, ¬ Reaches H X a → ∀ r ∈ R, H.applies r a = false", "  ∀ a, ¬ Reaches H X a → ∀ r ∈ R, True",
        "sound_precise_needs_determination"),
}

if __name__ == "__main__":
    sys.exit(check001.check(HERE, HERE / "Guarantee.lean", "Guarantee", MUTANTS))
