#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sha256sum --quiet -c 002-one-conversation/reservation-plan.sha256
python3 -IB - <<'PY'
from pathlib import Path
import sys
import subprocess
import tempfile
folder = Path('002-one-conversation')
spec = subprocess.run(['lean','-DwarningAsError=true',folder/'Reservation.lean'],
                      capture_output=True, check=True).stdout
print(spec.decode().partition('case ')[0],end='')
script = folder/'check_reservations.py'
cmd = [sys.executable,'-IB',script]
measured = subprocess.run(cmd,input=spec,capture_output=True,check=True).stdout
if measured != (folder/'data/removals-2027-01-01.json').read_bytes():
    raise RuntimeError('count mismatch')
print(measured.decode())
# Remove the test of capacity after the answer in a disposable copy.
with tempfile.TemporaryDirectory() as temp:
    import shutil
    copy = Path(temp)/folder
    copy.mkdir()
    for name in ['team.py','coordination.py']:
        shutil.copyfile(name,copy.parent/name)
    shutil.copyfile(folder/'study.py',copy/'study.py')
    broken = copy/script.name
    broken.write_text(script.read_text().replace('u + v - total, v - tail','u + v - total'))
    vector = b'case 3 4 2 2 4 0 1 1\n'
    if vector not in spec.splitlines(keepends=True):
        raise RuntimeError('Lean example missing')
    bad = subprocess.run([*cmd[:2],broken],input=vector,capture_output=True)
    if bad.returncode != 1 or b'assert prediction(*fields) == more' not in bad.stderr or b'AssertionError' not in bad.stderr:
        raise RuntimeError('a rule using total capacity alone was not rejected as expected')
    print('The check rejected the total-only rule on the late removal in the opening example.')
PY
