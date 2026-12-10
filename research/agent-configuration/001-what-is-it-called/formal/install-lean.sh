#!/bin/sh
# Installs the pinned Lean 4 release for Linux x86_64 (no elan, no Mathlib): about 608 MB to download, 3.1 GB
# unpacked.
# Usage: sh install-lean.sh [DEST]; DEST defaults to $HOME/.local/opt/lean-4.36.0.
# Prints the bin directory to add to PATH.
# The SHA-256 is the digest GitHub records for the release asset: it catches a corrupted or swapped download, not a
# release that was itself compromised. Needs curl, zstd, tar and sha256sum.
set -eu
VERSION=4.36.0
SHA256=2b7ab1ed8b92d2e6abfaf41344823b510064dbc9c0260cac73eb496ab2dea6eb
URL="https://github.com/leanprover/lean4/releases/download/v$VERSION/lean-$VERSION-linux.tar.zst"
DEST="${1:-$HOME/.local/opt/lean-$VERSION}"
[ "$(uname -s)-$(uname -m)" = Linux-x86_64 ] || { echo "this script pins the Linux x86_64 build only" >&2; exit 2; }
for tool in curl zstd tar sha256sum; do
  command -v "$tool" >/dev/null || { echo "missing: $tool" >&2; exit 2; }
done
if [ -e "$DEST" ]; then
  # An earlier run moved a complete, checked tree here in one step; accept it only if it is this version.
  "$DEST/bin/lean" --version 2>/dev/null | grep -q "version $VERSION," \
    || { echo "$DEST exists and is not Lean $VERSION; remove it or pass another DEST" >&2; exit 2; }
  echo "$DEST/bin"; exit 0
fi
mkdir -p "$(dirname "$DEST")"
WORK="$(mktemp -d "$(dirname "$DEST")/.lean-install.XXXXXX")"; trap 'rm -rf "$WORK"' EXIT
curl -fL --proto '=https' --retry 3 -o "$WORK/lean.tar.zst" "$URL"
echo "$SHA256  $WORK/lean.tar.zst" | sha256sum -c - >&2
mkdir "$WORK/tree"
zstd -dc "$WORK/lean.tar.zst" | tar -x -C "$WORK/tree" --strip-components=1 --no-same-owner
"$WORK/tree/bin/lean" --version >&2
mv "$WORK/tree" "$DEST"
echo "$DEST/bin"
