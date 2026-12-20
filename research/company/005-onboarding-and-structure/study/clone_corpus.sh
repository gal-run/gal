#!/usr/bin/env bash
# Clone the corpus of study 005, read-only, history without file contents.
#   bash study/clone_corpus.sh OUT_DIR
# `--filter=tree:0` keeps every commit and fetches trees and blobs only when something asks for them (the pinned commit's file list, a few
# named files). Three clones at a time; each is cut off after 90 minutes; nothing is cloned if the volume has less than 40 GiB free.
set -u
OUT=${1:?OUT_DIR}; HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT/logs"
python3 -I - "$HERE/../corpus.json" > "$OUT/list.txt" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
for stratum in d["strata"].values():
    for name, url in stratum.items():
        print(name, url)
PY
clone() {
  name=$1; url=$2
  [ -d "$OUT/$name.git" ] && { echo "have $name"; return; }
  free=$(df -BG --output=avail "$OUT" | tail -1 | tr -dc 0-9)
  [ "${free:-0}" -ge 40 ] || { echo "STOP $name: $free GiB free"; return; }
  if timeout 5400 git clone --bare --filter=tree:0 -q "$url" "$OUT/$name.git" > "$OUT/logs/$name.log" 2>&1; then echo "ok $name"; else echo "FAIL $name"; fi
}
export -f clone; export OUT
grep -v '^linux ' "$OUT/list.txt" | xargs -P 3 -L 1 bash -c 'clone "$0" "$1"'
echo "done"
