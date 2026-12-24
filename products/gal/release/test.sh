#!/bin/sh
# Tries install.sh on what build.sh made: sh test.sh out
set -eu
from=$(cd "${1:-out}" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fails() { echo "test.sh: $1" >&2; exit 1; }
install() { GAL_FROM="file://$1" GAL_DIR="$work/bin" sh "$here/install.sh" 2>&1; }

# A file that isn't the one from the build, or none, changes nothing.
mkdir -p "$work/changed" "$work/bin" "$work/empty"
printf '#!/bin/sh\necho older\n' >"$work/bin/gal" && chmod 755 "$work/bin/gal"
for f in "$from"/gal-*.tar.gz; do { cat "$f"; echo x; } >"$work/changed/$(basename "$f")"; done
install "$work/changed" >"$work/said" && fails "it took a file that was changed"
grep -q "nothing was installed" "$work/said" || fails "it didn't say why: $(cat "$work/said")"
install "$work/empty" >/dev/null && fails "it went on without a file"
[ "$("$work/bin/gal")" = older ] || fails "the older gal is gone"

# Another system is told what to do.
mkdir "$work/other" && printf '#!/bin/sh\necho Plan9\n' >"$work/other/uname" && chmod 755 "$work/other/uname"
(PATH="$work/other:$PATH"; install "$from") >"$work/said" && fails "it installed something on a system without a program"
grep -q "Build it: https://" "$work/said" || fails "it didn't say what to do"

# The right one takes the place of the older one, and nothing else stays behind.
install "$from" >"$work/said" || fails "$(cat "$work/said")"
[ "$(head -n 1 "$work/said")" = "gal $(sed -n 's/^version=//p' "$here/install.sh")" ] || fails "it says: $(cat "$work/said")"
[ "$(ls -A "$work/bin")" = gal ] || fails "something was left behind: $(ls -A "$work/bin")"
grep -q "Add $work/bin to your PATH" "$work/said" || fails "it didn't say how to start it"
echo "install.sh works on $(uname -s) $(uname -m)"
