"""Checks the formal model of question 007 the way question 001's check.py checks its own: it builds, rests only on
Lean's standard axioms, and each mutant of a premise breaks the declaration that depends on that premise.

Run from anywhere once `lake build` has fetched Mathlib and built question 006's model (README.md, Checking it
yourself):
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

ROUTE = "(∀ s, A.spawns a s → Reaches A.proc X s → d ≤ max (outcome A.tool C a) (outcome A.proc C s))"
MUTANTS = {  # name: (text in the model, replacement, the declaration it must break)
    "a process route passes when either point allows": (
        "d ≤ max (outcome A.tool C a) (outcome A.proc C s))", "d ≤ min (outcome A.tool C a) (outcome A.proc C s))",
        "two_boundaries_suffice"),
    "the guarantee says nothing of routes through processes": (ROUTE, "True", "tool_boundary_alone_fails"),
    "the tool-call boundary's requirements also cover processes": (
        "(hP : MeetsFour A.proc R X d)", "(hP : MeetsFour A.tool R X d)", "two_boundaries_suffice"),
    "the shell's processes are asked about": (
        "proc := { effect := fun _ _ => True, consulted := fun _ => false,",
        "proc := { effect := fun _ _ => True, consulted := fun _ => true,", "tool_boundary_alone_fails"),
    "the law takes the most lenient rule": (
        "Decision := S.sup dec", "Decision := S.inf dec", "strictest_monotone"),
}

if __name__ == "__main__":
    sys.exit(check001.check(HERE, HERE / "Foundation.lean", "Foundation", MUTANTS))
