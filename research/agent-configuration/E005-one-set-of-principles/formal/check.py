"""Checks the formal model of question E005 the way question 001's check.py checks its own: it builds, rests only on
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

MUTANTS = {  # name: (text in the model, replacement, the declaration it must break)
    "only the first mechanism in the stack judges": (
        "decide := fun o => tighten (answer M₁ o.1 o.2) (answer M₂ o.1 o.2) }",
        "decide := fun o => answer M₁ o.1 o.2 }", "stack_keeps"),
    "the first stacked mechanism may edit": ("(R₁ R₂ : Rule Act) (hg₁ : Gate M₁)\n    (hg₂ : Gate M₂) (hK₁ : Keeps M₁ R₁) (hK₂ : Keeps M₂ R₂) : Keeps",
                                             "(R₁ R₂ : Rule Act) (hg₁ : True)\n    (hg₂ : Gate M₂) (hK₁ : Keeps M₁ R₁) (hK₂ : Keeps M₂ R₂) : Keeps",
                                             "stack_keeps"),
    "the rewriting mechanism does not rewrite": ("decide := fun _ => .edit false }", "decide := fun _ => .allow }",
                                                 "unvetted_edit_breaks_the_stack"),
    "the gate judges the action as proposed, not as rewritten": ("match answer G o.1 b with", "match answer G o.1 o.2 with",
                                                                 "edit_then_gate_keeps"),
    "the rewriting mechanism may insert": ("(hi : ∀ run a bs, answer E run a ≠ .insert bs) (hg : Gate G)",
                                           "(hi : True) (hg : Gate G)", "edit_then_gate_keeps"),
    "the advisor refuses everything": ("step (withAdvisor M (fun _ _ => .allow)) run a = step M run a",
                                       "step (withAdvisor M (fun _ _ => .suppress)) run a = step M run a",
                                       "allowing_advisor_is_the_mechanism"),
}

if __name__ == "__main__":
    sys.exit(check001.check(HERE, HERE / "Principles.lean", "Enforcement.Principles", MUTANTS))
