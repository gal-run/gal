#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -I -B test_prepare.py
python3 -I -B faults.py
