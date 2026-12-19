"""Check the H003 proofs and require each mutation of a claimed guarantee to fail for a proof reason."""
import os
import shutil
from pathlib import Path
from subprocess import PIPE, STDOUT, run
from tempfile import TemporaryDirectory

LEAN = shutil.which("lean") or os.path.expanduser("~/.elan/bin/lean")

MUTATIONS = {
    "Placement": [
        ("a per-scope repository isolates without a matching read list",
         "(hacl : ∀ r s, w.acc r (w.place s) = w.allowed r s) : isolated w",
         "(hacl : True) : isolated w"),
        ("two scopes leak without sharing a repository", "(hsame : w.place s₁ = w.place s₂)", "(hsame : True)"),
        ("two scopes leak although their readers agree", "(h2 : w.allowed r s₂ = false)", "(h2 : True)"),
        ("code readers must be allowed without isolation being required",
         "(hiso : isolated w) : ∀ r, w.acc r code = true → w.allowed r s = true",
         "(hiso : True) : ∀ r, w.acc r code = true → w.allowed r s = true"),
        ("any replacement keeps every event", "(old new : List E) (h : ff old new) (e : E)", "(old new : List E) (h : True) (e : E)"),
        ("folding the extension first", "= d.foldl f (old.foldl f s₀)", "= old.foldl f (d.foldl f s₀)"),
        ("a move keeps every event without an exact copy", "(hcopy : copy = old)", "(hcopy : True)"),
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
