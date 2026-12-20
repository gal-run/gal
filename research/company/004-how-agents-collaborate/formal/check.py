"""Check the 004 proofs and require each mutation of a claimed guarantee to fail for a proof reason."""
import os
import shutil
from pathlib import Path
from subprocess import PIPE, STDOUT, run
from tempfile import TemporaryDirectory

LEAN = shutil.which("lean") or os.path.expanduser("~/.elan/bin/lean")

MUTATIONS = {
    "Forge": [
        ("an archive that accepts a message whose identifier is taken",
         "  if m.id ∈ a.ids then none\n  else match m.parent with", "  if False then none\n  else match m.parent with"),
        ("an archive that accepts a reply to a message that is missing or not older",
         "if p ∈ a.ids ∧ p < m.id then some (m :: a) else none", "if True then some (m :: a) else none"),
        ("applying a series that nobody but its author has reviewed",
         "rec.reviews.any fun x => x.1 == s.id && x.2 != s.author", "rec.reviews.any fun x => x.1 == s.id"),
        ("an acceptance in one area counted for every area the series touches",
         "x.1 == s.id && x.2.1 == area && x.2.2 == m", "x.1 == s.id && x.2.2 == m"),
        ("a sign-off from an agent", "  | .agent _ => false\n\ndef signoffsOk", "  | .agent _ => true\n\ndef signoffsOk"),
        ("a merge into the integration tree while the window is closed",
         "  | .closed => none", "  | .closed => some (subtree ++ integration)"),
        ("an entry made under the series' author instead of a maintainer",
         "| some (m :: _) => some ({ series := s.id, author := s.author, acceptedBy := m } :: tree)",
         "| some (m :: _) => some ({ series := s.id, author := s.author, acceptedBy := s.author } :: tree)"),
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
