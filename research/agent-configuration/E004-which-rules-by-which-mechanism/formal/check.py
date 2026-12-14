"""Checks the formal model of question E004 the way question 001's check.py checks its own: it builds, rests only on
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

CONTROLS = "  controls := fun a => decide (a = r)\n"
MUTANTS = {  # name: (text in the model, replacement, the declaration it must break)
    "the release is not controlled": (CONTROLS, "  controls := fun _ => false\n", "release_gate_keeps"),
    "a release whose state fails goes through": ("then .allow else .suppress", "then .allow else .allow",
                                                 "release_gate_keeps"),
    "the gate controls every action": (CONTROLS, "  controls := fun _ => true\n", "release_gate_passes_others"),
    "the breaking action is controlled": ("(hc : M.controls a = false) (hP : ¬ P (apply s0 a))",
                                          "(hc : M.controls a = true) (hP : ¬ P (apply s0 a))",
                                          "between_releases_needs_every_action"),
}

if __name__ == "__main__":
    sys.exit(check001.check(HERE, HERE / "Points.lean", "Enforcement.Points", MUTANTS))
