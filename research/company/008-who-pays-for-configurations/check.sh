#!/bin/bash
# Recheck study 008: the counter on made-up projects and its deliberate breaks, the price result, and every number on the page and in the paper.
set -euo pipefail
cd "$(dirname "$0")/study"
python3 -B test_classify.py
python3 -B test_collect.py
python3 -B price.py --check > /dev/null
python3 -B check_text.py
