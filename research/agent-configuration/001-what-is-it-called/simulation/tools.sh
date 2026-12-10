# Pinned tools for the simulations of question 001, sourced by each simulation's render.sh. Everything is installed in
# user space: no root, nothing system-wide, nothing outside $OPT. Every download is checked against a SHA-256 written
# here before it is used.
#
# Needs, checked before anything is downloaded: curl, sha256sum, tar, xz, uv and the Inter typeface (Debian/Ubuntu:
# fonts-inter); for the videos that are edited with MLT, also unsquashfs (Debian/Ubuntu: squashfs-tools). On a headless
# Debian/Ubuntu server without X11/GL client libraries it also downloads five libraries with apt-get download, which
# checks them against the distribution's signed index (not against a hash written here), and unpacks them under $OPT.
# imageio-ffmpeg brings its own prebuilt ffmpeg binary inside its pinned wheel.

SIMS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPT="${GAL_SIM_OPT:-$HOME/.local/opt}"

BLENDER_VERSION=5.3.0
BLENDER_SHA256=dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05  # blender-5.3.0.sha256, linux-x64
BLENDER_URL="https://download.blender.org/release/Blender5.3/blender-$BLENDER_VERSION-linux-x64.tar.xz"
BLENDER="$OPT/blender-$BLENDER_VERSION-linux-x64/blender"
LIBS="$OPT/blender-libs/root/usr/lib/x86_64-linux-gnu"
# MLT, the engine Kdenlive edits and renders with, taken from KDE's own Kdenlive AppImage
KDENLIVE_VERSION=26.08.3
KDENLIVE_SHA256=2c8322edfc86605e4c98a78a019310d9b4fc46bb8e94e6fe313dc7dd987e7671  # download.kde.org .sha256
KDENLIVE_URL="https://download.kde.org/stable/kdenlive/26.08/linux/kdenlive-$KDENLIVE_VERSION-x86_64.AppImage"
KDENLIVE="$OPT/kdenlive-$KDENLIVE_VERSION/squashfs-root"
VENV="$OPT/research-sim-venv"
export INTER_DIR="${INTER_DIR:-/usr/share/fonts/opentype/inter}"

# fetch URL SHA256 FILE: download to FILE and refuse it unless it has that SHA-256.
fetch() {
  curl -fsSL -o "$3" "$1"
  echo "$2  $3" | sha256sum -c --quiet - || { rm -f "$3"; echo "checksum mismatch: $1" >&2; return 1; }
}

setup() {
  local c missing=""
  for c in curl sha256sum tar xz uv; do command -v "$c" >/dev/null || missing="$missing $c"; done
  [ -z "$missing" ] || { echo "missing:$missing" >&2; return 1; }
  [ -f "$INTER_DIR/Inter-Medium.otf" ] || { echo "Inter not found in $INTER_DIR (set INTER_DIR)" >&2; return 1; }
  mkdir -p "$OPT"
  if [ ! -x "$BLENDER" ]; then
    local tmp
    tmp="$(mktemp -d)"
    fetch "$BLENDER_URL" "$BLENDER_SHA256" "$tmp/blender.tar.xz"
    tar -xJf "$tmp/blender.tar.xz" -C "$OPT"
    rm -rf "$tmp"
  fi
  if ! LD_LIBRARY_PATH="$LIBS" "$BLENDER" -b --factory-startup --version >/dev/null 2>&1; then
    local tmp
    tmp="$(mktemp -d)"
    (cd "$tmp" && apt-get download libsm6 libice6 libgl1 libglx0 libglvnd0 >/dev/null)
    for f in "$tmp"/*.deb; do dpkg-deb -x "$f" "$OPT/blender-libs/root"; done
    rm -rf "$tmp"
  fi
  if [ ! -x "$VENV/bin/python" ]; then
    uv venv -q "$VENV" --python 3.12
  fi
  VIRTUAL_ENV="$VENV" uv pip install -q --require-hashes --only-binary :all: -r "$SIMS/requirements.txt"
}

# Blender in the background, without the user's preferences, add-ons or startup file, and never running scripts
# embedded in .blend files.
run_blender() {
  LD_LIBRARY_PATH="$LIBS" "$BLENDER" -b --factory-startup --disable-autoexec "$@"
}

# MLT from the Kdenlive AppImage. An AppImage is a small ELF program followed by a squashfs image; the image is unpacked
# with unsquashfs at the end of the ELF section headers, so nothing in the download is ever executed to install it.
setup_melt() {
  command -v unsquashfs >/dev/null || { echo "missing: unsquashfs" >&2; return 1; }
  [ -x "$KDENLIVE/usr/bin/melt" ] && return 0
  local tmp offset
  tmp="$(mktemp -d)"
  fetch "$KDENLIVE_URL" "$KDENLIVE_SHA256" "$tmp/kdenlive.AppImage"
  offset="$(python3 -I -c 'import struct, sys
h = open(sys.argv[1], "rb").read(64)
(shoff,) = struct.unpack_from("<Q", h, 0x28)
size, count = struct.unpack_from("<HH", h, 0x3A)
print(shoff + size * count)' "$tmp/kdenlive.AppImage")"
  mkdir -p "$(dirname "$KDENLIVE")"
  unsquashfs -q -n -o "$offset" -d "$KDENLIVE" "$tmp/kdenlive.AppImage" >/dev/null
  rm -rf "$tmp"
}

run_melt() {
  LD_LIBRARY_PATH="$KDENLIVE/usr/lib:$LIBS" MLT_REPOSITORY="$KDENLIVE/usr/lib/mlt-7" \
    MLT_DATA="$KDENLIVE/usr/share/mlt-7" "$KDENLIVE/usr/bin/melt" "$@"
}
