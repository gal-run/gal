#!/usr/bin/env bash
# Run the VM-side verification as three CONCURRENT streams (they share no state), then merge the verdicts once.
# Prerequisite: `python3 verification/provision.py install` done and its printed environment exported (IC_LAKE, IC_PYTHON, IC_OTS,
# IC_CLASS_TARBALL, IC_PLANCK_PACKAGES, IC_DATA_ROOT). Wall time is the longest stream, not the sum.
#   A: Lean   lake update -> Mathlib cache -> lake build -> proof + control claims (Comparator, then --paranoid)
#   B: CLASS  build from the pinned source -> Boltzmann cross-check -> Planck evaluate -> Planck profile points
#   C: replays on real inputs (evals, inputs, fixtures, second implementation, theorem link, Euclid, scorecards, CC numerics, tamper)
# Exit: 1 if any stream or the merged report has a fail/error/stale, 2 if nothing failed but something is only
# unreproduced/pending/not-run, 0 only for a complete expected result. Each stream writes its OWN output
# directory; verdicts are merged once, after all streams finish, so no verdict can be replaced mid-run.
set -uo pipefail
V="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="${IC_OUT:-$V/results}"
mkdir -p "$OUT/streams" "$OUT/A" "$OUT/B" "$OUT/C"
CLI=(node "$V/bin/claims.mjs")
"${CLI[@]}" validate || { echo "canonical files do not validate: refusing to run"; exit 1; }
: "${IC_LAKE:?run provision.py env first}" "${IC_PYTHON:?}" "${IC_DATA_ROOT:?}"
LEANDIR="$V/lean"

# worst of two claims-CLI exits: 1 (fail/error) beats 2 (soft) beats 0; any other non-zero is a failure.
worst() { if [ "$1" = 1 ] || [ "$2" = 1 ]; then echo 1; elif [ "$1" != 0 ] && [ "$1" != 2 ]; then echo 1; elif [ "$2" != 0 ] && [ "$2" != 2 ]; then echo 1; elif [ "$1" = 2 ] || [ "$2" = 2 ]; then echo 2; else echo 0; fi; }

( # stream A: an early failure stays failed even if a later control passes
  cd "$LEANDIR" || exit 1
  if "$IC_LAKE" update && "$IC_LAKE" exe cache get && "$IC_LAKE" build; then
    acc=0
    "${CLI[@]}" run --out "$OUT/A" --continue --group background; acc=$(worst "$acc" $?)
    "${CLI[@]}" run --out "$OUT/A" --continue --group cc; acc=$(worst "$acc" $?)
    "${CLI[@]}" run --out "$OUT/A" --continue --claim N-SIGN-FLIP-EFF --claim N-SIGN-FLIP-EFF-CONTROL --claim N-HISTORICAL-WA --claim N-HISTORICAL-WA-CONTROL \
      --claim N-SORRY --claim N-AXIOM --claim N-DEFINITION-SWAP; acc=$(worst "$acc" $?)
    exit "$acc"
  else
    echo "lake update / cache / build failed: no Lean claim was run (they stay not-run in the report)"; exit 1
  fi
) > "$OUT/streams/A-lean.log" 2>&1 &
PA=$!

( # stream B
  "${CLI[@]}" run --out "$OUT/B" --continue --claim D-CLASS-HYREC --claim D-PLANCK-EVALUATE --claim D-PLANCK-PROFILE
) > "$OUT/streams/B-class-planck.log" 2>&1 &
PB=$!

( # stream C
  "${CLI[@]}" run --out "$OUT/C" --continue --claim D-EVAL-MAIN --claim D-EVAL-DR1-DR2 --claim D-EVAL-EXACT --claim D-INPUTS-PINNED --claim D-FIXTURES-REGEN \
    --claim D-SECOND-IMPL --claim D-THEOREM-DATA-LINK --claim D-EUCLID-STAMP --claim D-SCORECARD-SIX --claim D-CC-SENSITIVITY --claim D-CC-OBSERVABLE \
    --claim N-MISSING-INPUT --claim N-CHANGED-INPUT --claim N-CHANGED-CLAIM
) > "$OUT/streams/C-replays.log" 2>&1 &
PC=$!

wait $PA; ra=$?; wait $PB; rb=$?; wait $PC; rc=$?
# Merge once: streams are finished, so nothing can replace a verdict while it is being read.
mkdir -p "$OUT/claims" "$OUT/specs" "$OUT/adapter-out"
for s in A B C; do
  for d in claims specs adapter-out; do
    [ -d "$OUT/$s/$d" ] && cp -n "$OUT/$s/$d"/* "$OUT/$d/" 2>/dev/null || true
  done
done
"${CLI[@]}" report --out "$OUT"; rr=$?
agg=$(worst "$(worst "$ra" "$rb")" "$(worst "$rc" "$rr")")
echo "streams exit: A=$ra B=$rb C=$rc report=$rr aggregate=$agg (0 pass, 1 fail/error, 2 only unreproduced/pending/not-run); verdicts: $OUT/VERDICTS.md"
exit "$agg"
