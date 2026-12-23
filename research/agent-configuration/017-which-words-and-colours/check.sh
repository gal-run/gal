#!/usr/bin/env bash
# The names, the colours of the product as it is now, the page, and the proof.
set -euo pipefail
cd "$(dirname "$0")"
python3 -B study/names.py
python3 -B study/colours.py
python3 -B study/check_page.py
if command -v lean > /dev/null; then (cd formal && lean Slips.lean && ! grep -n sorry Slips.lean); else echo "Lean isn't installed: the proof was not checked"; fi
