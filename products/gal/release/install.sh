#!/bin/sh
# Installs the gal command for you alone, in ~/.local/bin. Another folder: GAL_DIR=/usr/local/bin sh install.sh
# It takes the program from this version's page on GitHub and compares it with the sum that stands here.
set -eu
version=0.6.0
dir=${GAL_DIR:-$HOME/.local/bin}

case "$(uname -s) $(uname -m)" in
  "Linux x86_64") system=x86_64-unknown-linux-musl ;;
  "Linux aarch64" | "Linux arm64") system=aarch64-unknown-linux-musl ;;
  "Darwin x86_64") system=x86_64-apple-darwin ;;
  "Darwin arm64") system=aarch64-apple-darwin ;;
  *) echo "There is no ready program for $(uname -s) $(uname -m). Build it: https://github.com/gal-run/gal/tree/main/products/gal/cli" >&2; exit 1 ;;
esac
case $system in
  x86_64-unknown-linux-musl) sum=0c3f54e7b2d34d747e6cbfd863332f5ad3ad3caf14e05875789c5a160563724d ;;
  aarch64-unknown-linux-musl) sum=ec114e5efefbedeeb1ace35914f545aafbc3f6f337a0fad43455e697f71c05a9 ;;
  x86_64-apple-darwin) sum=8f321bd6cf7a5ef4098a9cc8240baf77b2ad101c477a509f309c7038730cd396 ;;
  aarch64-apple-darwin) sum=1d5ebaf8e3cccd3aa6ad52af1411adb07ed61bd5f1336eeff03c797d9a568378 ;;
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
