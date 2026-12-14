"""Checks the formal model of question E002 the way question 001's check.py checks its own: it builds, rests only on
Lean's standard axioms, and each mutant of a premise breaks the declaration that depends on that premise.

Run from anywhere once `lake build` has fetched Mathlib (README.md, Checking it yourself):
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

MUTANTS = {  # name: (text in the model, replacement, the declaration it must break)
    "text alone stops actions": (
        "controls := fun _ => true, decide := fun _ => .allow }",
        "controls := fun _ => true, decide := fun _ => .suppress }", "text_alone_guarantees_only_tautologies"),
    "a suppressed action takes effect anyway": (
        "    | .suppress => some run\n", "    | .suppress => some (run ++ [a])\n", "guard_keeps"),
    "an action the mechanism does not control is stopped": (
        "  else some (run ++ [a])", "  else some run", "uncontrolled_action_breaks"),
    "the model must propose something": (
        "  ∀ ps : List Act, R (exec M [] ps)", "  ∀ ps : List Act, ps ≠ [] → R (exec M [] ps)",
        "must_happen_unenforceable"),
    "a gate may also edit": (
        "M.decide o = .allow ∨ M.decide o = .suppress ∨ M.decide o = .halt",
        "M.decide o = .allow ∨ M.decide o = .suppress ∨ M.decide o = .halt ∨ ∃ b, M.decide o = .edit b",
        "same_look_no_exact_gate"),
    "the advisor may loosen": ("  | _ => first", "  | s => s", "step_withAdvisor"),
    "a loosening advisor's allow does not override": ("  | .allow => .allow\n", "  | .allow => first\n",
                                                      "advisor_that_may_loosen"),
}

if __name__ == "__main__":
    sys.exit(check001.check(HERE, HERE / "Enforcement.lean", "Enforcement", MUTANTS))
