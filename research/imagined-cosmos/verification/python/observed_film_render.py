"""Render, chapter and screen the 4K direct-to-picture cut."""

import argparse
import hashlib
from html import escape
import json
from pathlib import Path
import subprocess

import imageio_ffmpeg
from PIL import Image, ImageOps
from observed_film_chapters import CHAPTERS, FPS, SIZE, bounds
from observed_film_camera import Shot

ROOT = Path(__file__).resolve().parents[2]
CATALOG_SHA = "2abc0dd9e497ba440e15907382ee1b16183cea954f64b7bd5b68b51d050099d1"
MOVIE = "observed-universe-film.mp4"
CAPTIONS = "observed-universe-film.vtt"
POSTER = "observed-universe-poster.jpg"
TITLE = "One Ring, Two Histories · The Evidence Cut"


def ffmpeg():
    return imageio_ffmpeg.get_ffmpeg_exe()


def read_catalog(public):
    f = public / "observational-data.json"
    if hashlib.sha256(f.read_bytes()).hexdigest() != CATALOG_SHA:
        raise ValueError("Unexpected archival catalog")
    return json.loads(f.read_text())


def render_scene(index, assets, public):
    c = CHAPTERS[index]
    start, end = bounds(index)
    contents = read_catalog(public)
    shot = Shot(index, contents, assets)
    out = assets / "segments"
    out.mkdir(exist_ok=True)
    target = out / f"{index:02d}.mp4"
    tmp = out / f"{index:02d}.partial.mp4"
    cmd = [
        ffmpeg(),
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        "3840x2160",
        "-framerate",
        str(FPS),
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-filter_threads",
        "2",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-maxrate",
        "6500k",
        "-bufsize",
        "7800k",
        "-profile:v",
        "high",
        "-level:v",
        "5.1",
        "-g",
        "48",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        str(tmp),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
        for n in range((end - start) * FPS):
            im = shot.frame(n)
            if im.size != SIZE:
                raise ValueError("Wrong compositor dimensions")
            enc.stdin.write(im.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("Video encoder failed")
    tmp.replace(target)
    print(
        f"Encoded {index:02d} {c.key}: {(end - start) * FPS} native UHD frames, {target.stat().st_size} bytes",
        flush=True,
    )


def clock(t):
    ms = round(t * 1000)
    seconds, msec = divmod(ms, 1000)
    m, s = divmod(seconds, 60)
    return f"00:{m:02d}:{s:02d}.{msec:03d}"


def timed_assets(public, assets):
    subtitles = ["WEBVTT", ""]
    meta = [
        ";FFMETADATA1",
        "title=" + TITLE,
        "artist=Imagined Cosmos",
        "comment=Original 4K evidence cut with measured sky, catalogs and a conditional growth comparison.",
    ]
    for i, c in enumerate(CHAPTERS):
        start, end = bounds(i)
        meta.extend(
            [
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={1000 * start}",
                f"END={1000 * end}",
                "title=" + c.title,
            ]
        )
        for j, (begin, msg) in enumerate(c.cues):
            until = start + c.cues[j + 1][0] if j + 1 < len(c.cues) else end - 0.12
            subtitles.extend([f"{clock(start + begin)} --> {clock(until)}", msg, ""])
    (public / CAPTIONS).write_text("\n".join(subtitles))
    (assets / "chapters.ffmeta").write_text("\n".join(meta) + "\n")


def join(assets, public):
    timed_assets(public, assets)
    segments = (assets / "segments").resolve()
    files = [segments / f"{i:02d}.mp4" for i in range(len(CHAPTERS))]
    if not all(p.is_file() for p in files):
        raise ValueError("A scene is missing")
    # The concat manifest uses paths relative to its own directory, which also supports spaces in render roots.
    (segments / "list.txt").write_text("".join(f"file '{p.name}'\n" for p in files))
    cmd = [
        ffmpeg(),
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "concat",
        "-safe",
        "1",
        "-i",
        str(segments / "list.txt"),
        "-i",
        str(assets / "score.wav"),
        "-i",
        str(public / CAPTIONS),
        "-f",
        "ffmetadata",
        "-i",
        str(assets / "chapters.ffmeta"),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-map",
        "2:s:0",
        "-map_metadata",
        "3",
        "-map_chapters",
        "3",
        "-metadata:s:s:0",
        "language=eng",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-ar",
        "48000",
        "-c:s",
        "mov_text",
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=14",
        "-movflags",
        "+faststart",
        str(assets / "joined.mp4"),
    ]
    subprocess.run(cmd, check=True)
    import shutil

    shutil.copyfile(assets / "joined.mp4", public / MOVIE)


def gallery(assets, public):
    data = read_catalog(public)
    thumbs = []
    for i, c in enumerate(CHAPTERS):
        shot = Shot(i, data, assets)
        dur = bounds(i)[1] - c.time
        im = shot.frame(round(min(dur - 1.5, max(4.4, dur * 0.67)) * FPS))
        thumb = ImageOps.contain(im, (480, 270))
        thumbs.append(thumb)
        if c.key == "sky":
            im.save(assets / "sky-poster.jpg", quality=94, subsampling=0)
        if c.key == "opening":
            im.save(public / POSTER, quality=91, subsampling=0)
    sheet = Image.new("RGB", (480 * 3, 270 * 4), (6, 10, 16))
    for i, im in enumerate(thumbs):
        sheet.paste(im, (i % 3 * 480, i // 3 * 270))
    from observed_film_art import Pen, GOLD, PAPER, MUTED
    from observed_film_cinema import tag
    from observed_film_archive import WEBB_CREDIT
    from observed_film_camera import grade

    with Image.open(assets / "archive/weic2209a.tif") as source:
        w, h = source.size
        height = w * 9 / 16
        mid = (h - height) * 0.53
        image = source.convert("RGB").resize(
            SIZE, Image.Resampling.LANCZOS, box=(0, mid, w, mid + height)
        )
    image = grade(image.transpose(Image.Transpose.FLIP_LEFT_RIGHT), True).transpose(
        Image.Transpose.FLIP_LEFT_RIGHT
    )
    pen = Pen(image)
    tag(pen, "Webb · SMACS 0723 · " + WEBB_CREDIT)
    pen.text(86, 330, "One ring,", 104, PAPER, "serif")
    pen.text(86, 448, "two histories.", 104, PAPER, "serif")
    pen.text(91, 628, "The Evidence Cut", 33, GOLD)
    pen.text(93, 982, "IMAGINED COSMOS", 20, MUTED, "mono")
    image.save(public / POSTER, quality=92, subsampling=0)
    sheet.save(assets / "overview.jpg", quality=93)
    print(
        "PROOF",
        (assets / "overview.jpg").stat().st_size,
        hashlib.sha256((assets / "overview.jpg").read_bytes()).hexdigest(),
    )


def screening(public):
    options = "".join(
        f'<option value="{c.time}">{c.time // 60}:{c.time % 60:02d} · {escape(c.title)}</option>'
        for c in CHAPTERS
    )
    words = "".join(
        f"<p><strong>{escape(c.title)}</strong> "
        + escape(" ".join(s for _, s in c.cues))
        + "</p>"
        for c in CHAPTERS
    )
    page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>__TITLE__</title>
<style>*{box-sizing:border-box}body{margin:0;background:#090f17;color:#f4edda;font:16px/1.5 system-ui,sans-serif}main,header{max-width:1600px;margin:auto;padding:0 clamp(16px,4vw,64px)}header{display:flex;gap:16px;align-items:center;justify-content:space-between;padding-top:12px;padding-bottom:12px}h1{font:clamp(20px,3vw,42px)/1.1 Georgia,serif;margin:.25em 0}a{color:#aadae7;text-underline-offset:3px}video{display:block;background:#030609;width:100%;max-height:77vh;aspect-ratio:16/9}nav{display:flex;align-items:center;flex-wrap:wrap;gap:.8rem;padding:1rem 0}button,select{padding:.48rem .8rem;background:#162331;border:1px solid #697983;color:#f4edda;border-radius:4px;font:inherit}button{cursor:pointer}option{background:#162331}label{display:inline-flex;align-items:center;gap:.6rem}p,details{max-width:82ch}details{margin:1rem 0 3rem}summary{cursor:pointer}small{color:#b8c1c4}output{font-variant-numeric:tabular-nums;color:#d6c6aa}</style></head><body><header><h1>One Ring, Two Histories</h1><a href="observational-atlas.html">Explore the data in 3D</a></header><main><video id="film" src="observed-universe-film.mp4" poster="observed-universe-poster.jpg" controls playsinline preload="metadata" aria-label="The Evidence Cut with original evolving stereo score and on-screen descriptions"><track kind="captions" label="English" srclang="en" src="observed-universe-film.vtt"></video><nav aria-label="Film controls"><a href="unstruck-bell.html">The Unstruck Bell · interactive screening</a> <button id="play">Play film</button><label>Chapter <select id="chapter">__OPTIONS__</select></label><output id="time" aria-label="Playback position">0:00 / 1:56</output><a href="observed-universe-film.mp4" download>Download the 4K film</a></nav><p>The Evidence Cut · 3840 × 2160 · 24 fps · original stereo. The film follows the survey evidence to an independent test of two growth forecasts.</p><details><summary>Transcript and sources</summary>__WORDS__<p>Hubble reference time-lapse of SN 2018gv in NGC 2525. ESA/Hubble &amp; NASA, M. Kornmesser, M. Zamani, A. Riess and the SH0ES team. A shortened, retimed excerpt uses the original exposures. <a href="https://esahubble.org/videos/heic2018a/">ESA/Hubble source</a>.</p><p>Webb’s First Deep Field, SMACS 0723. NASA, ESA, CSA, and STScI. The film pans across the original near-infrared image. <a href="https://esawebb.org/images/weic2209a/">ESA/Webb source</a>.</p><p><a href="observational-atlas.html">Measurements and published sources</a> · <a href="observational-data.json" download>Survey catalog</a> · <a href="observatory.html">The earlier Observatory Cut</a></p></details></main><script>
const v=document.getElementById('film'),play=document.getElementById('play'),chapter=document.getElementById('chapter'),out=document.getElementById('time');
const fmt=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
function update(){out.textContent=fmt(v.currentTime)+' / '+fmt(Number.isFinite(v.duration)?v.duration:116);out.dataset.seconds=v.currentTime.toFixed(1);play.textContent=v.paused?'Play film':'Pause film';let opt=[...chapter.options].filter(o=>Number(o.value)<=v.currentTime+.01).pop();if(opt)chapter.value=opt.value}
play.onclick=()=>{if(v.paused){if(v.ended)v.currentTime=0;v.play().catch(()=>{out.textContent='Use the video play control'})}else v.pause()};
chapter.onchange=()=>{v.currentTime=Number(chapter.value);update()};
for(const ev of ['timeupdate','loadedmetadata','play','pause','seeked','ended'])v.addEventListener(ev,update);
</script></body></html>"""
    (public / "observed-universe-film.html").write_text(
        page.replace("__TITLE__", TITLE)
        .replace("__OPTIONS__", options)
        .replace("__WORDS__", words)
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["scene", "gallery", "join", "screen"])
    p.add_argument("assets", type=Path)
    p.add_argument("--public", type=Path, default=ROOT / "public")
    p.add_argument("--index", type=int)
    a = p.parse_args()
    a.assets.mkdir(parents=True, exist_ok=True)
    if a.mode == "scene":
        render_scene(a.index, a.assets, a.public)
    elif a.mode == "join":
        join(a.assets, a.public)
    elif a.mode == "gallery":
        gallery(a.assets, a.public)
    else:
        screening(a.public)


if __name__ == "__main__":
    main()
