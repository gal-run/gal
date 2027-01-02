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

# Until the files of a new version are public, the one before it is installed, and only the right one.
before=$(sed -n 's/^before=//p' "$here/install.sh")
mkdir "$work/early" "$work/old"
printf '#!/bin/sh\necho "gal %s"\n' "$before" >"$work/old/gal" && chmod 755 "$work/old/gal"
tar -czf "$work/old.tar.gz" -C "$work/old" gal
cat >"$work/early/curl" <<EOF
#!/bin/sh
case \$4 in https://github.com/gal-run/gal/releases/download/v$before/gal-*.tar.gz) cp "$work/old.tar.gz" "\$3" ;; *) exit 22 ;; esac
EOF
chmod 755 "$work/early/curl"
early() { PATH="$work/early:$PATH" GAL_DIR="$work/bin" sh "$1" 2>&1; }
early "$here/install.sh" >/dev/null && fails "it took another file for the version before"
[ "$("$work/bin/gal")" = older ] || fails "the older gal is gone"
if command -v sha256sum >/dev/null; then sum=$(sha256sum "$work/old.tar.gz"); else sum=$(shasum -a 256 "$work/old.tar.gz"); fi
sed "s/ older=[0-9a-f]*/ older=${sum%% *}/" "$here/install.sh" >"$work/install.sh"
early "$work/install.sh" >"$work/said" || fails "it didn't take the version before: $(cat "$work/said")"
grep -qx "gal $before" "$work/said" && grep -q "aren't there yet" "$work/said" || fails "it says: $(cat "$work/said")"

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
