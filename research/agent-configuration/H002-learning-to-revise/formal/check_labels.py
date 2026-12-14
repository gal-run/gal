"""Independent proof file for the exploratory, label sensitivity bounds."""
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
OUTPUT=HERE.parent/"data/label-proofs-20261214.txt"
FAULTS=(
    ("Minimize the binary label extremum","decide (0 ≤ w i)","decide (w i < 0)"),
    ("Charge only half the change","= -2 * signed","= -1 * signed"),
    ("Add the threshold cost instead of subtracting it"," - t * count xs p"," + t * count xs p"),
    ("Reverse the candidate budget","(other : count xs q ≤ b)","(other : count xs q ≥ b)"),
    ("Allow strict slack with positive price","(tight : count xs p = b ∨ t = 0)","(tight : count xs p ≤ b ∨ t = 0)"),
    ("Select only below the cutoff","true → t ≤ d i","true → d i ≤ t"),
    ("Allow an unselected gain above the cutoff","false → d i ≤ t","false → t ≤ d i"),
)


def check():
    original=(HERE/"Labels.lean").read_text()
    assert not re.search(r"\b(sorry|axiom|admit|unsafe)\b",original)
    with tempfile.TemporaryDirectory() as tmp:
        obj=Path(tmp)/"Choice.olean"
        subprocess.run(["lean","-o",str(obj),"Choice.lean"],cwd=HERE,check=True,capture_output=True,timeout=45)
        path=Path(tmp)/"Labels.lean"
        def run(text):
            path.write_text(text)
            return subprocess.run(["lean",path.name],cwd=tmp,env={**os.environ,"LEAN_PATH":tmp},
                                  timeout=45,capture_output=True,text=True)
        ok=run(original)
        assert ok.returncode==0 and not ok.stderr and "warning" not in ok.stdout and "sorry" not in ok.stdout
        assert ok.stdout.count("axioms")==4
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
