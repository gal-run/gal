#!/bin/sh
# Installs the gal command for you alone, in ~/.local/bin. Another folder: GAL_DIR=/usr/local/bin sh install.sh
# It takes the program from this version's page on GitHub and compares it with the sum that stands here.
set -eu
version=0.4.0
dir=${GAL_DIR:-$HOME/.local/bin}

case "$(uname -s) $(uname -m)" in
  "Linux x86_64") system=x86_64-unknown-linux-musl ;;
  "Linux aarch64" | "Linux arm64") system=aarch64-unknown-linux-musl ;;
  "Darwin x86_64") system=x86_64-apple-darwin ;;
  "Darwin arm64") system=aarch64-apple-darwin ;;
  *) echo "There is no ready program for $(uname -s) $(uname -m). Build it: https://github.com/gal-run/gal/tree/main/products/gal/cli" >&2; exit 1 ;;
esac
case $system in
  x86_64-unknown-linux-musl) sum=aa79cbebf389b44747045f628f63a3db177d7281676573e0e9348e13c646cb2e ;;
  aarch64-unknown-linux-musl) sum=d7f0680d2f1d06ec614d609f4e8db2af9202cd6ab38d9a19d3aa24e986335a05 ;;
  x86_64-apple-darwin) sum=37372cb9d6a070180e998041a92bddab431377a0841e5ee1ff961864378d4fab ;;
  aarch64-apple-darwin) sum=3dca9578106f22448ffe933daa53c88717aaa2a4e90976318101c060bd54a1d9 ;;
esac

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
file=gal-$system.tar.gz
curl -fsSL -o "$work/$file" "${GAL_FROM:-https://github.com/gal-run/gal/releases/download/v$version}/$file"
if command -v sha256sum >/dev/null; then got=$(sha256sum "$work/$file"); else got=$(shasum -a 256 "$work/$file"); fi
if [ "${got%% *}" != "$sum" ]; then
  echo "The file isn't the one that was built from the code of $version, so nothing was installed." >&2
  exit 1
fi
tar -xzf "$work/$file" -C "$work"
mkdir -p "$dir"
# In one step, so that an agent that starts gal at this moment gets the old one or the new one.
cp "$work/gal" "$dir/.gal-$$"
mv "$dir/.gal-$$" "$dir/gal"
"$dir/gal" --version
case ":$PATH:" in *":$dir:"*) ;; *) echo "Add $dir to your PATH, and then: gal scan" ;; esac
