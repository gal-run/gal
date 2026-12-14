"""Checks the formal model: it builds, rests only on Lean's standard axioms, and each mutant of a premise breaks the
declaration that depends on that premise.

Run from anywhere once `lake build` has fetched Mathlib (README.md, Checking it yourself):
    python3 -I check.py
A mutant changes one premise taken from the sources. It counts as caught only if Lean rejects the declaration named
for it; a mutant that still checks, or fails elsewhere, means the theorems did not depend on that premise as claimed.
"""
import bisect
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = HERE / "AgentConfiguration.lean"
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
MUTANTS = {  # name: (text in the model, replacement, the declaration it must break)
    "plugins carry hooks": ("i.kind = .skill ∨ i.kind = .allowedTools ∨ i.kind = .mcpServer}",
                            "i.kind = .skill ∨ i.kind = .allowedTools ∨ i.kind = .mcpServer ∨ i.kind = .hook}",
                            "portable_controls"),
    "Agent Plugins defines hooks": ("  | .agentPlugins => {.skill, .mcpServer}",
                                    "  | .agentPlugins => {.skill, .mcpServer, .hook}",
                                    "standards_define_no_stable_control"),
    "allowed-tools is stable": ("  | .agentSkills => {.skill}\n", "  | .agentSkills => {.skill, .allowedTools}\n",
                                "standards_define_no_stable_control"),
    "Agent Skills defines no allowed-tools": ("  | .agentSkills => {.allowedTools}\n", "  | .agentSkills => ∅\n",
                                              "only_control_is_allowed_tools"),
    "skills are controls": ("  | .instructionFile | .skill | .command | .memory => .context",
                            "  | .instructionFile | .command | .memory => .context\n  | .skill => .control",
                            "portable_controls"),
    "the lowest scope wins": ("order.findSome? fun s", "order.reverse.findSome? fun s", "managed_setting_wins"),
    "settings may tie": ("def NoTies (C : Config) : Prop := ∀ s k, (settingsAt C s k).Subsingleton",
                         "def NoTies (_ : Config) : Prop := True", "settings_determined_by_items"),
    "guidance is sorted, not read in order": (
        "(C.filter fun i => decide (i.kind.part = .context)).map (·.value)",
        "((C.filter fun i => decide (i.kind.part = .context)).map (·.value)).mergeSort (fun a b => decide (a ≤ b))",
        "guidance_not_determined_by_items"),
    "the plugin scope above managed": ("def claudeOrder : List Scope := [.managed, .commandLine, .localProject, "
                                       ".sharedProject, .user, .plugin]",
                                       "def claudeOrder : List Scope := [.plugin, .managed, .commandLine, "
                                       ".localProject, .sharedProject, .user]", "example"),
}
DECLARATION = re.compile(r"^(?:theorem|def|abbrev|inductive|structure|example)\b ?([^\s:({]*)", re.M)


def lean(path: Path, here: Path) -> subprocess.CompletedProcess:
    """Checks one file against the Mathlib of the package in `here` (run `lake build` first, which also fetches it)."""
    return subprocess.run(["lake", "env", "lean", str(path)], cwd=here, capture_output=True, text=True, timeout=900)


def broken(src: str, output: str) -> set:
    """The declarations that contain an error line of Lean's output (an example is named `example`)."""
    starts = [(src.count("\n", 0, m.start()) + 1, m.group(1) or "example") for m in DECLARATION.finditer(src)]
    lines = [start for start, _ in starts]
    errors = (int(n) for n in re.findall(r"\.lean:(\d+):\d+: error", output))
    return {starts[k - 1][1] for k in (bisect.bisect_right(lines, n) for n in errors) if k}


def check(here: Path, model: Path, namespace: str, mutants: dict) -> int:
    """Builds the model, prints the axioms each theorem rests on, and runs the mutants; question 003 reuses it."""
    if not shutil.which("lake") or not (here / ".lake" / "packages" / "mathlib").is_dir():
        print("needs lake on PATH and Mathlib fetched: see README.md, Checking it yourself", file=sys.stderr)
        return 2
    src = model.read_text(encoding="utf-8")
    theorems = re.findall(r"^theorem ([\w?']+)", src, re.M)
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / "Probe.lean"
        probe.write_text(src + "\n" + "".join(f"#print axioms {namespace}.{t}\n" for t in theorems),
                         encoding="utf-8")
        run = lean(probe, here)
        if run.returncode != 0:
            print(run.stdout + run.stderr)
            return 1
        for line in run.stdout.splitlines():
            print(line)
            if set(re.findall(r"[\w.]+", line.partition("depends on axioms:")[2])) - STANDARD_AXIOMS:
                failures.append(f"non-standard axioms: {line}")
        for name, (old, new, target) in mutants.items():
            if src.count(old) != 1:
                failures.append(f"mutant {name!r}: its text is not in the model exactly once")
                continue
            mutated = src.replace(old, new)
            path = Path(tmp) / "Mutant.lean"
            path.write_text(mutated, encoding="utf-8")
            run = lean(path, here)
            hit = broken(mutated, run.stdout + run.stderr)
            caught = run.returncode != 0 and target in hit
            print(f"mutant {name!r}: breaks {', '.join(sorted(hit)) or 'nothing'}"
                  f"{'' if caught else f'; EXPECTED {target}'}")
            if not caught:
                failures.append(f"mutant {name!r} did not break {target}")
    for f in failures:
        print("FAIL:", f, file=sys.stderr)
    return 1 if failures else 0


def main() -> int:
    return check(HERE, MODEL, "AgentConfiguration", MUTANTS)


if __name__ == "__main__":
    sys.exit(main())
