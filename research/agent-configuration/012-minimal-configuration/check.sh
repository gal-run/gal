#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
case "$#:${1-}" in
    0:|1:--finite) ;;
    *) echo "usage: bash check.sh [--finite]" >&2; exit 2 ;;
esac
python3 -IB study/minimum.py
python3 -IB study/verify.py
python3 -IB study/counterexamples.py
python3 -IB study/test_minimum.py
if [ "$#" -eq 0 ]; then python3 -IB formal/check.py; fi
