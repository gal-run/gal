#!/bin/bash
# No downloads or provider calls.
set -euo pipefail
cd "$(dirname "$0")"
case "$#:${1-}" in
    0:|1:--finite) ;;
    *) echo "usage: bash replay-configuration.sh [--finite]" >&2; exit 2 ;;
esac
for study in 008-behavioral-conformance 009-configuration-equivalence \
             010-configuration-effectiveness 011-configuration-evolution; do
    echo "$study"
    bash "$study/check.sh"
done
echo 012-minimal-configuration
bash 012-minimal-configuration/check.sh "$@"
