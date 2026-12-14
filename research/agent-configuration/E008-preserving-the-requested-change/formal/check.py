"""Lean 4.36.0 positive checks and targeted negative tests on independent propositions."""

from pathlib import Path
from subprocess import run, PIPE, STDOUT
from tempfile import TemporaryDirectory

FILE = Path(__file__).with_name("Delivery.lean")
MUTATIONS = [
    ("drop mixed-case coverage", "(∀ i, panel (i, true))", "(∀ i, panel (i, false))"),
    ("let a query exclude three", "n ≤ left + 2", "n ≤ left + 3"),
    ("release on either check", "legacy x ∧ feature x\n", "legacy x ∨ feature x\n"),
    (
        "invert fixed-candidate direction",
        "useful (both legacy feature) audit x → useful legacy audit x",
        "useful legacy audit x → useful (both legacy feature) audit x",
    ),
    ("lose failure restriction", "legacy x ∧ audit x ∧ ¬ feature x", "legacy x ∧ audit x ∧ feature x"),
    ("drop audit premise", "∀ x, legacy x → audit x → feature x", "∀ x, legacy x → feature x"),
    ("reverse reversion claim", "legacy x ∧ ¬ both legacy feature x", "legacy x ∧ both legacy feature x"),
    ("weaken union test", "¬ (legacy x ∧ feature x ∧ audit x)", "¬ (legacy x ∧ audit x)"),
]


def check(file):
    return run(["lean", file], stdout=PIPE, stderr=STDOUT, text=True, timeout=90)


def main():
    src = FILE.read_text()
    assert "\nsorry" not in src and "axiom " not in src and "admit " not in src
    result = check(FILE)
    assert result.returncode == 0 and "warning:" not in result.stdout and "sorry" not in result.stdout, (
        result.stdout
    )
    assert result.stdout.count("axioms") == src.count("\ntheorem ") == src.count("#print axioms ")
    print(result.stdout.strip())
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / FILE.name
        for label, old, new in MUTATIONS:
            assert src.count(old) == 1, label
            p.write_text(src.replace(old, new))
            result = check(p)
            assert result.returncode != 0 and "error" in result.stdout, (label, result.stdout)
            assert "unexpected token" not in result.stdout and "unknown identifier" not in result.stdout, (
                result.stdout
            )
            print("Mutation refused:", label)


if __name__ == "__main__":
    main()
