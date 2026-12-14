"""Lean 4.36.0 positive checks and targeted negative tests on independent propositions."""

from pathlib import Path
from subprocess import run, PIPE, STDOUT
from tempfile import TemporaryDirectory

FILE = Path(__file__).with_name("Improvement.lean")
MUTATIONS = [
    ("accept degradations", "if train s ≤ train (propose s)", "if train s ≥ train (propose s)"),
    (
        "require strict ascent",
        "train s ≤ train (run train propose s n)",
        "train s < train (run train propose s n)",
    ),
    (
        "ignore training ties",
        "(∀ a b, train a ≤ train b → test a ≤ test b)",
        "(∀ a b, train a < train b → test a ≤ test b)",
    ),
    ("infer agreement without a tie", "(tie : train a = train b)", "(tie : train a ≤ train b)"),
    ("make test identical to training", "fun b => if b then 0 else 1", "fun b => if b then 1 else 0"),
    ("reverse soundness", "∀ x, gate x → valid x", "∀ x, valid x → gate x"),
    ("count ties as increases", "v k < v (k + 1)", "v k ≤ v (k + 1)"),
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
