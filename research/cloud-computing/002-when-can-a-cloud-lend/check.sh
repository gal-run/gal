#!/bin/sh
# No cloud connection, tool installation or writes to the source tree.
set -eu
cd "$(dirname "$0")"
printf '%s  PROTOCOL.md\n' 'fdcf56db6f95bf1162ce8467a186a11d1882cddfe3bb6b8d91c8b5ada0abd765' | sha256sum -c -
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean -DwarningAsError=true Lending.lean > "$tmp/checked"
grep 'axioms' "$tmp/checked"
python3 -IB experiment.py "$tmp/checked"
python3 -IB test_lending.py
cp test_lending.py "$tmp/"
sed 's/x + g\*h/x + g*max(0,h-1)/' experiment.py > "$tmp/experiment.py"
if python3 -IB "$tmp/test_lending.py" Limits.test_delayed_return > "$tmp/delay" 2>&1
then exit 1
fi
grep 'loan exceeds the safe amount' "$tmp/delay" | grep 'AssertionError:'
sed 's/if mask == "AB" else 0/if mask in ("AB","A") else 0/' experiment.py > "$tmp/experiment.py"
if python3 -IB "$tmp/test_lending.py" Limits.test_eligibility > "$tmp/loc" 2>&1
then exit 1
fi
grep ' : counted ineligible capacity$' "$tmp/loc"
echo "Both unsafe changes were rejected."
