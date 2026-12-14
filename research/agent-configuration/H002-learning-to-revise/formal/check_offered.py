"""Independent proof file for the exploratory, offer-specific criterion."""
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
OUTPUT=HERE.parent/"data/offered-proofs-20261214.txt"
FAULTS=(
    ("Replace matching parent with different profile","copy m = p m","copy m ≠ p m"),
    ("Choose a minimizing child","score r ≤ assess ms score q","score r ≥ assess ms score q"),
    ("Permit merely dominated children to count as winners","score m (q m) = score m (p m)",
     "score m (q m) ≤ score m (p m)"),
    ("Insist on strict adoption","p s ms) ≤ value (trajectory","p s ms) < value (trajectory"),
)


def check():
    original=(HERE/"Offered.lean").read_text()
    assert not re.search(r"\b(sorry|axiom|admit|unsafe)\b",original)
    with tempfile.TemporaryDirectory() as tmp:
        obj=Path(tmp)/"Choice.olean"
        subprocess.run(["lean","-o",str(obj),"Choice.lean"],cwd=HERE,check=True,capture_output=True,timeout=45)
        path=Path(tmp)/"Offered.lean"
        def run(text):
            path.write_text(text)
            return subprocess.run(["lean",path.name],cwd=tmp,env={**os.environ,"LEAN_PATH":tmp},
                                  timeout=45,capture_output=True,text=True)
        ok=run(original)
        assert ok.returncode==0 and not ok.stderr and "warning" not in ok.stdout and "sorry" not in ok.stdout
        assert ok.stdout.count("axioms")==2
        logs=[ok.stdout.strip()]
        for message,a,b in FAULTS:
            assert original.count(a)==1
            bad=run(original.replace(a,b))
            assert bad.returncode and "error" in bad.stdout,message
            assert not any(x in bad.stdout for x in ("unexpected token","unknown identifier","unknownIdentifier"))
            logs.append("Rejected change — "+message)
    return "\n".join(logs)+"\n"


if __name__=="__main__":
    result=check()
    if sys.argv[1:]==["--create"]:
        with OUTPUT.open("x") as f:
            f.write(result)
    assert result==OUTPUT.read_text()
    print(result,end="")
