#!/bin/bash
# Offline replay. Every script uses the published measurements or its own synthetic controls.
set -euo pipefail
cd "$(dirname "$0")"
python3 -IB study/equivalence.py
python3 -IB study/sensitivity.py
python3 -IB study/recount.py
python3 -IB study/physical.py
python3 -IB study/test_transfer.py
