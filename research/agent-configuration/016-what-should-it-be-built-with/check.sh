#!/usr/bin/env bash
# Everything about this study that can be checked without the programs.
set -euo pipefail
python3 -B "$(dirname "$0")/study/check_page.py"
