#!/bin/sh
# Installs the gal command for you alone, in ~/.local/bin. Another folder: GAL_DIR=/usr/local/bin sh install.sh
# It takes the program from this version's page on GitHub and compares it with the sum that stands here.
set -eu
version=0.9.3
dir=${GAL_DIR:-$HOME/.local/bin}

case "$(uname -s) $(uname -m)" in
  "Linux x86_64") system=x86_64-unknown-linux-musl ;;
  "Linux aarch64" | "Linux arm64") system=aarch64-unknown-linux-musl ;;
  "Darwin x86_64") system=x86_64-apple-darwin ;;
  "Darwin arm64") system=aarch64-apple-darwin ;;
  *) echo "There is no ready program for $(uname -s) $(uname -m). Build it: https://github.com/gal-run/gal/tree/main/products/gal/cli" >&2; exit 1 ;;
esac
case $system in
  x86_64-unknown-linux-musl) sum=ab354086e4dec381dbd065260b06cadff9fbf92a2dfc003d0cbe18836c052494 ;;
  aarch64-unknown-linux-musl) sum=9176a8760bc69a41dc69e9611f3d83c9ee511649641b7f3f54bb7b7fc12b10aa ;;
  x86_64-apple-darwin) sum=0b317fb6513bb1922e0e9f1e32a11a9e5a8a31970e751726e9aa233630d61f9b ;;
  aarch64-apple-darwin) sum=001b946f0e9d7d18499886401add7153296ffe1f101b0307db64bb3d72ed4634 ;;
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
