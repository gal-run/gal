#!/bin/sh
# Installs the gal command for you alone, in ~/.local/bin. Another folder: GAL_DIR=/usr/local/bin sh install.sh
# It takes the program from this version's page on GitHub and compares it with the sum that stands here.
set -eu
version=0.9.2
dir=${GAL_DIR:-$HOME/.local/bin}

case "$(uname -s) $(uname -m)" in
  "Linux x86_64") system=x86_64-unknown-linux-musl ;;
  "Linux aarch64" | "Linux arm64") system=aarch64-unknown-linux-musl ;;
  "Darwin x86_64") system=x86_64-apple-darwin ;;
  "Darwin arm64") system=aarch64-apple-darwin ;;
  *) echo "There is no ready program for $(uname -s) $(uname -m). Build it: https://github.com/gal-run/gal/tree/main/products/gal/cli" >&2; exit 1 ;;
esac
case $system in
  x86_64-unknown-linux-musl) sum=8d65def1d6e4c2872c12cdaa3801188bc8322fc7dd7e9b7b0adfe145520f355d ;;
  aarch64-unknown-linux-musl) sum=e04bee03b3edd21d4ab448dca7955668c2d64246df39031d2fc32832167ef884 ;;
  x86_64-apple-darwin) sum=ebee03f5c7edc38cd4a53e038b7991cd32e976211289593402bd0884e8fcfde1 ;;
  aarch64-apple-darwin) sum=034bcfae7bddba1615e10f42a4beb7ced4e5e15e53f6ffd0da01950e40e42499 ;;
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
