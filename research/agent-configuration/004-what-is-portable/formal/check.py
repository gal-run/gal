"""Checks the formal model of question 004 the way question 001's check.py checks its own: it builds, rests only on
Lean's standard axioms, and each mutant of a premise breaks the declaration that depends on that premise.

Run from anywhere once `lake build` has fetched Mathlib (README.md, Checking it yourself):
    python3 -I check.py
Each mutant turns one premise around (a guarantee that allows looser outcomes, the least strict rule deciding, the
lower scope deciding). It counts as caught only if Lean rejects the theorem named for it.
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
    "a guarantee bounds the decision from above": ("  ∀ R', R ⊆ R' → d ≤ law R'", "  ∀ R', R ⊆ R' → law R' ≤ d",
                                                   "port_keeps"),
    "the least strict rule decides": ("  dflt ⊔ R.sup decision", "  dflt ⊓ R.inf decision", "denyWins_monotone"),
    "the lower scope decides": ("  if true ∈ R then allow else if false ∈ R then deny else ask",
                                "  if false ∈ R then deny else if true ∈ R then allow else ask", "port_can_lose"),
}

if __name__ == "__main__":
    sys.exit(check001.check(HERE, HERE / "Portability.lean", "Portability", MUTANTS))
