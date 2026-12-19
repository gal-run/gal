"""Check the G001 proofs and require each mutation of a claimed guarantee to fail for a proof reason."""
import os
import shutil
from pathlib import Path
from subprocess import PIPE, STDOUT, run
from tempfile import TemporaryDirectory

LEAN = shutil.which("lean") or os.path.expanduser("~/.elan/bin/lean")

MUTATIONS = {
    "Chain": [
        ("unknown or incomplete decision admits", "  | _, _, _ => hold", "  | _, _, _ => admit"),
        ("lapsed review still stands", "if t < r then v else hold", "if t < r then v else v"),
        ("uncovered action admitted", "(combine t a ds).getD hold", "(combine t a ds).getD admit"),
        ("extra decisions may admit", "| [], extra => ∀ e, e ∈ extra → ∀ t, e.rule t ≠ admit", "| [], extra => True"),
        ("monotonicity without tightening", "(h : tightens ds ds') (t : Nat) (a : A) :", "(h : True) (t : Nat) (a : A) :"),
        ("gate ignores the signature",
         "if l.signed = true ∧ t < l.expires ∧ l.version = current then l.rule t a else hold",
         "if t < l.expires ∧ l.version = current then l.rule t a else hold"),
        ("missing release admits", "| none, _, _ => hold", "| none, _, _ => admit"),
        ("host admits when the hook does not run", "(hs : s ≠ admit)\n", "(hs : True)\n"),
        ("register reads presence as activation",
         "x.eligible && x.version == current)\n  then .active",
         "x.present && x.version == current)\n  then .active"),
        ("attestation not required to be truthful",
         "(ht : truthful w log) :\n    status log current T p t = .active →",
         "(ht : True) :\n    status log current T p t = .active →"),
        ("disablement visible before the window ends", "∀ t, d + T ≤ t →", "∀ t, d ≤ t →"),
    ],
}


def check(path):
    return run([LEAN, str(path)], stdout=PIPE, stderr=STDOUT, text=True)


for name, mutations in MUTATIONS.items():
    p = Path(__file__).with_name(name + ".lean")
    text = p.read_text()
    r = check(p)
    assert r.returncode == 0 and "sorry" not in r.stdout and "warning" not in r.stdout, r.stdout
    # `admit` is also a constructor here; Lean reports the placeholder tactic as a sorry warning, refused above.
    assert "axiom " not in text and "sorry" not in text
    print(r.stdout.strip())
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
