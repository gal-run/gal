"""Check seven results, require no axioms and test the sensitivity of the proofs."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import sys
import tempfile

SOURCE = Path(__file__).with_name("Support.lean")
RESULT = SOURCE.parents[1]/"data"/"proofs-20261215.txt"
MUTATIONS = [
    ("Require introduced markers too", "∧ ¬ (edits i).add s", "∧ True"),
    ("Force all original identities to be visible", "need_original : Below (need r edits X) X",
     "need_original : Below X (need r edits X)"),
    ("Invert containment of the certificate", "↔ Below (need r edits X) Y", "↔ Below Y (need r edits X)"),
    ("Preserve the wrong starting layout", "preserves r edits X (need r edits X) ∧",
     "preserves r edits X (fun _ => False) ∧"),
    ("Weaken the contraction law", "→ r.visible (r.read A q) s", "→ r.visible (r.read B q) s"),
    ("Weaken current equality", "today : ∀ q, r.read X q = r.read Y q", "today : ∀ q, r.read X q = r.read X q"),
    ("Permit an arbitrary decoder", "decode (encode x) = source x", "decode (encode x) = decode (encode x)"),
    ("Allow a representative in an unrelated class", "encode (representative (encode a)) = encode a",
     "encode (representative (encode a)) = encode (representative (encode a))"),
    ("Remove label recoverability", "recover (assign x) = x", "recover (assign x) = recover (assign x)"),
]


def lean(path):
    return subprocess.run(["lean", str(path)], capture_output=True, text=True, timeout=60)


def run():
    assert __debug__
    version = subprocess.check_output(["lean", "--version"], text=True).strip()
    assert "version 4.36.0" in version
    code = SOURCE.read_text()
    assert not re.search(r"\b(sorry|admit|axiom|unsafe|native_decide|implemented_by|extern)\b", code)
    built = lean(SOURCE)
    assert built.returncode == 0 and not built.stderr, built.stdout
    names = re.findall(r"^theorem ([a-z_]+)\b", code, re.M)
    assert len(names) == len(set(names)) == 7
    assert built.stdout.splitlines() == [f"'Configuration.{n}' does not depend on any axioms" for n in names]
    def challenge(m):
        title, before, after = m
        assert code.count(before) == 1, title
        with tempfile.TemporaryDirectory() as scratch:
            file = Path(scratch)/SOURCE.name
            file.write_text(code.replace(before, after))
            result = lean(file)
            assert result.returncode != 0 and "error" in result.stdout, title
            assert not re.search(r"unknown (identifier|constant)|unexpected token|parser error|unexpected end",
                                 result.stdout, re.I), (title, result.stdout)
        return "Proof rejected after change — " + title
    with ThreadPoolExecutor(3) as pool:
        return version+"\n"+built.stdout+"\n".join(pool.map(challenge, MUTATIONS))+"\n"


if __name__ == "__main__":
    proof = run()
    if sys.argv[1:] == ["--create"]:
        with RESULT.open("x") as f:
            f.write(proof)
    assert proof == RESULT.read_text()
    print(proof, end="")
