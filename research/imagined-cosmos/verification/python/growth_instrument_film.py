"""Render 'One Ring, Two Histories' from the archived image and the paper's result tables."""

import argparse
from functools import lru_cache
import json
import os
from pathlib import Path
import subprocess
import tempfile

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from film_audio import DURATION, write_score
from film_geometry import path_point
from film_stage import Stage, ease

ROOT = Path(__file__).resolve().parents[2]
W, H, FPS = 1440, 810, 24
INK = (30, 45, 46)
PAPER = (226, 215, 190)
CREAM = (246, 233, 206)
TURQUOISE = (115, 225, 211)
COPPER = (255, 181, 122)


@lru_cache(maxsize=100)
def font(face, size):
    folder = Path(os.environ.get("FILM_DEJAVU", "/usr/share/fonts/truetype/dejavu"))
    if face == "serif" and "FILM_SERIF" in os.environ:
        filename = Path(os.environ["FILM_SERIF"])
    else:
        filename = folder / (
            {"serif": "DejaVuSerif", "sans": "DejaVuSans", "mono": "DejaVuSansMono"}[
                face
            ]
            + ".ttf"
        )
    return ImageFont.truetype(str(filename), size)


def label(d, xy, text, size=19, face="sans", color=CREAM, anchor="la"):
    d.text(
        tuple(xy),
        text,
        font=font(face, size),
        fill=color,
        anchor=anchor,
        stroke_width=0,
    )


def texture():
    rng = np.random.default_rng(74)
    y, x = np.mgrid[0:H, 0:W]
    fibres = rng.normal(0, 1.35, (H, W)) + 1.1 * np.sin(y * 0.13 + np.sin(x * 0.10))
    light = (
        6
        - 8 * ((x / W - 0.45) ** 2 + (y / H - 0.2) ** 2)
        - 3 * np.exp(-abs(x - W * 0.65) / 9)
    )
    rgb = np.clip(np.array(PAPER)[None, None, :] + (fibres + light)[:, :, None], 0, 255)
    return Image.fromarray(rgb.astype("uint8"))


def shade(im, direction="bottom"):
    if direction == "bottom":
        alpha = np.interp(
            np.arange(H), [0, H * 0.45, H * 0.75, H], [0, 0, 100, 222]
        ).astype("uint8")
        mask = Image.fromarray(np.repeat(alpha[:, None], W, axis=1))
    else:
        alpha = np.interp(
            np.arange(W), [0, W * 0.16, W * 0.45, W * 0.86, W], [155, 125, 55, 0, 0]
        ).astype("uint8")
        mask = Image.fromarray(np.repeat(alpha[None, :], H, axis=0))
    return Image.composite(Image.new("RGB", im.size, (8, 16, 20)), im, mask)


def letter(d, x, y, text, spacing=3, size=17, color=INK):
    f = font("mono", size)
    for ch in text:
        d.text((x, y), ch, font=f, fill=color, anchor="la")
        x += f.getlength(ch) + spacing


class Film:
    def __init__(self):
        data = json.loads(
            (ROOT / "verification/results/growth-response.json").read_text()
        )
        survey = json.loads(
            (ROOT / "verification/results/survey-prediction.json").read_text()
        )
        self.obs = next(
            r
            for r in survey["observations"]
            if r["kind"] == "DM_over_rs" and r["z"] == 0.51
        )
        self.z = data["targets"]
        vr = data["variants"]["0.5"]
        self.curves = [vr["octic_GR"], vr["reference_with_response"]]
        self.image = Image.open(ROOT / "whitepaper/figures/m74-webb.webp").convert(
            "RGB"
        )
        self.paper = texture()
        self.prepare_sky_field()
        self.plate = self.make_observation()
        self.finish = self.make_finish()
        self.scene = Stage(W, H, self.z, self.curves, font)

    def prepare_sky_field(self):
        # A constructed angular catalogue illustrates pair counting; the measured
        # distance and its uncertainty come only from the archived survey row.
        centre = np.array([1086.0, 437.0])
        self.sky_anchors = [
            centre + shift for shift in ([-42, -8], [35, -11], [-5, 36])
        ]
        rng = np.random.default_rng(510)
        phi = rng.uniform(0, 2 * np.pi, 230)
        r = 144 * np.sqrt(rng.random(230))
        dots = np.column_stack(
            [centre[0] + r * np.cos(phi), centre[1] + r * np.sin(phi)]
        )
        self.sky_pairs = []
        for i, anchor in enumerate(self.sky_anchors):
            angles = np.array([0.24, 1.48, 2.83, 4.15, 5.45]) + i * 0.24
            pairs = anchor + 67 * np.column_stack((np.cos(angles), np.sin(angles)))
            self.sky_pairs.append(pairs)
            dots = np.vstack((dots, pairs, anchor))
        self.sky_base = Image.new("RGBA", (330, 330))
        d = ImageDraw.Draw(self.sky_base)
        origin = centre - 165
        d.ellipse((13, 13, 317, 317), fill=(38, 58, 58), outline=(113, 91, 65), width=6)
        d.ellipse((21, 21, 309, 309), outline=(122, 134, 111), width=1)
        for i, (xx, yy) in enumerate(dots - origin):
            rr = 2 if i % 8 == 0 else 1
            d.ellipse(
                (xx - rr, yy - rr, xx + rr, yy + rr),
                fill=(201, 199, 159) if i % 3 else (141, 169, 158),
            )
        self.sky_origin = tuple(map(int, origin))

    def pair_illustration(self, im, t):
        im.paste(self.sky_base, self.sky_origin, self.sky_base)
        d = ImageDraw.Draw(im)
        beat = np.clip((t - 6.65) / 1.58, 0, 2.999)
        index = int(beat)
        phase = ease(min(1, (beat - index) * 1.75))
        x, y = self.sky_anchors[index]
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 189, 133))
        radius = 6 + 61 * phase
        d.ellipse(
            (x - radius, y - radius, x + radius, y + radius),
            outline=(217, 174, 122),
            width=2,
        )
        if phase > 0.93:
            for xx, yy in self.sky_pairs[index]:
                d.line((x, y, xx, yy), fill=(120, 146, 129), width=1)
                d.ellipse(
                    (xx - 4, yy - 4, xx + 4, yy + 4), outline=(255, 210, 147), width=2
                )
        label(d, (1086, 595), "Galaxy pairs · schematic", 19, "mono", INK, "ma")

    def make_observation(self):
        im = self.paper.copy()
        d = ImageDraw.Draw(im)
        d.line((94, 103, 1345, 103), fill=(91, 97, 83), width=2)
        letter(d, 96, 66, "DESI  /  DATA RELEASE 2", 2, 18)
        label(d, (1344, 68), "DISTANCE     /     z = 0.510", 19, "mono", INK, "ra")
        label(d, (94, 146), "A distance on the sky", 83, "serif", INK)
        label(
            d,
            (97, 237),
            "Galaxy clustering measures distance. Growth gives us a second test.",
            28,
            "sans",
            INK,
        )
        mid = self.obs["value"]
        sig = self.obs["sigma"]
        label(d, (90, 336), f"{mid:.3f}", 113, "serif", INK)
        label(d, (454, 373), f"± {sig:.3f}", 60, "serif", (115, 74, 50))
        label(
            d,
            (100, 474),
            "D_M / r_d     ·     reported 1σ uncertainty",
            23,
            "mono",
            INK,
        )

        def pos(v):
            return 100 + (v - 13.0) * 1130

        y = 643
        d.line((100, y, 1344, y), fill=INK, width=2)
        for i in range(23):
            v = 13 + i * 0.05
            x = pos(v)
            d.line((x, y, x, y + (19 if i % 4 == 0 else 9)), fill=INK, width=2)
            if i % 4 == 0:
                label(d, (x, y + 27), f"{v:.1f}", 19, "mono", INK, "ma")
        d.line((97, 732, 1345, 732), fill=(130, 132, 113), width=1)
        label(d, (97, 750), "BARYON ACOUSTIC OSCILLATIONS", 17, "mono", INK)
        label(
            d,
            (1345, 750),
            "DESI COLLABORATION  /  PHYSICAL REVIEW D",
            17,
            "mono",
            INK,
            "ra",
        )
        return im

    def measured(self, t):
        im = self.plate.copy()
        d = ImageDraw.Draw(im)
        z = self.obs["value"]
        sig = self.obs["sigma"]
        u = ease((t - 6.65) / 1.18)
        x = 100 + (z - 13) * 1130
        half = 1130 * sig * u
        y = 620
        col = (151, 74, 39)
        d.line((x - half, y, x + half, y), fill=col, width=6)
        for xx in (x - half, x + half):
            d.line((xx, y - 19, xx, y + 15), fill=col, width=3)
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=INK)
        self.pair_illustration(im, t)
        return im

    def make_finish(self):
        im = self.paper.copy()
        d = ImageDraw.Draw(im)
        letter(d, 90, 68, "IMAGINED COSMOS", 4, 23)
        d.line((91, 119, 1349, 119), fill=INK, width=2)
        label(d, (89, 173), "Which history fits", 91, "serif", INK)
        label(d, (90, 267), "our universe?", 91, "serif", INK)
        label(
            d,
            (95, 408),
            "Measure growth at both redshifts and model their shared uncertainty.",
            32,
            "sans",
            INK,
        )
        label(
            d,
            (96, 466),
            "The cause of cosmic acceleration remains open.",
            29,
            "sans",
            (111, 69, 47),
        )
        d.line((92, 590, 1347, 590), fill=(122, 129, 111), width=1)
        label(
            d,
            (94, 619),
            "Opening photograph  ·  M74 in mid-infrared light",
            24,
            "serif",
            INK,
        )
        label(
            d,
            (94, 662),
            "ESA/Webb, NASA & CSA, J. Lee and the PHANGS-JWST Team. Acknowledgement: J. Schmidt.",
            19,
            "sans",
            INK,
        )
        label(
            d,
            (94, 695),
            "CC BY 4.0  ·  cropped, scaled and graded.  Project science, instrument and score: Imagined Cosmos.",
            18,
            "sans",
            INK,
        )
        return im

    def opening(self, t):
        w, h = self.image.size
        u = ease(t / 6.6)
        width = w * (0.68 + 0.29 * u)
        height = width * H / W
        cx = w * (0.53 - 0.03 * u)
        cy = h * 0.49
        im = self.image.resize(
            (W, H),
            Image.Resampling.BICUBIC,
            box=(cx - width / 2, cy - height / 2, cx + width / 2, cy + height / 2),
        )
        im = shade(shade(im, "left"))
        d = ImageDraw.Draw(im)
        letter(d, 74, 65, "M74   /   WEBB", 2, 18, CREAM)
        if t > 0.6:
            words = Image.new("RGBA", im.size)
            a = ImageDraw.Draw(words)
            label(a, (78, 487), "“I want to solve dark energy", 69, "serif")
            label(a, (78, 564), "from a software perspective”", 69, "serif")
            letter(a, 83, 689, "SHAY", 3, 19, CREAM)
            fac = ease((t - 0.6) / 0.74)
            if fac < 1:
                words.putalpha(words.getchannel("A").point(lambda k: round(k * fac)))
            im.paste(words, (0, 0), words)
        return im

    def overlay_caption(self, im, small, big):
        im = shade(im)
        d = ImageDraw.Draw(im)
        letter(d, 74, 633, small, 2, 17, COPPER)
        label(d, (72, 673), big, 47, "serif")
        return im

    def endpoint(self, im, project, t):
        # Leaders terminate at the actual projected 3D endpoints even while the camera moves.
        if t < 31.96:
            return self.overlay_caption(
                im, "REDSHIFT  2.00", "Bring the jaws to the two forecasts."
            )
        d = ImageDraw.Draw(im)
        for i, (series, color) in enumerate(zip(self.curves, (COPPER, TURQUOISE))):
            end = project(path_point(2.0, self.z, series))
            if i == 0:
                x, y = 68, 94
                right = 454
                line = [end, (end[0] - 58, end[1] - 64), (right, y + 55)]
            else:
                x, y = 963, 537
                right = 1372
                line = [end, (end[0] + 53, end[1] + 53), (x, y + 64)]
            d.line(line, fill=(22, 32, 31), width=6)
            d.line(line, fill=color, width=2)
            d.ellipse([end[0] - 5, end[1] - 5, end[0] + 5, end[1] + 5], fill=color)
            d.rectangle((x, y, right, y + 127), fill=(17, 36, 38))
            d.rectangle((x, y, x + 5, y + 127), fill=color)
            label(
                d,
                (x + 18, y + 14),
                "Evolving density · GR"
                if i == 0
                else "Constant density · altered growth",
                21,
                "sans",
                CREAM,
            )
            label(d, (x + 19, y + 48), f"{series[-1]:.4f}", 57, "serif", color)
        label(d, (63, 746), "Forecast means  ·  fσ₈(z) / fσ₈(0.10)", 23, "sans", CREAM)
        return im

    def frame(self, t):
        if t < 6.6:
            return self.opening(t)
        if t < 12:
            return self.measured(t)
        if t >= 37:
            im = self.finish.copy()
            d = ImageDraw.Draw(im)
            u = ease((t - 37.2) / 1.6)
            letter(d, 889, 194, "PROPOSED GROWTH MEASUREMENTS", 1, 15, INK)
            x1, x2, y = 931, 1277, 303
            d.line((x1, y, x1 + (x2 - x1) * u, y), fill=(128, 132, 113), width=2)
            for xx, z, enter in ((x1, 0.35, 0.0), (x2, 2.0, 0.53)):
                r = 14 * ease((u - enter) / (0.46 if enter else 0.45))
                if r > 0:
                    d.ellipse(
                        (xx - r, y - r, xx + r, y + r), fill=PAPER, outline=INK, width=3
                    )
                    label(d, (xx, y + 33), f"z = {z:.2f}", 21, "mono", INK, "ma")
            return im
        im, project = self.scene.frame(t)
        if t < 17:
            return self.overlay_caption(
                im, "CONDITIONAL FORECASTS", "Two predictions for how structure grows."
            )
        if t < 23:
            return self.overlay_caption(
                im,
                f"REDSHIFT  0.35    /    GROWTH RATIO  {self.curves[0][0]:.4f}",
                "One model was tuned to match the other here.",
            )
        if t < 29:
            d = ImageDraw.Draw(im)
            z = 0.35 + 1.65 * ease((t - 23) / 6)
            d.rectangle((65, 68, 421, 144), fill=(17, 36, 38))
            letter(d, 79, 116, "LOOKING FARTHER BACK", 1, 14, COPPER)
            label(d, (78, 77), f"Redshift   {z:.2f}", 22, "mono")
            return im
        return self.endpoint(im, project, t)


def write_movie(film, output):
    with tempfile.TemporaryDirectory() as tmp:
        sound = Path(tmp) / "instrument.wav"
        write_score(sound)
        cmd = [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-hide_banner",
            "-loglevel",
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
            str(sound),
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "19",
            "-pix_fmt",
            "yuv420p",
            "-threads",
            "1",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=One Ring, Two Histories — Imagined Cosmos",
            str(output),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            for i in range(round(FPS * DURATION)):
                proc.stdin.write(film.frame(i / FPS).tobytes())
        finally:
            proc.stdin.close()
            status = proc.wait()
        if status:
            raise RuntimeError(f"FFmpeg exited {status}")


def screening_page():
    response = json.loads(
        (ROOT / "verification/results/growth-response.json").read_text()
    )
    survey = json.loads(
        (ROOT / "verification/results/survey-prediction.json").read_text()
    )
    obs = next(
        r
        for r in survey["observations"]
        if r["kind"] == "DM_over_rs" and r["z"] == 0.51
    )
    v = response["variants"]["0.5"]
    nodes = list(zip(response["targets"], v["octic_GR"], v["reference_with_response"]))
    template = (ROOT / "whitepaper/figures/growth-instrument.template.html").read_text()
    for key, value in [
        ("__DISTANCE__", f"{obs['value']:.3f}"),
        ("__SIGMA__", f"{obs['sigma']:.3f}"),
        ("__OCTIC__", f"{nodes[-1][1]:.4f}"),
        ("__CONSTANT__", f"{nodes[-1][2]:.4f}"),
        ("__NODES__", json.dumps(nodes, separators=(",", ":"))),
    ]:
        template = template.replace(key, value)
    return template


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movie", type=Path)
    parser.add_argument("--proof", type=Path)
    parser.add_argument(
        "--screening",
        type=Path,
        help="Write the standalone interactive screening page.",
    )
    args = parser.parse_args()
    if args.screening:
        args.screening.write_text(screening_page())
        if not (args.movie or args.proof):
            return
    if not (args.movie or args.proof):
        parser.error("Specify --movie or --proof.")
    film = Film()
    if args.proof:
        sheet = Image.new("RGB", (960, 810), (10, 14, 14))
        for i, t in enumerate([4.0, 9.0, 14.4, 20.0, 26.0, 30.2, 33.0, 40.0]):
            shot = film.frame(t)
            shot.thumbnail((320, 270))
            sheet.paste(shot, ((i % 3) * 320, (i // 3) * 270 + 34))
        sheet.save(args.proof, quality=87)
    if args.movie:
        write_movie(film, args.movie)


if __name__ == "__main__":
    main()
