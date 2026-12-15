#!/bin/bash
# Offline replay. Every script uses the published measurements or its own synthetic controls.
set -euo pipefail
cd "$(dirname "$0")"
python3 -IB study/analyze.py
python3 -IB study/recount.py
python3 -IB study/robustness.py
python3 -IB study/transitions.py
python3 -IB study/bounds.py
python3 -IB study/receiver.py
python3 -IB study/reconstructed.py
python3 -IB study/test_effects.py
