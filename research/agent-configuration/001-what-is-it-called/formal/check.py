"""Checks the formal model: it builds, rests only on Lean's standard axioms, and each mutant of a premise breaks the
declaration that depends on that premise.

Run from anywhere with Lean 4.36.0 on PATH (sh install-lean.sh prints its bin directory):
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
    "plugins carry hooks": ("i.kind = .skill ∨ i.kind = .allowedTools ∨ i.kind = .mcpServer",
                            "i.kind = .skill ∨ i.kind = .allowedTools ∨ i.kind = .mcpServer ∨ i.kind = .hook",
                            "portable_plugin_controls"),
    "Agent Plugins defines hooks": ("  | .agentPlugins, .mcpServer => some .stable\n",
                                    "  | .agentPlugins, .mcpServer => some .stable\n"
                                    "  | .agentPlugins, .hook => some .stable\n",
                                    "standards_define_no_stable_control"),
    "allowed-tools is stable": ("  | .agentSkills, .allowedTools => some .experimental",
                                "  | .agentSkills, .allowedTools => some .stable",
                                "standards_define_no_stable_control"),
    "skills are controls": ("  | .instructionFile | .skill | .command | .memory => .context",
                            "  | .instructionFile | .command | .memory => .context\n  | .skill => .control",
                            "portable_plugin_controls"),
    "the lowest scope wins": ("order.findSome? fun s", "order.reverse.findSome? fun s", "managed_setting_wins"),
    "settings may tie": ("def NoTies (C : Config) : Prop :=\n"
                         "  ∀ a ∈ C, ∀ b ∈ C, a.kind = .setting → b.kind = .setting → "
                         "a.scope = b.scope → a.key = b.key → a = b",
                         "def NoTies (_ : Config) : Prop := True",
                         "settings_independent_of_order"),
    "guidance is sorted, not read in order": (
        "(C.filter fun i => decide (i.kind.part = .context)).map (·.value)",
        "((C.filter fun i => decide (i.kind.part = .context)).map (·.value)).mergeSort (fun a b => decide (a ≤ b))",
        "guidance_depends_on_order"),
    "the plugin scope above managed": ("def claudeOrder : List Scope := [.managed, .commandLine, .localProject, "
                                       ".sharedProject, .user, .plugin]",
                                       "def claudeOrder : List Scope := [.plugin, .managed, .commandLine, "
                                       ".localProject, .sharedProject, .user]", "example"),
}
DECLARATION = re.compile(r"^(?:theorem|def|abbrev|inductive|structure|example)\b ?([^\s:({]*)", re.M)


def lean(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["lean", str(path)], capture_output=True, text=True, timeout=600)


def broken(src: str, output: str) -> set:
    """The declarations that contain an error line of Lean's output (an example is named `example`)."""
    starts = [(src.count("\n", 0, m.start()) + 1, m.group(1) or "example") for m in DECLARATION.finditer(src)]
    lines = [start for start, _ in starts]
    errors = (int(n) for n in re.findall(r"\.lean:(\d+):\d+: error", output))
    return {starts[k - 1][1] for k in (bisect.bisect_right(lines, n) for n in errors) if k}


def main() -> int:
    if not shutil.which("lean"):
        print("lean is not on PATH: run PATH=\"$(sh install-lean.sh):$PATH\" first", file=sys.stderr)
        return 2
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
            print(line)
            if set(re.findall(r"[\w.]+", line.partition("depends on axioms:")[2])) - STANDARD_AXIOMS:
                failures.append(f"non-standard axioms: {line}")
        for name, (old, new, target) in MUTANTS.items():
            if src.count(old) != 1:
                failures.append(f"mutant {name!r}: its text is not in the model exactly once")
                continue
            mutated = src.replace(old, new)
            path = Path(tmp) / "Mutant.lean"
            path.write_text(mutated, encoding="utf-8")
            run = lean(path)
            hit = broken(mutated, run.stdout + run.stderr)
            caught = run.returncode != 0 and target in hit
            print(f"mutant {name!r}: breaks {', '.join(sorted(hit)) or 'nothing'}"
                  f"{'' if caught else f'; EXPECTED {target}'}")
            if not caught:
                failures.append(f"mutant {name!r} did not break {target}")
    for f in failures:
        print("FAIL:", f, file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
