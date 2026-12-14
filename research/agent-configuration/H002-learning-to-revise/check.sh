#!/bin/bash
# Replay public receipts and the search without local projects, network access or an agent client.
set -euo pipefail
cd "$(dirname "$0")"
workers=${H002_WORKERS:-4}
python3 -I -B study/test_protocol.py
python3 -I -B study/test_search.py
python3 -I -B study/test_readout.py
python3 -I -B study/test_draws.py
python3 -I -B study/test_format.py
python3 -I -B study/test_recombine.py
python3 -I -B study/test_reduction.py
python3 -I -B study/representation.py verify
python3 -I -B study/format_score.py
python3 -I -B study/check_presentation.py
python3 -I -B study/frame.py > /dev/null
python3 -I -B study/order.py
python3 -I -B study/sequence.py
python3 -I -B study/freeze.py "$workers"
python3 -I -B study/generations.py "$workers"
python3 -I -B study/render_locks.py
python3 -I -B study/identity.py
python3 -I -B study/report.py
python3 -I -B study/generations.py score
python3 -I -B study/support.py
python3 -I -B study/opportunity.py
python3 -I -B study/retest.py verify
python3 -I -B study/memory.py plan
python3 -I -B study/memory.py score "$workers"
python3 -I -B study/recount.py
python3 -I -B study/draws.py
python3 -I -B study/verify_cost.py
python3 -I -B study/recombine.py
python3 -I -B study/reduction.py
python3 -I -B study/sensitivity.py
python3 -I -B study/case_replay.py
python3 -I -B study/wider_retest.py
python3 -I -B study/summary.py
python3 -I -B formal/check.py
python3 -I -B formal/check_offered.py
python3 -I -B formal/check_labels.py
echo 'H002 M27–M39 receipt, optimization, inference and formal checks passed.'
