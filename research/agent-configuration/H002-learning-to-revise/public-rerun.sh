#!/bin/bash
# Optional reconstruction, including actual upstream project tests and public archived starts.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
if [ "$#" -ne 2 ] || [ "$1" != "--run-upstream" ]; then
    echo "usage: bash public-rerun.sh --run-upstream EMPTY_DIRECTORY" >&2
    exit 2
fi
mkdir -p -- "$2"
root=$(realpath -- "$2")
test -z "$(find "$root" -mindepth 1 -maxdepth 1 -print -quit)"
test -x /usr/bin/bwrap
test "$(uname -m)" = x86_64
test "$(uname -s)" = Linux
cache="$root/cache"
mkdir "$cache"
workers=${H002_WORKERS:-4}
uv venv --python /usr/bin/python3 "$root/readers"
uv pip install --python "$root/readers/bin/python" --only-binary=:all: duckdb==2.0.1
"$root/readers/bin/python" -I -B study/source.py prepare "$cache"
uv python install 3.10.22 --no-bin
runtime=$(dirname "$(dirname "$(realpath "$(uv python find 3.10.22)")")")
test -x "$runtime/bin/python3.10"
uv pip install --python "$runtime/bin/python3.10" --target "$cache/libs" --only-binary=:all: \
    --require-hashes -r study/dependencies.txt
python3 -I -B study/rebuild.py sources "$cache" "$workers"
python3 -I -B study/qualify.py "$cache" "$runtime" "$root/screen" 0 147 "$workers"
python3 -I -B study/controls.py "$cache" "$runtime" "$root/screen" 0 93 "$workers"
python3 -I -B study/rebuild.py verify "$cache" "$root/screen"
python3 -I -B study/broader.py "$cache" "$runtime" "$root/public" "$root/extra" screen 0 36 "$workers"
python3 -I -B study/broader.py finish "$root/extra" screen 20261214
for source in s37 s4; do
    python3 -I -B study/retest.py batch "$cache" "$runtime" "$root/public" "$root/retest" \
        transfer "$source" 0 36 "$workers"
done
python3 -I -B study/retest.py public "$root/retest"
echo 'Verified the input frame and archived first proposals from upstream sources.'
