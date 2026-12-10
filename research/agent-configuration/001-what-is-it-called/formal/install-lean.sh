#!/bin/sh
# Installs the pinned Lean 4 release (no elan, no Mathlib) and checks it against the release's SHA-256.
# Usage: sh install-lean.sh [DEST]; DEST defaults to $HOME/.local/opt/lean-4.36.0.
# Prints the bin directory to add to PATH.
set -eu
VERSION=4.36.0
# The GitHub release's digest of lean-4.36.0-linux.tar.zst:
SHA256=2b7ab1ed8b92d2e6abfaf41344823b510064dbc9c0260cac73eb496ab2dea6eb
URL="https://github.com/leanprover/lean4/releases/download/v$VERSION/lean-$VERSION-linux.tar.zst"
DEST="${1:-$HOME/.local/opt/lean-$VERSION}"
[ "$(uname -s)-$(uname -m)" = Linux-x86_64 ] || { echo "this script pins the Linux x86_64 build only" >&2; exit 2; }
if [ -x "$DEST/bin/lake" ]; then echo "$DEST/bin"; exit 0; fi
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
curl -fL --proto '=https' --retry 3 -o "$WORK/lean.tar.zst" "$URL"
echo "$SHA256  $WORK/lean.tar.zst" | sha256sum -c - >&2
mkdir -p "$DEST"
zstd -dc "$WORK/lean.tar.zst" | tar -x -C "$DEST" --strip-components=1 --no-same-owner
"$DEST/bin/lean" --version >&2
echo "$DEST/bin"
