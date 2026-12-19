"""Render, assemble and publish the two native playback editions of The Unstruck Bell."""

import argparse
from pathlib import Path
import subprocess
import imageio_ffmpeg
from PIL import Image, ImageOps
from bell_picture import Shot
from bell_story import FPS, SCENES, TITLE, Evidence, stop

MASTER = "unstruck-bell.mp4"
SMALL = "unstruck-bell-720p.mp4"
VTT = "unstruck-bell.vtt"
POSTER = "unstruck-bell-poster.jpg"
PROOF = (
    3.4,
    2.6,
    2.9,
    5.85,
    6.35,
    5.5,
    4.7,
    5.8,
    4.6,
    2.95,
    6.35,
    4.15,
    10.6,
    7.5,
    12.8,
)


def ff(*args):
    return [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-hide_banner",
        "-nostdin",
        "-loglevel",
        "error",
        "-y",
        *map(str, args),
    ]


def render(index, root, archive, out):
    shot = Shot(index, Evidence(root), archive, out)
    sub = out / "segments"
    sub.mkdir(exist_ok=True)
    path = sub / f"{index:02d}.mp4"
    tmp = path.with_suffix(".part.mp4")
    cmd = ff(
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        "3840x2160",
        "-framerate",
        FPS,
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-filter_threads",
        2,
        "-c:v",
        "libx264",
        "-threads",
        3,
        "-preset",
        "veryfast",
        "-crf",
        18,
        "-maxrate",
        "5240k",
        "-bufsize",
        "6890k",
        "-profile:v",
        "high",
        "-level:v",
        "5.1",
        "-g",
        48,
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        tmp,
    )
    frames = (stop(index) - SCENES[index].time) * FPS
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
        for i in range(frames):
            im = shot.frame(i / FPS)
            if im.size != (3840, 2160):
                raise ValueError("Compositor must emit native UHD")
            enc.stdin.write(im.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("UHD encoding failed")
    tmp.replace(path)
    print("ENCODED", path.name, frames, path.stat().st_size, flush=True)


def clock(t):
    ms = round(t * 1000)
    sec, ms = divmod(ms, 1000)
    m, s = divmod(sec, 60)
    return f"00:{m:02}:{s:02}.{ms:03}"


def tracks(pub, out):
    cues = ["WEBVTT", ""]
    meta = [";FFMETADATA1", "title=" + TITLE, "artist=Imagined Cosmos"]
    for i, q in enumerate(SCENES):
        meta.extend(
            (
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={q.time * 1000}",
                f"END={stop(i) * 1000}",
                "title=" + q.title,
            )
        )
        for j, (s, words) in enumerate(q.cues):
            end = q.time + q.cues[j + 1][0] if j + 1 < len(q.cues) else stop(i) - 0.075
            cues.extend((f"{clock(q.time + s)} --> {clock(end)}", words, ""))
    (pub / VTT).write_text("\n".join(cues))
    (out / "chapters.ffmeta").write_text("\n".join(meta) + "\n")


def assemble(pub, out):
    sub = out / "segments"
    tracks(pub, out)
    assert all((sub / f"{i:02d}.mp4").is_file() for i in range(len(SCENES)))
    listing = sub / "list.txt"
    listing.write_text("".join(f"file '{i:02d}.mp4'\n" for i in range(len(SCENES))))
    temp = out / ("assembled-" + MASTER)
    subprocess.run(
        ff(
            "-f",
            "concat",
            "-safe",
            1,
            "-i",
            listing,
            "-i",
            out / "score.wav",
            "-i",
            pub / VTT,
            "-f",
            "ffmetadata",
            "-i",
            out / "chapters.ffmeta",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map",
            "2:s:0",
            "-map_metadata",
            3,
            "-map_chapters",
            3,
            "-metadata:s:s:0",
            "language=eng",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            48000,
            "-c:s",
            "mov_text",
            "-af",
            "loudnorm=I=-16:TP=-1.8:LRA=14",
            "-movie_timescale",
            1000,
            "-video_track_timescale",
            24000,
            "-movflags",
            "+faststart",
            temp,
        ),
        check=True,
    )
    if temp.stat().st_size >= 100 * 1024**2:
        raise ValueError("Master exceeds GitHub's individual-file limit")
    temp.replace(pub / MASTER)
    subprocess.run(
        ff(
            "-i",
            pub / MASTER,
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-map",
            "0:s:0",
            "-map_chapters",
            0,
            "-vf",
            "scale=1280:720:flags=lanczos",
            "-filter_threads",
            2,
            "-c:v",
            "libx264",
            "-threads",
            3,
            "-crf",
            19,
            "-maxrate",
            "1250k",
            "-bufsize",
            "1900k",
            "-preset",
            "veryfast",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-c:s",
            "copy",
            "-movie_timescale",
            1000,
            "-video_track_timescale",
            24000,
            "-movflags",
            "+faststart",
            out / SMALL,
        ),
        check=True,
    )
    (out / SMALL).replace(pub / SMALL)
    for n in (MASTER, SMALL):
        print("PICTURE_SOUND", n, (pub / n).stat().st_size, flush=True)


def board(root, archive, out):
    ev = Evidence(root)
    im = Image.new("RGB", (400 * 3, 225 * 5), (8, 16, 24))
    for i, t in enumerate(PROOF):
        s = Shot(i, ev, archive, out)
        frame = s.frame(t)
        im.paste(ImageOps.contain(frame, (400, 225)), (400 * (i % 3), 225 * (i // 3)))
        if i == 1:
            frame.save(root / "public" / POSTER, quality=92, subsampling=0)
        del s, frame
    im.save(out / "storyboard.jpg", quality=94)
    from hashlib import sha256

    f = out / "storyboard.jpg"
    print(f.name, f.stat().st_size, sha256(f.read_bytes()).hexdigest())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("task", choices=["scene", "board", "assemble", "tracks"])
    p.add_argument("root", type=Path)
    p.add_argument("archive", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--index", type=int)
    a = p.parse_args()
    r = a.root.resolve()
    o = a.output.resolve()
    o.mkdir(parents=True, exist_ok=True)
    if a.task == "scene":
        render(a.index, r, a.archive, o)
    if a.task == "board":
        board(r, a.archive, o)
    if a.task == "assemble":
        assemble(r / "public", o)
    if a.task == "tracks":
        tracks(r / "public", o)
