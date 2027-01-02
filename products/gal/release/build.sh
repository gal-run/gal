#!/usr/bin/env bash
# Builds the gal command for Linux and for a Mac, and writes the sum of each file into install.sh.
# Runs on Linux (x86_64), and needs rustup, python3 and curl. The same code gives the same files, so that anyone can check what we hand out.
# usage: build.sh [folder for the files]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out=$(mkdir -p "${1:-$here/out}" && cd "${1:-$here/out}" && pwd)
tools=${GAL_RELEASE_CACHE:-$HOME/.cache/gal-release-tools}
rust=1.88.0
zig=zig-x86_64-linux-0.17.1
zig_sum=3581863e3cbcfd0fce0efc682ce7e9e93da96668a977791d356a26d2a7e9b17a
version=$(sed -n 's/^version = "\(.*\)"/\1/p' "$here/../cli/Cargo.toml" | head -1)
# What Rust calls a system, and what zig calls it.
systems=(x86_64-unknown-linux-musl:x86_64-linux-musl aarch64-unknown-linux-musl:aarch64-linux-musl
  x86_64-apple-darwin:x86_64-macos.11.0 aarch64-apple-darwin:aarch64-macos.11.0)

# zig is the C compiler and the linker for all four.
if [ ! -x "$tools/$zig/zig" ]; then
  mkdir -p "$tools"
  curl -fsSL -o "$tools/$zig.tar.xz" "https://ziglang.org/download/0.17.1/$zig.tar.xz"
  echo "$zig_sum  $tools/$zig.tar.xz" | sha256sum -c --quiet
  tar -xJf "$tools/$zig.tar.xz" -C "$tools"
fi
rustup toolchain install "$rust" --profile minimal --no-self-update >/dev/null 2>&1
rustup target add --toolchain "$rust" "${systems[@]%%:*}" >/dev/null 2>&1

build() {
  local system=${1%%:*} zig_system=${1#*:} work name upper
  name=${system//-/_} upper=$(tr a-z A-Z <<<"${system//-/_}") work=$tools/build/$system
  mkdir -p "$work"
  # Rust names some libraries that zig brings itself, or that nothing here uses.
  cat >"$work/cc" <<EOF
#!/bin/sh
for a in "\$@"; do shift; case "\$a" in --target=*|-lgcc_eh|-lgcc|-l:libpthread.a|-liconv|-Wl,-O1) ;; *) set -- "\$@" "\$a";; esac; done
exec "$tools/$zig/zig" cc -target $zig_system "\$@"
EOF
  printf '#!/bin/sh\nexec "%s" ar "$@"\n' "$tools/$zig/zig" >"$work/ar"
  chmod +x "$work/cc" "$work/ar"
  # For Linux, zig also brings the C library and what starts a program, so Rust must not add its own.
  local own=; case $system in *musl) own="-C link-self-contained=no" ;; esac
  # Where it was built isn't in the program.
  (cd "$here/../cli" && env "CC_$name=$work/cc" "AR_$name=$work/ar" "CFLAGS_$name=-ffile-prefix-map=$HOME=/home" "CARGO_TARGET_${upper}_LINKER=$work/cc" \
    RUSTFLAGS="--remap-path-prefix=$HOME=/home --remap-path-prefix=$(cd "$here/.." && pwd)=/gal -C strip=symbols $own" ZIG_GLOBAL_CACHE_DIR="$work/zig" CARGO_TARGET_DIR="$work" \
    cargo "+$rust" build --release --locked --target "$system" >"$work/log" 2>&1) || { tail -30 "$work/log" >&2; return 1; }
  mkdir -p "$work/pack"
  cp "$work/$system/release/gal" "$here/../../../LICENSE" "$out/THIRD-PARTY.txt" "$work/pack/"
  case $system in *darwin) python3 -I "$here/same.py" "$work/pack/gal" ;; esac
  tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner --mode=go=u-w -C "$work/pack" -cf - . | gzip -9n >"$out/gal-$system.tar.gz"
}

(cd "$here/../cli" && cargo "+$rust" metadata --format-version 1 --locked) | python3 -I "$here/licenses.py" >"$out/THIRD-PARTY.txt"
running=()
for system in "${systems[@]}"; do build "$system" & running+=($!); done
for one in "${running[@]}"; do wait "$one"; done
rm "$out/THIRD-PARTY.txt"

cd "$out"
# install.sh also keeps the version that is public now, and takes it until the files of the new one are.
was=$(sed -n 's/^version=//p' "$here/install.sh")
[ "$was" = "$version" ] || sed -i -e "s/^before=.*/before=$was/" -e 's/ sum=\([0-9a-f]*\) older=[0-9a-f]*/ sum=\1 older=\1/' "$here/install.sh"
sed -i "s/^version=.*/version=$version/" "$here/install.sh"
for system in "${systems[@]%%:*}"; do
  sum=$(sha256sum "gal-$system.tar.gz" | cut -d' ' -f1)
  sed -i "s/^\( *$system) sum=\)[0-9a-f]*/\1$sum/" "$here/install.sh"
done
sha256sum gal-*.tar.gz
