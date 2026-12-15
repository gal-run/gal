#!/bin/bash
# Offline replay. Every script uses the published measurements or its own synthetic controls.
set -euo pipefail
cd "$(dirname "$0")"
python3 -IB study/trends.py
python3 -IB study/readback.py
python3 -IB study/recount.py
python3 -IB study/weighting.py
python3 -IB study/test_history.py
