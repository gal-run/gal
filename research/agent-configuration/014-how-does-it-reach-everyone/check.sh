#!/usr/bin/env bash
# Everything about this study that can be checked without a network or an agent.
set -euo pipefail
cd "$(dirname "$0")/study"
python3 -B test_count.py
python3 -B managed.py summary ../data/managed-20261223.json
python3 -B check_page.py
