#!/bin/sh
# Installs the gal command for you alone, in ~/.local/bin. Another folder: GAL_DIR=/usr/local/bin sh install.sh
# It takes the program from this version's page on GitHub and compares it with the sum that stands here.
set -eu
version=0.12.0
before=0.11.0
dir=${GAL_DIR:-$HOME/.local/bin}

case "$(uname -s) $(uname -m)" in
  "Linux x86_64") system=x86_64-unknown-linux-musl ;;
  "Linux aarch64" | "Linux arm64") system=aarch64-unknown-linux-musl ;;
  "Darwin x86_64") system=x86_64-apple-darwin ;;
  "Darwin arm64") system=aarch64-apple-darwin ;;
  *) echo "There is no ready program for $(uname -s) $(uname -m). Build it: https://github.com/gal-run/gal/tree/main/products/gal/cli" >&2; exit 1 ;;
esac
case $system in
  x86_64-unknown-linux-musl) sum=7efca133975e85962906e17cb5ca3430b1c75acca003f29c79a2487390de167b older=bbe4c9141b8ac680b28449e23f00d1853a04682533908eb928323739f0693f36 ;;
  aarch64-unknown-linux-musl) sum=ef8aa4a03b694d215dd14826936c2394d464f1090e387b2ce0661a9742f944c5 older=c116cd2d1b53c7cc5f961061af79e5c74cc5395220a974ee56880ab284adc6d4 ;;
  x86_64-apple-darwin) sum=5657979aed5e741b9e1c704f5b8ab01a6124aafc5549cbb6ca1b415127a3823c older=b1139dcf3f8e7371a078882d42cc1888444d07afe58657d1252063beeddf01a2 ;;
  aarch64-apple-darwin) sum=71400df705c639fffbc44c2d07208aafd822bea03149c053f4a829a2fab4af1f older=354b0e9d111848aa1c331f621c80c3a257782580c83bd9d92fea7ed43bc05e20 ;;
esac

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
file=gal-$system.tar.gz
get() { curl -fsSL -o "$work/$file" "${GAL_FROM:-https://github.com/gal-run/gal/releases/download/v$version}/$file"; }
if ! get 2>"$work/said"; then
  # A new version stands here some minutes before its files are public. Until then the one before it is the newest.
  newer=$version version=$before sum=$older
  get 2>/dev/null || { cat "$work/said" >&2; exit 1; }
  echo "The files of $newer aren't there yet. This is the version before it:"
fi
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
