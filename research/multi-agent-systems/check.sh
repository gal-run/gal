#!/bin/sh
set -eu
cd "$(dirname "$0")"
proof=$(mktemp)
trap 'rm -f "$proof"' EXIT
lean -DwarningAsError=true formal/Admission.lean > "$proof"
grep '^.Admission\.' "$proof"
python3 -IB test_coordination.py < "$proof"
sh 001-who-decides/check.sh
lean -DwarningAsError=true formal/Team.lean > "$proof"
grep '^.Team\.' "$proof"
python3 -IB test_team.py < "$proof"
python3 -IB 002-one-conversation/study.py > "$proof"
cmp "$proof" 002-one-conversation/data/2027-01-01.csv
lean -DwarningAsError=true formal/TeamSettings.lean > "$proof"
grep '^.TeamSettings\.' "$proof"
python3 -IB test_worker_limits.py < "$proof"
lean -DwarningAsError=true formal/Wave.lean > "$proof"
grep '^.Wave\.' "$proof"
python3 -IB test_wave.py < "$proof"
