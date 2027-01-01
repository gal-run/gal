#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -IBS compare.py
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/replay"
cp -r data "$tmp/replay/"
for x in window-audit 002-when-can-a-cloud-lend 003-when-can-work-start 004-when-can-a-scheduler-act-alone
do
    mkdir "$tmp/$x"
    cp "../$x/"*.py "$tmp/$x/"
done
cp ../study.py "$tmp/"
sed 's/if not key or key in seen:/if not key:/' compare.py > "$tmp/replay/compare.py"
if python3 -IBS "$tmp/replay/compare.py" Replay.test_duplicate > "$tmp/duplicate" 2>&1
then exit 1
fi
grep 'AssertionError: ValueError not raised' "$tmp/duplicate"
