"""Check the 001 proofs and require each mutation of a claimed guarantee to fail for a proof reason."""
import os
import shutil
from pathlib import Path
from subprocess import PIPE, STDOUT, run
from tempfile import TemporaryDirectory

LEAN = shutil.which("lean") or os.path.expanduser("~/.elan/bin/lean")

MUTATIONS = {
    "Line": [
        ("a trade-secret verdict names a reason the item lacks",
         "else if i.designated then .isSecret .tradeSecret", "else if i.designated then .isSecret .attack"),
        ("closed by default instead of open", "  else .isOpen\n", "  else .isSecret .tradeSecret\n"),
        ("a trade secret without a designation", "else if i.designated then", "else if true then"),
        ("a published credential becomes secret again",
         "if i.published then .isOpen", "if i.published && !i.credential then .isOpen"),
    ],
}


def check(path):
    return run([LEAN, str(path)], stdout=PIPE, stderr=STDOUT, text=True)


for name, mutations in MUTATIONS.items():
    p = Path(__file__).with_name(name + ".lean")
    text = p.read_text()
    r = check(p)
    assert r.returncode == 0 and "sorry" not in r.stdout and "warning" not in r.stdout, r.stdout
    assert "axiom " not in text and "sorry" not in text and "admit" not in text
    print(name, "checks:", text.count("\ntheorem "), "theorems, no placeholders, no declared axioms")
    with TemporaryDirectory() as tmp:
        for label, a, b in mutations:
            assert text.count(a) == 1, (label, text.count(a))
            mutant = Path(tmp) / "Mutant.lean"
            mutant.write_text(text.replace(a, b))
            m = check(mutant)
            ok = (m.returncode != 0 and "error" in m.stdout and "unexpected token" not in m.stdout
                  and "failed to infer" not in m.stdout and "unknown identifier" not in m.stdout)
            assert ok, (label, m.stdout[:2000])
            print(name, "rejected:", label)
