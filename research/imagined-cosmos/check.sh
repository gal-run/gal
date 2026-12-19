#!/usr/bin/env bash
# Re-run what this release can check on its own: download the third-party files and verify their SHA-256, restore the
# OpenTimestamps proofs from base64, verify the DESI and Union3 fixtures against their pinned upstream digests, check the
# canonical claim files, then run the test suite, the eval harness, lint and the build.
# Needs Node >= 22, npm, python3 >= 3.10 and network access for the downloads. See README, "Reproduce".
set -euo pipefail
cd "$(dirname "$0")"
python3 -I scripts/fetch_third_party.py
# The OpenTimestamps proofs are stored as base64 text; restore the exact binary files next to them (see REDACTIONS.md).
find . -path ./node_modules -prune -o -name '*.ots*.base64' -print | while read -r proof; do
  base64 -d "$proof" > "${proof%.base64}"
done
npm ci --ignore-scripts --no-audit --no-fund
npm run -s verify:desi
npm run -s verify:union3
node verification/bin/claims.mjs validate
npm test
npm run -s eval
npm run -s lint
npm run -s build
echo "check.sh: all checks passed"
