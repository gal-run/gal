"""Publish the self-contained screening from the same timeline and archived posterior used by the film."""

import argparse
from base64 import b64encode
import json
import zipfile
from html import escape
from pathlib import Path
from bell_story import CHOICE, END, SCENES, Evidence

ROOT = Path(__file__).resolve().parents[2]


def generate(root):
    ev = Evidence(root)

    def human(t):
        return f"{int(t) // 60}:{int(t) % 60:02d}"

    options = "".join(
        f'<option value="{s.time}">{human(s.time)} · {escape(s.title)}</option>'
        for s in SCENES
    )
    words = "".join(
        f"<h3>{human(s.time)} · {escape(s.title)}</h3><p>"
        + escape(" ".join(x[1] for x in s.cues))
        + "</p>"
        for s in SCENES
    )
    data = {
        "choices": CHOICE,
        "end": END,
        "tones": {
            "distance": ev.means,
            "anchor": [ev.growth[k][0]["mean"] for k in "AB"],
            "growth": [ev.growth[k][-1]["mean"] for k in "AB"],
        },
        "predictive": ev.bands["future_gaussian_central95"],
    }
    f = root / "whitepaper/figures"
    page = (f / "unstruck.template.html").read_text()
    for key, repl in (
        ("__OPTIONS__", options),
        ("__TRANSCRIPT__", words),
        ("__EVIDENCE__", json.dumps(data, separators=(",", ":"), allow_nan=False)),
        ("__SCRIPT__", (f / "unstruck.js").read_text()),
    ):
        if page.count(key) != 1:
            raise ValueError(key)
        page = page.replace(key, repl)
    return page


def portable(root, destination):
    """Package a normal offline screening with relative media and persistent research links."""
    pub = root / "public"
    page = generate(root)
    caption_url = "data:text/vtt;charset=utf-8;base64," + b64encode(
        (pub / "unstruck-bell.vtt").read_bytes()
    ).decode("ascii")
    page = page.replace('src="unstruck-bell.vtt"', 'src="' + caption_url + '"')
    companion = "private file research/imagined-cosmos/public/ at monorepo cosmos-observed-evidence-film-4k-20261126"
    for name in ("observational-atlas.html", "observed-universe-film.html"):
        page = page.replace('href="' + name + '"', 'href="' + companion + name + '"')
    binary = (
        "unstruck-bell.mp4",
        "unstruck-bell-720p.mp4",
        "unstruck-bell-poster.jpg",
        "unstruck-bell.vtt",
        "unstruck-a.webp",
        "unstruck-b.webp",
    )
    dest = Path(destination)
    temp = dest.with_suffix(".part.zip")
    with zipfile.ZipFile(temp, "w", compression=zipfile.ZIP_STORED) as bundle:
        bundle.writestr("unstruck-bell.html", page)
        for name in binary:
            bundle.write(pub / name, name)
    with zipfile.ZipFile(temp, "r") as archive:
        if archive.testzip() is not None:
            raise ValueError("Corrupt screening archive")
        if set(archive.namelist()) != set(binary) | {"unstruck-bell.html"}:
            raise ValueError("Incomplete offline screening")
    temp.replace(dest)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    p.add_argument("--bundle", type=Path)
    a = p.parse_args()
    path = ROOT / "public/unstruck-bell.html"
    data = generate(ROOT)
    if a.bundle:
        portable(ROOT, a.bundle)
    elif a.check:
        if data != path.read_text():
            raise ValueError("Generated player is stale")
    else:
        path.write_text(data)
