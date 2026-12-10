"""Checks the formal model: it builds, rests only on Lean's standard axioms, and each mutant of a premise fails.

Run from anywhere with Lean 4.36.0 on PATH (sh install-lean.sh prints its bin directory):
    python3 -I check.py
A mutant changes one premise taken from the sources; if it still builds, the theorems did not depend on that premise.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = HERE / "AgentConfiguration.lean"
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
MUTANTS = {  # name: (text in the model, replacement); each must make the model fail to check
    "plugins carry hooks": ("i.kind = .skill ∨ i.kind = .mcpServer",
                            "i.kind = .skill ∨ i.kind = .mcpServer ∨ i.kind = .hook"),
    "Agent Plugins defines hooks": ("  | .agentPlugins, .mcpServer => some .stable\n",
                                    "  | .agentPlugins, .mcpServer => some .stable\n"
                                    "  | .agentPlugins, .hook => some .stable\n"),
    "allowed-tools is stable": ("  | .agentSkills, .permission => some .experimental",
                                "  | .agentSkills, .permission => some .stable"),
    "skills are controls": ("  | .instructionFile | .skill | .command | .memory => .context",
                            "  | .instructionFile | .command | .memory => .context\n  | .skill => .control"),
    "the lowest scope wins": ("order.findSome? fun s", "order.reverse.findSome? fun s"),
    "guidance is sorted, not read in order": (
        "(C.filter fun i => decide (i.kind.part = .context)).map (·.value)",
        "((C.filter fun i => decide (i.kind.part = .context)).map (·.value)).mergeSort (fun a b => decide (a ≤ b))"),
}


def lean(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["lean", str(path)], capture_output=True, text=True, timeout=600)


def main() -> int:
    src = MODEL.read_text(encoding="utf-8")
    theorems = re.findall(r"^theorem ([\w?']+)", src, re.M)
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / "Probe.lean"
        probe.write_text(src + "\n" + "".join(f"#print axioms AgentConfiguration.{t}\n" for t in theorems),
                         encoding="utf-8")
        run = lean(probe)
        if run.returncode != 0:
            print(run.stdout + run.stderr)
            return 1
        for line in run.stdout.splitlines():
            axioms = set(re.findall(r"[\w.]+", line.partition("depends on axioms:")[2]))
            if axioms - STANDARD_AXIOMS:
                failures.append(f"non-standard axioms: {line}")
        print(f"model checks: {len(theorems)} theorems, axioms within {sorted(STANDARD_AXIOMS)}")
        for name, (old, new) in MUTANTS.items():
            if src.count(old) != 1:
                failures.append(f"mutant {name!r}: its text is not in the model exactly once")
                continue
            mutant = Path(tmp) / "Mutant.lean"
            mutant.write_text(src.replace(old, new), encoding="utf-8")
            killed = lean(mutant).returncode != 0
            print(f"mutant {name!r}: {'fails, as it must' if killed else 'STILL CHECKS'}")
            if not killed:
                failures.append(f"mutant {name!r} still checks")
    for f in failures:
        print("FAIL:", f, file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
