#!/usr/bin/env bash
# Question 016: build the four small programs, make one file of each that runs without its language, and try to build them for five systems.
#
#   study/build.sh WORK       writes the programs to WORK and data/builds.json
#
# Needs Rust with rustup, Go, Node 24 and uv. Rust's parts for the other systems go into WORK/rustup, not into your own toolchain.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$1"; WORK="$(cd "$1" && pwd)"
RUST=1.95.0
export CARGO_TARGET_DIR="$WORK/cargo" npm_config_fund=false npm_config_audit=false npm_config_update_notifier=false

rust() {
  local main="$HERE/rust/Cargo.toml" t flags
  cargo build --release --locked -q --manifest-path "$main" && cp "$WORK/cargo/release/small" "$WORK/rust-small"
  export RUSTUP_HOME="$WORK/rustup" RUSTUP_TOOLCHAIN="$RUST"
  rustup toolchain install "$RUST" --profile minimal --no-self-update -t x86_64-unknown-linux-musl,aarch64-unknown-linux-musl,x86_64-apple-darwin,aarch64-apple-darwin,x86_64-pc-windows-gnu > "$WORK/rustup.log" 2>&1
  for t in x86_64-unknown-linux-musl aarch64-unknown-linux-musl x86_64-apple-darwin aarch64-apple-darwin x86_64-pc-windows-gnu; do
    # Rust's own linker, because a linker for another system is a tool from elsewhere. For macOS there is no option for Rust's own C library.
    flags="-Clinker=rust-lld"; [[ $t == *apple* ]] || flags+=" -Clink-self-contained=yes"
    CARGO_TARGET_DIR="$WORK/cargo-$t" RUSTFLAGS="$flags" cargo build --release --locked -q --target "$t" --manifest-path "$main" > "$WORK/rust-$t.log" 2>&1
    echo "Rust $t $?"
  done
}
go_() {
  local s
  (cd "$HERE/go" && go build -buildvcs=false -trimpath -ldflags="-s -w" -o "$WORK/go-small" .)
  for s in linux/amd64 linux/arm64 darwin/amd64 darwin/arm64 windows/amd64; do
    (cd "$HERE/go" && CGO_ENABLED=0 GOOS="${s%/*}" GOARCH="${s#*/}" go build -buildvcs=false -trimpath -ldflags="-s -w" -o "$WORK/go-${s/\//-}" .) > "$WORK/go-${s/\//-}.log" 2>&1
    echo "Go $s $?"
  done
}
python() {
  uv tool run --python 3.12 pyinstaller@6.16.0 --onefile --clean --name python-small --distpath "$WORK" --workpath "$WORK/pyinstaller" --specpath "$WORK/pyinstaller" "$HERE/python/small.py" > "$WORK/pyinstaller.log" 2>&1
  echo "Python this-system $?"
}
javascript() {
  mkdir -p "$WORK/sea" && cd "$WORK/sea" || return
  (cd "$HERE/javascript" && npm ci) > npm.log 2>&1
  npm install --prefix tools --no-save esbuild@0.25.10 postject@1.0.0-alpha.6 >> npm.log 2>&1
  tools/node_modules/.bin/esbuild "$HERE/javascript/small.mjs" --bundle --platform=node --format=cjs --outfile=small.cjs >> npm.log 2>&1
  echo '{ "main": "small.cjs", "output": "small.blob", "disableExperimentalSEAWarning": true, "useCodeCache": true }' > sea.json
  node --experimental-sea-config sea.json >> npm.log 2>&1
  cp "$(node -p process.execPath)" "$WORK/javascript-small" && chmod u+w "$WORK/javascript-small"
  tools/node_modules/.bin/postject "$WORK/javascript-small" NODE_SEA_BLOB small.blob --sentinel-fuse NODE_SEA_FUSE_fce680ab2cc467b6e072b8b5df1996b2 >> npm.log 2>&1
  echo "JavaScript this-system $?"
}

rust > "$WORK/built-rust" & go_ > "$WORK/built-go" & python > "$WORK/built-python" & (javascript) > "$WORK/built-javascript" & wait
cat "$WORK"/built-{rust,go,python,javascript} | python3 -c '
import json, sys
result = {}
for line in sys.stdin:
    language, system, code = line.split()
    result.setdefault(language, {})[system] = "built" if code == "0" else "not built"
print(json.dumps(result, indent=1))' | tee "$HERE/../data/builds.json"
