#!/bin/bash
# Offline replay. Every script uses the published measurements or its own synthetic controls.
set -euo pipefail
cd "$(dirname "$0")"
python3 -IB study/reduce.py
python3 -IB study/test_readings.py
python3 -IB simulation/example.py --check
