"""Fetch and check the telescope plates. Source credits are carried in the moving image."""

import argparse
from hashlib import file_digest
from pathlib import Path
import subprocess
from urllib.request import urlopen
import shutil

import imageio_ffmpeg

ARCHIVES = {
    "heic2018a.mp4": (
        "https://cdn.esahubble.org/archives/videos/ultra_hd/heic2018a.mp4",
        "a5e7494b255487634c8e9e8d6c152675b6ed86d69f2070c6e7fc9c448b8eec89",
    ),
    "weic2209a.tif": (
        "https://esawebb.org/media/archives/images/original/weic2209a.tif",
        "c5786e1c00b6289c242cbafc87449364204cbda373dd15507c10f89f709fc262",
    ),
}
HUBBLE_CREDIT = (
    "ESA/Hubble & NASA, M. Kornmesser, M. Zamani, A. Riess and the SH0ES team"
)
WEBB_CREDIT = "NASA, ESA, CSA, and STScI"


def prepare(dest):
    archive = dest / "archive"
    archive.mkdir(parents=True, exist_ok=True)
    for name, (url, sha) in ARCHIVES.items():
        target = archive / name
        if not target.exists():
            temp = target.with_suffix(".partial")
            with urlopen(url, timeout=90) as r, temp.open("wb") as w:
                shutil.copyfileobj(r, w)
            with temp.open("rb") as f:
                if file_digest(f, "sha256").hexdigest() != sha:
                    raise ValueError(name)
            temp.replace(target)
        with target.open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(name)
    frames = dest / "hubble"
    frames.mkdir(exist_ok=True)
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-nostdin",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-ss",
            "0.40",
            "-i",
            str(archive / "heic2018a.mp4"),
            "-an",
            "-vf",
            "setpts=(PTS-STARTPTS)*0.72,fps=24",
            "-frames:v",
            "128",
            "-threads",
            "2",
            "-q:v",
            "2",
            "-start_number",
            "0",
            str(frames / "%03d.jpg"),
        ],
        check=True,
        stdin=subprocess.DEVNULL,
    )
    print(
        "Checked the original Hubble movie and Webb image; extracted",
        len(list(frames.glob("*.jpg"))),
        "UHD exposures",
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    prepare(p.parse_args().work)
