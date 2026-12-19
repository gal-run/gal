"""Render native UHD chapters and assemble the two captioned offline editions."""

import argparse, subprocess
from pathlib import Path
import imageio_ffmpeg
from PIL import Image
from same_note_picture import CuttingRoom
from same_note_story import FPS, SCENES, MASTER, SMALL, tracks, end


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


def render(i, root, archive, stage, out):
    cut = CuttingRoom(i, root, archive, stage, out)
    seg = out / "segments" / f"{i:02d}.mp4"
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
        "3570k",
        "-bufsize",
        "5100k",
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
        seg.with_suffix(".part.mp4"),
    )
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
        for j in range((end(i) - SCENES[i].start) * FPS):
            enc.stdin.write(cut.frame(j / FPS).tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError(f"chapter {i}")
    seg.with_suffix(".part.mp4").replace(seg)
    print("CHAPTER", i, seg.stat().st_size, flush=True)


def board(root, archive, stage, out):
    result = Image.new("RGB", (1440, 1080))
    times = [4.8, 7.5, 8.0, 8.2, 4.6, 8.5, 9.0, 9.0, 9.3, 7.0, 9.0, 9.4]
    for i, t in enumerate(times):
        cut = CuttingRoom(i, root, archive, stage, out)
        img = cut.frame(t)
        result.paste(
            img.resize((480, 270), Image.Resampling.LANCZOS),
            (i % 3 * 480, i // 3 * 270),
        )
        if i == 1:
            img.save(root / "public/same-note-poster.jpg", quality=92)
        if i == 8:
            img.resize((1152, 648), Image.Resampling.LANCZOS).save(
                out / "proof/plot.jpg", quality=88
            )
    result.save(out / "board.jpg", quality=90)


def assemble(root, out):
    pub = root / "public"
    tracks(pub, out)
    seg = out / "segments"
    file = seg / "list.txt"
    file.write_text("".join(f"file '{i:02d}.mp4'\n" for i in range(len(SCENES))))
    clocks = (
        "-movie_timescale",
        1000,
        "-video_track_timescale",
        24000,
        "-movflags",
        "+faststart",
    )
    subprocess.run(
        ff(
            "-f",
            "concat",
            "-safe",
            1,
            "-i",
            file,
            "-i",
            out / "score.wav",
            "-i",
            pub / "same-note.vtt",
            "-f",
            "ffmetadata",
            "-i",
            out / "same-note.ffmeta",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map",
            "2:s",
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
            "224k",
            "-ar",
            48000,
            "-af",
            "loudnorm=I=-16:TP=-1.8:LRA=12",
            "-c:s",
            "mov_text",
            *clocks,
            out / MASTER,
        ),
        check=True,
    )
    (out / MASTER).replace(pub / MASTER)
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
            "-preset",
            "veryfast",
            "-crf",
            18,
            "-maxrate",
            "870k",
            "-bufsize",
            "1420k",
            "-c:a",
            "aac",
            "-b:a",
            "144k",
            "-c:s",
            "copy",
            *clocks,
            out / SMALL,
        ),
        check=True,
    )
    (out / SMALL).replace(pub / SMALL)
    print("MASTERS", [(k, (pub / k).stat().st_size) for k in (MASTER, SMALL)])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode")
    p.add_argument("project", type=Path)
    p.add_argument("archive", type=Path)
    p.add_argument("stage", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("indices", nargs="*", type=int)
    a = p.parse_args()
    args = (a.project, a.archive, a.stage, a.out)
    if a.mode == "scene":
        for i in a.indices:
            render(i, *args)
    elif a.mode == "board":
        board(*args)
    elif a.mode == "assemble":
        assemble(a.project, a.out)
