"""Require each isolated defect to fail one named assertion, never an import or setup."""
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
source = (root/"prepare.py").read_text()
for test, before, after, reason in [
    ("Rules.test_held", "held is False and", "True and", "True is not false"),
    ("Rules.test_lag", "if authority and mirror:", "if authority:", "'exact' != 'pending'"),
    ("Project.test_move", "stable = encode(read()) == encode(f)", "stable = True", "Stop not raised"),
    ("Project.test_base_race", "stable = encode(read()) == encode(f)", "stable = True", "Stop not raised"),
    ("Project.test_corrupt", 'digest((path/(r["name"]+".log")).read_bytes()) == r["log"]',
     "True", "Stop not raised"),
    ("Project.test_edit", "return (git(work,", "return True or (git(work,", "Stop not raised"),
    ("Project.test_reuse", 'require(action != "busy",', "require(True,", "Stop not raised"),
]:
    assert source.count(before)==1
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp,"prepare.py").write_text(source.replace(before,after))
        Path(tmp,"test_prepare.py").write_bytes((root/"test_prepare.py").read_bytes())
        result=subprocess.run([sys.executable,"-IB","test_prepare.py",test], cwd=tmp,
                              text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if result.returncode!=1 or "FAILED (failures=1)" not in result.stdout or reason not in result.stdout:
            raise RuntimeError(result.stdout)
        print(test,reason)
