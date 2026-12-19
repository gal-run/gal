"""Render the 4K photographic afterword from the archived Webb image and forecasts.

Pillow draws the stationary typography at delivery resolution. The camera moves on
the original Webb image, independently of the text. Credit is carried in picture.
"""

import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
import numpy as np

W, H = 3840, 2160
TIMES = (0, 8, 16, 26, 36, 48)
PAPER = (243, 236, 216)
GOLD = (238, 185, 105)
A = (255, 157, 130)
B = (124, 232, 220)
MUTED = (182, 198, 196)
WEBB_SHA = "c5786e1c00b6289c242cbafc87449364204cbda373dd15507c10f89f709fc262"


def font(size, kind="sans"):
    return ImageFont.truetype(
        {
            "serif": os.environ["FILM_SERIF"],
            "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        }[kind],
        size,
    )


def label(draw, x, y, text, size=50, fill=PAPER, kind="sans", anchor="la"):
    draw.text(
        (x, y), text, font=font(size, kind), fill=fill, anchor=anchor, stroke_width=0
    )


def line(draw, coords, fill, width=4):
    draw.line(coords, fill=fill, width=width, joint="curve")


def prepare(root, archive, out):
    orig = archive / "archive/weic2209a.tif"
    with orig.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == WEBB_SHA
    im = Image.open(orig).convert("RGB")
    fit = json.loads((root / "verification/results/gravity-bench.json").read_text())
    key = format(fit["caps"]["0.0001"]["roots"][0], ".13g")
    models = fit["models"][key]["scales"]
    a_mu = fit["A"]["growth"]["2.0"]["mean"]
    b_values = [
        models[str(k)]["growth"]["2.0"]["mean"] for k in (0.03, 0.05, 0.08, 0.10)
    ]
    scale_ratio = b_values[-1] / b_values[0]
    base = out / "plates"
    base.mkdir(parents=True, exist_ok=True)
    # Each new camera crop is anchored to a feature in the original 4537 x 4630 mosaic.
    boxes = [
        (290, 1130, 4360, 3420),
        (300, 1380, 4240, 3596),
        (0, 720, 4475, 3238),
        (400, 750, 4120, 2843),
        (1680, 1850, 3440, 2840),
    ]
    for name, col in (("a", A), ("b", B)):
        orb = Image.new("RGBA", (76, 76))
        op = orb.load()
        for yy in range(76):
            for xx in range(76):
                rr = math.hypot(xx - 37.5, yy - 37.5)
                alpha = min(
                    1.0, 0.40 * math.exp(-rr / 10) + 0.60 * math.exp(-rr * rr / 130)
                )
                if rr < 7:
                    alpha = 1.0
                op[xx, yy] = (*col, round(alpha * 255))
        orb.save(base / f"orb-{name}.png")
    for i, box in enumerate(boxes):
        back = ImageOps.fit(im.crop(box), (W, H), method=Image.Resampling.LANCZOS)
        back = ImageEnhance.Color(back).enhance([0.92, 0.63, 0.45, 0.50, 0.82][i])
        back = ImageEnhance.Brightness(back).enhance([1.02, 0.51, 0.29, 0.28, 0.87][i])
        if i == 1:
            back = Image.new("RGB", (W, H), (7, 20, 26))
            sky = ImageDraw.Draw(back)
            for ra, red in np.load(out / "boss-wedge.npy"):
                angle = math.radians(ra - 184.5)
                x = int(2470 + red * 5050 * math.sin(angle))
                y = int(2400 - red * 5050 * math.cos(angle))
                shade = int(105 + 110 * (red - 0.15) / 0.28)
                sky.ellipse(
                    (x - 2, y - 2, x + 2, y + 2),
                    fill=(shade // 2, shade, min(246, shade + 26)),
                )
        if i == 2:
            back = Image.new("RGB", (W, H), (9, 28, 35))
            grid = ImageDraw.Draw(back)
            for y in range(80, H, 120):
                grid.line((930, y, 3550, y), fill=(18, 41, 47), width=2)
        if i == 3:
            from observed_film_cinema import skytexture

            sky = skytexture(np.load(archive / "sky.npy", mmap_mode="r"))
            back = Image.new("RGB", (W, H), (10, 20, 25))
            proj = ImageOps.fit(sky, (W, 1040), method=Image.Resampling.LANCZOS)
            back.paste(ImageEnhance.Brightness(proj).enhance(0.48), (0, 0))
            mask = Image.linear_gradient("L").resize((W, 460))
            back.paste((10, 20, 25), (0, 580, W, 1040), mask)
        back.save(base / f"background-{i}.jpg", quality=95, subsampling=0)
        ink = Image.new("RGBA", (W, H))
        # A smooth photographic falloff keeps real celestial detail at the edges.
        matte = Image.new("L", (W // 4, H // 4))
        pix = matte.load()
        for yy in range(matte.height):
            y = yy / (matte.height - 1)
            for xx in range(matte.width):
                x = xx / (matte.width - 1)
                if i in (0, 4):
                    opacity = 0.87 * math.exp(-(((x - 0.07) / 0.49) ** 2)) + 0.20 * max(
                        0, (y - 0.68) / 0.32
                    )
                else:
                    opacity = 0.35 + 0.28 * max(0, (y - 0.6) / 0.4)
                pix[xx, yy] = int(255 * min(0.96, opacity))
        ink.putalpha(matte.resize((W, H), Image.Resampling.BILINEAR))
        d = ImageDraw.Draw(ink)
        mx = 184
        if i == 0:
            label(d, mx, 240, "THE UNSTRUCK BELL   /   AFTERWORD", 53, GOLD, "mono")
            label(d, mx, 720, "The weight", 218, PAPER, "serif")
            label(d, mx, 930, "of light.", 218, PAPER, "serif")
            label(d, mx, 1395, "A galaxy cluster bends the image", 67)
            label(d, mx, 1485, "of a more distant galaxy.", 67)
            label(
                d,
                mx,
                1938,
                "OBSERVATION    SMACS 0723 · WEBB / NIRCAM",
                44,
                GOLD,
                "mono",
            )
        if i == 1:
            label(d, mx, 164, "ONE GRAVITY LAW", 52, GOLD, "mono")
            label(d, mx, 301, "Two ways to feel a field", 158, PAPER, "serif")
            for j, (col, title, detail) in enumerate(
                (
                    (A, "Matter falls", "A galaxy responds to the potential Ψ."),
                    (B, "Light bends", "A ray responds to the sum Φ + Ψ."),
                )
            ):
                y = 831 + 490 * j
                label(d, mx, y, title, 103, col, "serif")
                label(d, mx, y + 156, detail, 58)
                pts = []
                for n in range(181):
                    t = n / 180
                    yy = (
                        y
                        + 120
                        + (
                            (210 * t * t)
                            if j == 0
                            else -135 * math.log1p(math.exp(8 * (t - 0.46))) / 4
                        )
                    )
                    pts.append((int(1920 + 1600 * t), int(yy)))
                line(d, pts, col, 9)
                for n in (14, 53, 94, 132, 171):
                    xx, yy = pts[n]
                    d.ellipse((xx - 12, yy - 12, xx + 12, yy + 12), fill=col)
            label(
                d,
                mx,
                1938,
                "BOSS GALAXY POSITIONS BEHIND SCHEMATIC PATHS    ·    RADIUS SHOWS REDSHIFT",
                45,
                MUTED,
                "mono",
            )
        if i == 2:
            label(d, mx, 145, "AFTER MATCHING GALAXY MOTIONS NEARBY", 48, GOLD, "mono")
            label(d, mx, 287, "Go back to redshift two.", 153, PAPER, "serif")
            label(d, mx, 596, "Normalized velocity growth", 61)

            px = lambda k: 1190 + (0.10 - 0.03) ** -1 * (k - 0.03) * 2190
            yy = lambda r: 1585 - (r - 0.68) / 0.09 * 740
            # Hatching and fill keep the model-conditioned bands distinct from observed errors.
            ga = fit["A"]["growth"]["2.0"]
            ks = (0.03, 0.05, 0.08, 0.10)
            gb = [models[str(k)]["growth"]["2.0"] for k in ks]
            d.rectangle(
                (px(0.03), yy(ga["q975"]), px(0.10), yy(ga["q025"])),
                fill=(98, 51, 43, 95),
            )
            band = [(px(k), yy(v["q975"])) for k, v in zip(ks, gb)]
            band += [(px(k), yy(v["q025"])) for k, v in reversed(list(zip(ks, gb)))]
            d.polygon(band, fill=(28, 100, 101, 113))
            for v in [0.68, 0.71, 0.74, 0.77]:
                y = yy(v)
                line(d, [(1010, y), (3490, y)], (110, 130, 128), 3)
                label(d, 940, y, f"{v:.2f}", 55, MUTED, "mono", "rm")
            pts = [(px(k), yy(v)) for k, v in zip((0.03, 0.05, 0.08, 0.10), b_values)]
            line(d, [(px(0.03), yy(a_mu)), (px(0.1), yy(a_mu))], A, 10)
            line(d, pts, B, 11)
            for x, y in pts:
                d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=B)
            for k in (0.03, 0.05, 0.08, 0.1):
                label(d, px(k), 1680, format(k, ".2f"), 54, MUTED, "mono", "ma")
            label(d, mx, 904, "Octic + GR", 62, A)
            label(d, mx, 1109, "Tuned f(R)", 62, B)
            label(
                d,
                mx,
                1938,
                "FORECAST    k [h/Mpc]   ·   BANDS SHOW 95% PARAMETER RANGE",
                45,
                GOLD,
                "mono",
            )
        if i == 3:
            label(d, mx, 145, "ACT MICROWAVE LENSING × BOSS GALAXIES", 48, GOLD, "mono")
            label(d, mx, 297, "What the sky says.", 160, PAPER, "serif")
            label(d, mx, 635, "Lensing divided by galaxy motion", 65)
            xx = lambda v: 1190 + (v - 0.20) / 0.48 * 2180
            for row, (name, val, low, high, z) in enumerate(
                (("CMASS", 0.31, 0.26, 0.37, 0.555), ("LOWZ", 0.49, 0.38, 0.63, 0.316))
            ):
                y = 978 + row * 420
                label(d, mx, y - 60, name, 66, PAPER, "mono")
                label(d, mx, y + 51, f"z = {z:.3f}", 46, MUTED, "mono")
                line(d, [(xx(0.2), y), (xx(0.68), y)], (94, 111, 112), 3)
                line(d, [(xx(low), y), (xx(high), y)], GOLD, 19)
                for end in (low, high):
                    line(d, [(xx(end), y - 30), (xx(end), y + 30)], GOLD, 8)
                d.ellipse((xx(val) - 19, y - 19, xx(val) + 19, y + 19), fill=PAPER)
                ea = fit["A"]["EG"][str(z)]["mean"]
                eb = models["0.08"]["EG"][str(z)]["mean"]
                for n, col, tag, dy in ((ea, A, "A", -78), (eb, B, "B", 77)):
                    x = xx(n)
                    line(d, [(x, y), (x, y + dy * 0.5)], col, 6)
                    label(d, x, y + dy, tag, 50, col, "mono", "mm")
            for v in (0.2, 0.3, 0.4, 0.5, 0.6):
                label(d, xx(v), 1634, f"{v:.1f}", 48, MUTED, "mono", "ma")
            label(
                d,
                mx,
                1870,
                "Gold: reported 68% interval.  A, B: predictions at the effective redshift and pivot scale.",
                49,
            )
            label(
                d,
                mx,
                1960,
                "E_G: ACT × BOSS (2025)     BACKGROUND: PLANCK TEMPERATURE MAP",
                41,
                GOLD,
                "mono",
            )
        if i == 4:
            label(d, mx, 235, "THE EXPERIMENT TO TRY", 50, GOLD, "mono")
            label(d, mx, 525, "Does the note", 186, PAPER, "serif")
            label(d, mx, 713, "split?", 186, PAPER, "serif")
            label(d, mx, 1110, "Short-wave to long-wave growth", 66)
            label(d, mx, 1254, "1.000   Octic with GR", 65, A, "mono")
            label(
                d, mx, 1378, f"{scale_ratio:.3f}   Tuned gravity rival", 65, B, "mono"
            )
            label(
                d, mx, 1690, "Both still take the acceleration scale as an input.", 52
            )
            label(d, mx, 1938, "WEBB IMAGE    NASA, ESA, CSA, STScI", 43, GOLD, "mono")
        ink.save(base / f"ink-{i}.png")
        if i == 0:
            Image.alpha_composite(back.convert("RGBA"), ink).convert("RGB").resize(
                (1280, 720)
            ).save(root / "public/gravity-afterword.jpg", quality=92)


def render(root, out):
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    pub = root / "public"
    rows = []
    for i, (start, end) in enumerate(zip(TIMES, TIMES[1:])):
        n = (end - start) * 24
        zoom = f"1.035+0.032*on/{n}" if i % 2 == 0 else f"1.07-0.033*on/{n}"
        if i in (1, 2, 3):
            zoom = (
                "1"  # A locked frame makes the moving probes and measured sky legible.
            )
        pan = f"zoompan=z='{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=3840x2160:fps=24"
        graph = f"[0:v]{pan},setsar=1[sky];[1:v]format=rgba,fade=t=in:st=0:d=0.36:alpha=1[type];[sky][type]overlay=shortest=1:format=yuv420,format=yuv420p[v]"
        extra = []
        if i in (1, 2):
            # A travelling pair of lights carries the argument once the labels can be read.
            graph = graph.replace("format=yuv420p[v]", "format=yuv420p[fixed]")
            for name in ("a", "b"):
                extra.extend(
                    [
                        "-threads",
                        "1",
                        "-loop",
                        "1",
                        "-framerate",
                        "24",
                        "-i",
                        str(out / "plates" / f"orb-{name}.png"),
                    ]
                )
            f = f"clip((t-1.0)/{(end - start) - 2.0},0,1)"
            if i == 1:
                x = f"1920+1600*{f}-38"
                ya = f"951+210*{f}*{f}-38"
                yb = f"1441-135*log(1+exp(8*({f}-.46)))/4-38"
            else:
                x = f"1190+2190*{f}-38"
                fit = json.loads(
                    (root / "verification/results/gravity-bench.json").read_text()
                )
                amp = format(fit["roots"][0], ".13g")
                mod = fit["models"][amp]["scales"]
                vs = [
                    mod[str(k)]["growth"]["2.0"]["mean"]
                    for k in (0.03, 0.05, 0.08, 0.10)
                ]
                ya = str(
                    1585 - (fit["A"]["growth"]["2.0"]["mean"] - 0.68) / 0.09 * 740 - 38
                )
                ypos = [1585 - (v - 0.68) / 0.09 * 740 - 38 for v in vs]
                step = [0, 2 / 7, 5 / 7, 1]
                yb = str(ypos[0]) + "".join(
                    f"+({ypos[j + 1] - ypos[j]})*clip(({f}-{step[j]})/{step[j + 1] - step[j]},0,1)"
                    for j in range(3)
                )
            graph += f";[fixed][2:v]overlay=x='{x}':y='{ya}':shortest=1[dot];[dot][3:v]overlay=x='{x}':y='{yb}':shortest=1[v]"
        path = out / "segments" / f"weight-{i}.mp4"
        subprocess.run(
            [
                ff,
                "-nostdin",
                "-y",
                "-v",
                "error",
                "-filter_complex_threads",
                "2",
                "-i",
                str(out / "plates" / f"background-{i}.jpg"),
                "-loop",
                "1",
                "-framerate",
                "24",
                "-i",
                str(out / "plates" / f"ink-{i}.png"),
                *extra,
                "-filter_complex",
                graph,
                "-map",
                "[v]",
                "-frames:v",
                str(n),
                "-c:v",
                "libx264",
                "-threads",
                "4",
                "-preset",
                "fast",
                "-crf",
                "20",
                "-maxrate",
                "4850k",
                "-bufsize",
                "9700k",
                "-pix_fmt",
                "yuv420p",
                str(path),
            ],
            check=True,
        )
        rows.append(f"file '{path.resolve()}'")
    index = out / "gravity-concat.txt"
    index.write_text("\n".join(rows) + "\n")
    dest = pub / "gravity-afterword.mp4"
    subprocess.run(
        [
            ff,
            "-nostdin",
            "-y",
            "-v",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(index),
            "-i",
            str(out / "gravity.wav"),
            "-i",
            str(pub / "gravity-afterword.vtt"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map",
            "2:s",
            "-c:s",
            "mov_text",
            "-metadata:s:s:0",
            "language=eng",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        check=True,
    )
    subprocess.run(
        [
            ff,
            "-nostdin",
            "-y",
            "-v",
            "error",
            "-i",
            str(dest),
            "-vf",
            "scale=1280:720:flags=lanczos",
            "-c:v",
            "libx264",
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-map",
            "0:s",
            "-c:s",
            "copy",
            "-threads",
            "4",
            "-preset",
            "fast",
            "-crf",
            "21",
            "-maxrate",
            "1180k",
            "-bufsize",
            "2360k",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(pub / "gravity-afterword-720p.mp4"),
        ],
        check=True,
    )
    print(
        "FILM",
        *(p.stat().st_size for p in (dest, pub / "gravity-afterword-720p.mp4")),
        flush=True,
    )


if __name__ == "__main__":
    root, archive, out = map(Path, sys.argv[1:])
    prepare(root, archive, out)
    render(root, out)
