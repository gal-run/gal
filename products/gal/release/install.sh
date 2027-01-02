#!/bin/sh
# Installs the gal command for you alone, in ~/.local/bin. Another folder: GAL_DIR=/usr/local/bin sh install.sh
# It takes the program from this version's page on GitHub and compares it with the sum that stands here.
set -eu
version=0.13.0
before=0.12.0
dir=${GAL_DIR:-$HOME/.local/bin}

case "$(uname -s) $(uname -m)" in
  "Linux x86_64") system=x86_64-unknown-linux-musl ;;
  "Linux aarch64" | "Linux arm64") system=aarch64-unknown-linux-musl ;;
  "Darwin x86_64") system=x86_64-apple-darwin ;;
  "Darwin arm64") system=aarch64-apple-darwin ;;
  *) echo "There is no ready program for $(uname -s) $(uname -m). Build it: https://github.com/gal-run/gal/tree/main/products/gal/cli" >&2; exit 1 ;;
esac
case $system in
  x86_64-unknown-linux-musl) sum=8dad737a7e62592e12b525529509c3cb3119408b9f622bad85d55bdbdae71ac8 older=7efca133975e85962906e17cb5ca3430b1c75acca003f29c79a2487390de167b ;;
  aarch64-unknown-linux-musl) sum=0ad32db3ca39463d2cf01f15c9996929152a2074b3ca96b570492e99d5a8ae95 older=ef8aa4a03b694d215dd14826936c2394d464f1090e387b2ce0661a9742f944c5 ;;
  x86_64-apple-darwin) sum=7f16d357aebdd3762a6e868d43ca2acd79cb6e20bce08c3b57c1860fc73a89ec older=5657979aed5e741b9e1c704f5b8ab01a6124aafc5549cbb6ca1b415127a3823c ;;
  aarch64-apple-darwin) sum=8fdd40dd29d6be5e3acd9db7a253963f90f8de77bac11bf302a5d174e14d951d older=71400df705c639fffbc44c2d07208aafd822bea03149c053f4a829a2fab4af1f ;;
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
