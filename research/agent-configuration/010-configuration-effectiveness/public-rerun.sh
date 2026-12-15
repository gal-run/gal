#!/bin/bash
# Rebuild project inputs and controls without invoking either model client.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
if [ "$#" != 2 ] || [ "$1" != "--run-upstream" ]; then
  echo "usage: bash public-rerun.sh --run-upstream EMPTY_DIRECTORY" >&2
  exit 2
fi
mkdir -p -- "$2"
dst=$(realpath -- "$2")
test -z "$(find "$dst" -mindepth 1 -maxdepth 1 -print -quit)"
test -x /usr/bin/bwrap
test "$(uname -m)" = x86_64
test "$(uname -s)" = Linux
workers=${CONFIGURATION_WORKERS:-4}
cache="$dst/cache"
mkdir "$cache"
export UV_PYTHON_INSTALL_DIR="$dst/python"
h=../H002-learning-to-revise/study
uv venv --no-config --python /usr/bin/python3 "$dst/reader"
uv pip install --no-config --python "$dst/reader/bin/python" --only-binary=:all: duckdb==2.0.1
"$dst/reader/bin/python" -IB "$h/source.py" prepare "$cache"
uv python install 3.10.22 --no-bin --no-config
runtime=$(dirname "$(dirname "$(realpath "$(uv python find --managed-python --no-config 3.10.22)")")")
test -x "$runtime/bin/python3.10"
uv pip install --no-config --python "$runtime/bin/python3.10" --target "$cache/libs" \
    --only-binary=:all: --require-hashes -r "$h/dependencies.txt"
python3 -IB study/upstream.py build "$cache" "$workers"
python3 -IB study/evaluate.py controls "$cache" "$runtime" "$dst/unused" "$dst/controls" --workers "$workers"
python3 -IB study/upstream.py check "$dst/controls"
