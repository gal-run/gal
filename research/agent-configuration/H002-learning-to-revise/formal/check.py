"""Check success and axiom output, then reject type-correct changes to statements or definitions."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile

FILE = Path(__file__).with_name("Choice.lean")
REPORT = FILE.parents[1]/"data/proofs-20261214.txt"
MUTANTS = (
    ("Require strict improvement despite ties", "total ms x ≤ total ms y := by", "total ms x < total ms y := by"),
    ("Equate different maximum scores", "total ms x = total ms y ↔", "total ms x ≤ total ms y ↔"),
    ("Invert the self-ranking ceiling", "assess ms score child ≤ assess ms score p :=",
     "assess ms score child ≥ assess ms score p :="),
    ("Reverse the choice inequality", "assess ms score copy ≤ assess ms score child) :\n    ∀ m",
     "assess ms score copy ≥ assess ms score child) :\n    ∀ m"),
    ("Ignore action ties", "→ a = p m)", "→ score m a = score m (p m))"),
    ("Align the true payoff with the heuristic", "fun a => if a then -1 else 1", "fun a => if a then 1 else -1"),
    ("Admit a failed proposal", "if allow proposed then", "if !allow proposed then"),
    ("Discard an eligible fallback", "else if allow old then some old else none", "else none"),
    ("Refuse after either failure", "none ↔ allow proposed = false ∧ allow old = false",
     "none ↔ allow proposed = false ∨ allow old = false"),
)


def lean(path):
    return subprocess.run(["lean", str(path)],capture_output=True,text=True,timeout=45)


def check():
    version = subprocess.check_output(["lean","--version"],text=True).strip()
    assert "version 4.36.0" in version
    code = FILE.read_text()
    assert not re.search(r"\b(sorry|admit|axiom|unsafe)\b",code)
    result = lean(FILE)
    assert result.returncode == 0 and not result.stderr and all(
        x not in result.stdout for x in ("sorry","warning:","error:")),result.stdout
    assert result.stdout.count("axioms") == code.count("\ntheorem ") == code.count("#print axioms ")
    report = [version, result.stdout.strip()]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)/FILE.name
        for label,a,b in MUTANTS:
            assert code.count(a)==1,label
            p.write_text(code.replace(a,b))
            k = lean(p)
            assert k.returncode and "error:" in k.stdout, label
            assert "unexpected token" not in k.stdout and "unknown identifier" not in k.stdout, label
            report.append("Rejected change — "+label)
    return "\n".join(report)+"\n"


if __name__ == "__main__":
    text = check()
    if sys.argv[1:] == ["--create"]:
        with REPORT.open("x") as f:
            f.write(text)
    assert text == REPORT.read_text()
    print(text,end="")
