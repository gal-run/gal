"""Compose a Full HD observatory cut from Cycles photography and a physical matter field."""

import argparse
from functools import lru_cache
from pathlib import Path
import json
import subprocess
import tempfile
import time
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import imageio_ffmpeg
from growth_instrument_film import Film, font, ROOT, CREAM, COPPER, TURQUOISE
from film_audio import write_score
from film_stage import camera, ease

W, H, FPS, SECONDS = 1920, 1080, 24, 56


@lru_cache(maxsize=16)
def load_image(path):
    with Image.open(path) as im:
        return im.convert("RGB")


def native(im, zoom=1, centre=(0.5, 0.5)):
    w, h = im.size
    half_w = min(w, h * W / H) / (2 * zoom)
    half_h = half_w * H / W
    x = half_w + (w - 2 * half_w) * centre[0]
    y = half_h + (h - 2 * half_h) * centre[1]
    return im.resize(
        (W, H),
        Image.Resampling.BICUBIC,
        box=(x - half_w, y - half_h, x + half_w, y + half_h),
    )


@lru_cache(maxsize=4)
def shading(kind):
    y, x = np.ogrid[:H, :W]
    if kind == "opening":
        al = 157 * np.exp(
            -(((x - 0.18 * W) / (0.66 * W)) ** 2) - ((y - 0.77 * H) / (0.40 * H)) ** 2
        )
    elif kind == "footer":
        al = 191 * np.clip((y / H - 0.59) / 0.41, 0, 1) * np.ones((1, W))
    elif kind == "labels":
        al = 168 * (
            np.exp(
                -(((x - 0.13 * W) / (0.20 * W)) ** 2)
                - ((y - 0.19 * H) / (0.17 * H)) ** 2
            )
            + np.exp(
                -(((x - 0.84 * W) / (0.23 * W)) ** 2)
                - ((y - 0.79 * H) / (0.20 * H)) ** 2
            )
        )
    else:
        al = 187 * (1 - 0.48 * x / W) * (0.72 + 0.28 * y / H)
    return Image.fromarray(np.clip(al, 0, 230).astype(np.uint8))


def shade(im, kind):
    return Image.composite(Image.new("RGB", im.size, (6, 13, 19)), im, shading(kind))


def put(d, xy, txt, size, face="sans", color=CREAM, anchor="la"):
    d.text(xy, txt, font=font(face, size), fill=color, anchor=anchor)


def small(d, xy, txt, color=CREAM):
    x, y = xy
    f = font("mono", 18)
    for letter in txt:
        d.text((x, y), letter, font=f, fill=color, anchor="la")
        x += f.getlength(letter) + 1.9


def note(im, kicker, line):
    im = shade(im, "footer")
    d = ImageDraw.Draw(im)
    small(d, (96, 879), kicker, COPPER)
    put(d, (92, 922), line, 62, "serif")
    return im


def stereo_score(path):
    rate = 48000
    with tempfile.TemporaryDirectory() as temp:
        f = Path(temp) / "original.wav"
        write_score(f)
        with wave.open(str(f)) as w:
            original = (
                np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)
                / 32768
            )
    s = np.zeros((SECONDS * rate, 2))
    s[: 37 * rate] = original[: 37 * rate]
    s[48 * rate :] = original[37 * rate :]
    t = np.arange(11 * rate) / rate
    fade = np.minimum(1, t / 0.75) * np.minimum(1, (11 - t) / 0.9)
    cloud = np.zeros((len(t), 2))
    for i, (hz, level, pan) in enumerate(
        (
            (73.416, 0.083, -0.16),
            (110.0, 0.041, 0.27),
            (146.83, 0.040, -0.46),
            (220.0, 0.023, 0.44),
            (293.66, 0.013, 0.12),
        )
    ):
        swell = 0.42 + 0.58 * np.sin(np.pi * (t / (13 + i) + 0.03 * i)) ** 2
        v = (
            (
                np.sin(2 * np.pi * hz * t + 0.022 * np.sin(2 * np.pi * 1.26 * t))
                + 0.12 * np.sin(2 * np.pi * (2 * hz + 0.14) * t)
            )
            * swell
            * level
        )
        cloud += v[:, None] * np.array(
            [np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]
        )
    for start, hz, pan in (
        (1.0, 220.0, -0.35),
        (3.4, 293.66, 0.33),
        (5.5, 329.63, -0.4),
        (7.8, 293.66, 0.4),
    ):
        n = t - start
        hit = np.where(
            n >= 0,
            0.047
            * (1 - np.exp(-np.maximum(n, 0) * 85))
            * np.exp(-np.maximum(n, 0) / 1.25)
            * np.sin(2 * np.pi * hz * n),
            0,
        )
        cloud += hit[:, None] * np.array([1 - pan, 1 + pan]) * 0.60
    s[37 * rate : 48 * rate] = cloud * fade[:, None]
    k = int(0.14 * rate)
    s[37 * rate - k : 37 * rate] *= np.linspace(1, 0, k)[:, None]
    s[48 * rate : 48 * rate + k] *= np.linspace(0, 1, k)[:, None]
    # First rim glint blooms into the existing piano. No voice is synthesized.
    t = np.arange(int(1.8 * rate)) / rate
    ping = (
        0.045
        * (1 - np.exp(-t * 36))
        * np.exp(-t * 2.8)
        * (np.sin(2 * np.pi * 439 * t) + 0.29 * np.sin(2 * np.pi * 877.2 * t))
    )
    s[: len(ping)] += ping[:, None] * np.array([0.75, 0.53])
    peak = np.max(np.abs(s))
    if peak > 0.88:
        s *= 0.88 / peak
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.rint(s * 32767).astype("<i2").tobytes())


class Observatory:
    def __init__(self, assets, follow=False):
        self.follow = follow
        self.assets = assets
        self.original = Film()
        self.g = self.original.curves
        self.metadata = json.loads((assets / "stage/set.json").read_text())
        self.photo = self.original.image
        self.sky_still = load_image(ROOT / "public/growth-response.webp")
        self.base_web = load_image(ROOT / "public/growth-octic.webp")

    def shot(self, name, n):
        path = self.assets / name / f"{n:04d}.png"
        while self.follow and not path.is_file():
            time.sleep(0.35)
        return load_image(path)

    def project(self, frame, points):
        eye, aim, fov = self.metadata["camera"][str(frame)]
        vp = camera(eye, aim, fov, W / H)
        points = np.asarray(points)
        four = np.column_stack((points, np.ones(len(points))))
        clip = four @ vp.T
        ndc = clip[:, :2] / clip[:, 3, None]
        return np.column_stack(((ndc[:, 0] + 1) * W / 2, (1 - ndc[:, 1]) * H / 2))

    def opening(self, t):
        ring = native(self.shot("clean-plates", 468))
        u = ease(min(1, t / 7.2))
        galaxy = native(self.photo, 1.29 - 0.20 * u, (0.52, 0.49))
        if t < 2.42:
            x, y, z = self.metadata["anchor"]
            angles = np.linspace(0, 2 * np.pi, 96)
            points = [
                (x - 0.097, y + 0.357 * np.cos(a), z + 0.357 * np.sin(a))
                for a in angles
            ]
            screen = self.project(468, points)
            center = screen.mean(axis=0)
            opening = ease((t - 1.04) / 1.36)
            screen = center + (screen - center) * (1 + 8 * opening)
            alpha = Image.new("L", (W, H), 0)
            d = ImageDraw.Draw(alpha)
            d.polygon(
                [tuple(v) for v in screen], fill=round(255 * ease((t + 0.1) / 0.76))
            )
            ring = Image.composite(
                galaxy,
                ring,
                alpha.filter(ImageFilter.GaussianBlur(1.4 + opening * 3.0)),
            )
            if t < 1.65:
                d = ImageDraw.Draw(ring)
                small(d, (84, 61), "IMAGINED COSMOS")
                return ring
            im = Image.blend(ring, galaxy, ease((t - 1.86) / 0.56))
        else:
            im = galaxy
        im = shade(im, "opening")
        d = ImageDraw.Draw(im)
        small(d, (88, 68), "M74   /   JAMES WEBB SPACE TELESCOPE")
        if t >= 2.03:
            layer = Image.new("RGBA", im.size)
            ld = ImageDraw.Draw(layer)
            put(ld, (98, 650), "“I want to solve dark energy", 91, "serif")
            put(ld, (98, 748), "from a software perspective”", 91, "serif")
            small(ld, (105, 913), "SHAY")
            level = ease((t - 2.03) / 0.50)
            if level < 1:
                layer.putalpha(layer.getchannel("A").point(lambda k: round(k * level)))
            im.paste(layer, (0, 0), layer)
        return im

    def endpoints(self, im):
        im = shade(im, "labels")
        d = ImageDraw.Draw(im)
        ends = self.project(792, self.metadata["ends"])
        coords = [(91, 109), (1404, 730)]
        for i, (end, (x, y), color, series) in enumerate(
            zip(ends, coords, (COPPER, TURQUOISE), self.g)
        ):
            ex, ey = map(float, end)
            edge = (x + 325, y + 74) if i == 0 else (x - 15, y + 66)
            knee = (ex - 57, ey - 67) if i == 0 else (ex + 70, ey + 62)
            d.line([edge, knee, (ex, ey)], fill=(32, 40, 36), width=5)
            d.line([edge, knee, (ex, ey)], fill=color, width=2)
            d.ellipse((ex - 5, ey - 5, ex + 5, ey + 5), fill=color)
            small(d, (x, y), "OCTIC  /  GR" if i == 0 else "ALTERED CLUSTERING", color)
            put(d, (x - 2, y + 27), f"{series[-1]:.4f}", 76, "serif", CREAM)
        d = ImageDraw.Draw(im)
        put(d, (82, 999), "Conditional mean of fσ₈(z) / fσ₈(0.10)", 26)
        return im

    def field(self, t):
        i = min(263, int(round((t - 37) * 24)))
        im = load_image(self.assets / "webframes" / f"{i:04d}.jpg").resize(
            (W, H), Image.Resampling.LANCZOS
        )
        d = ImageDraw.Draw(im)
        small(d, (86, 62), "SIMULATED MATTER  /  z = 0.35")
        if t < 41.85:
            im = note(
                im,
                "240 Mpc/h   /   FIXED MODEL PARAMETERS",
                "The same initial matter field evolves under two histories.",
            )
        else:
            u = ease((t - 42) / 3)
            edge = round(W * (1.01 - 1.02 * u))
            if 0 < edge < W:
                d.line((edge, 0, edge, H), fill=(224, 211, 175), width=2)
            im = shade(im, "footer")
            d = ImageDraw.Draw(im)
            small(d, (84, 862), "SAME CAMERA   /   SAME EXPOSURE")
            if edge > 460:
                put(d, (80, 912), "Evolving density", 53, "serif")
                small(d, (84, 997), "GENERAL RELATIVITY", COPPER)
            if edge < W - 535:
                put(d, (W - 80, 912), "Constant density", 53, "serif", anchor="ra")
                put(
                    d,
                    (W - 82, 992),
                    "Altered clustering",
                    31,
                    "sans",
                    COPPER,
                    anchor="ra",
                )
        return im

    def frame(self, n):
        t = n / 24
        if t < 7.2:
            return self.opening(t)
        if t < 12:
            return native(self.original.measured(6.6 + (t - 7.2) * 5.4 / 4.8))
        if t < 17:
            im = native(
                self.shot("clean-plates", 336),
                1 + 0.055 * ease((t - 12) / 5),
                (0.56, 0.53),
            )
            return note(
                im, "GROWTH OF STRUCTURE", "Can two histories give the same answer?"
            )
        if t < 23:
            im = native(
                self.shot("clean-plates", 468),
                1 + 0.045 * ease((t - 17) / 6),
                (0.39, 0.48),
            )
            return note(
                im,
                "REDSHIFT  0.35   /   GROWTH RATIO  1.0456",
                "We tuned one model to match the other here.",
            )
        if t < 29:
            im = native(self.shot("clean-motion", n))
            d = ImageDraw.Draw(im)
            z = 0.35 + 1.65 * ease((t - 23) / 6)
            small(d, (80, 73), "LOOKING FARTHER BACK")
            put(d, (76, 106), f"z  {z:.2f}", 46, "serif")
            return im
        if t < 37:
            if n < 714:
                im = native(self.shot("clean-plates", 696))
            elif n <= 765:
                im = native(self.shot("clean-motion", n))
            else:
                im = native(self.shot("clean-plates", 792))
            if t < 31.98:
                return note(im, "REDSHIFT  2.00", "Read the two forecasts.")
            return self.endpoints(im)
        if t < 48:
            return self.field(t)
        im = shade(native(self.sky_still, 1 + 0.07 * ease((t - 48) / 8)), "end")
        d = ImageDraw.Draw(im)
        small(d, (95, 95), "IMAGINED COSMOS")
        put(d, (88, 283), "Which history fits", 107, "serif")
        put(d, (88, 402), "our universe?", 107, "serif")
        put(
            d,
            (98, 615),
            "Measure growth at both redshifts and account for their shared uncertainty.",
            36,
        )
        put(
            d,
            (98, 693),
            "The cause of cosmic acceleration remains open.",
            32,
            "serif",
            COPPER,
        )
        put(
            d,
            (98, 924),
            "M74 photograph: ESA/Webb, NASA & CSA, J. Lee and the PHANGS-JWST Team. Acknowledgement: J. Schmidt.",
            21,
        )
        put(
            d,
            (98, 966),
            "CC BY 4.0 · cropped and graded. Original instrument, simulations and stereo score by Imagined Cosmos.",
            20,
        )
        return im


def encode(source, path):
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "observatory.wav"
        stereo_score(wav)
        cmd = [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{W}x{H}",
            "-r",
            str(FPS),
            "-i",
            "pipe:0",
            "-i",
            str(wav),
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-threads",
            "3",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=One Ring, Two Histories — Observatory Cut",
            str(path),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            for n in range(SECONDS * FPS):
                proc.stdin.write(source.frame(n).tobytes())
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("Film encoder failed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("assets", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument(
        "--follow",
        action="store_true",
        help="Read exposures as the renderer and denoiser finish them.",
    )
    args = ap.parse_args()
    encode(Observatory(args.assets, args.follow), args.output)
