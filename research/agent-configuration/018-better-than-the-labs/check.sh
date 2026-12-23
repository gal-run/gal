#!/usr/bin/env bash
# Repeats the counting of study 018. Needs python3 only.
set -euo pipefail
cd "$(dirname "$0")"
python3 -B study/count.py
