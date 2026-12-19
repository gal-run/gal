"""Check the 003 proofs and require each mutation of a claimed guarantee to fail for a proof reason."""
import os
import shutil
from pathlib import Path
from subprocess import PIPE, STDOUT, run
from tempfile import TemporaryDirectory

LEAN = shutil.which("lean") or os.path.expanduser("~/.elan/bin/lean")

MUTATIONS = {
    "Secret": [
        ("publishing that leaves the information unknown",
         "def publish (i : Info) : Info := { i with generallyKnown := true }", "def publish (i : Info) : Info := i"),
        ("a release that makes published information secret again",
         "| .release => { i with released := true }", "| .release => { i with released := true, generallyKnown := false }"),
        ("a review that publishes an unreleased designated item",
         "if i.designated ∧ ¬ i.released then i else publish i", "if i.released then i else publish i"),
        ("a grant to a reader off the need-to-know list", "(hr : r ∈ i.needToKnow) :", "(hr : True) :"),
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
