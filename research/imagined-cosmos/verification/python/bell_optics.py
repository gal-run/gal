"""Native UHD optical lettering, photometric washes and macro instrument engraving."""

from functools import lru_cache
from pathlib import Path
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 3840, 2160
BG = (9, 15, 21)
WHITE = (246, 240, 223)
BRASS = (251, 183, 91)
ICE = (133, 225, 233)
CORAL = (252, 143, 113)
SILVER = (177, 195, 201)
LINE = (73, 92, 98)
T = 2 * math.pi


def clamp(x):
    return max(0.0, min(1.0, float(x)))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def mix(a, b, u):
    return tuple(round(i + (j - i) * clamp(u)) for i, j in zip(a, b))


def pixels(points):
    return [(round(x * S), round(y * S)) for x, y in points]


@lru_cache(maxsize=180)
def face(style, size):
    d = Path("/usr/share/fonts/truetype/dejavu")
    options = {
        "head": [os.environ.get("FILM_SERIF", ""), str(d / "DejaVuSerif.ttf")],
        "body": [str(d / "DejaVuSans.ttf")],
        "mono": [str(d / "DejaVuSansMono.ttf")],
        "italic": [
            str(
                Path(os.environ.get("FILM_SERIF", "")).with_name(
                    "STIXGeneralItalic.ttf"
                )
            )
            if os.environ.get("FILM_SERIF")
            else "",
            str(d / "DejaVuSerif-Italic.ttf"),
            "/usr/share/fonts/truetype/liberation2/LiberationSerif-Italic.ttf",
            str(d / "DejaVuSerif.ttf"),
        ],
        "bold": [str(d / "DejaVuSans-Bold.ttf")],
    }
    path = next(Path(p) for p in options[style] if p and Path(p).is_file())
    return ImageFont.truetype(str(path), round(size * S))


class Ink:
    def __init__(self, image):
        self.image = image
        self.d = ImageDraw.Draw(image)

    def type(self, x, y, words, size, style="body", colour=WHITE, anchor="la"):
        self.d.text(
            (round(x * S), round(y * S)),
            words,
            font=face(style, size),
            fill=colour,
            anchor=anchor,
        )

    def rule(self, points, colour=LINE, width=1):
        pts = pixels(points)
        if len(pts) > 1:
            self.d.line(pts, colour, max(1, round(width * S)), joint="curve")

    def dot(self, x, y, r, colour, outline=False, width=1):
        bounds = (
            round((x - r) * S),
            round((y - r) * S),
            round((x + r) * S),
            round((y + r) * S),
        )
        if outline:
            self.d.ellipse(bounds, outline=colour, width=max(1, round(width * S)))
        else:
            self.d.ellipse(bounds, fill=colour)

    def polygon(self, points, colour):
        self.d.polygon(pixels(points), fill=colour)

    def box(self, x, y, u, v, colour):
        self.d.rectangle(
            (round(x * S), round(y * S), round(u * S), round(v * S)), fill=colour
        )

    def arc(self, cx, cy, rx, ry, a, b, colour, width=1, n=140):
        phi = np.linspace(a, b, n)
        self.rule(zip(cx + rx * np.cos(phi), cy + ry * np.sin(phi)), colour, width)

    def signature(self, x, y, label, colour=BRASS):
        self.rule([(x, y + 12), (x + 37, y + 12)], colour, 2.4)
        self.type(x + 50, y, label, 19, "mono", colour)


@lru_cache(maxsize=6)
def wash_mask(side):
    if side == "left":
        x = np.arange(W) / W
        v = np.interp(x, [0, 0.30, 0.55, 0.77, 1], [0.93, 0.83, 0.52, 0.10, 0])
        return Image.fromarray(np.uint8(v[None, :] * 255)).resize((W, H))
    if side == "right":
        return wash_mask("left").transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if side == "foot":
        y = np.arange(H) / H
        v = np.interp(y, [0, 0.50, 0.72, 0.91, 1], [0, 0, 0.26, 0.81, 0.92])
    else:
        y = np.arange(H) / H
        v = np.interp(y, [0, 0.16, 0.30, 0.48, 1], [0.89, 0.52, 0.13, 0, 0])
    return Image.fromarray(np.uint8(v[:, None] * 255)).resize((W, H))


def wash(im, side):
    im.paste((6, 12, 18), (0, 0, W, H), wash_mask(side))
    return im


@lru_cache(maxsize=2)
def surface(kind):
    # A machined dark ground, engraved at the output pixel size.
    rng = np.random.default_rng(57)
    xs = np.linspace(0, 1, W, dtype="f4")[None, :]
    ys = np.linspace(0, 1, H, dtype="f4")[:, None]
    a = 18 * np.exp(-(((xs - 0.68) / 0.38) ** 2) - ((ys - 0.39) / 0.40) ** 2) + 9 * (
        1 - ys
    )
    if kind == "warm":
        a += 12 * np.exp(-(((xs - 0.24) / 0.32) ** 2) - ((ys - 0.52) / 0.53) ** 2)
    grain = rng.normal(0, 1.1, (H, W)).astype("f4")
    planes = [
        base + a * coeff + grain
        for base, coeff in zip(
            (5, 10, 17), (0.96, 0.89, 0.69) if kind == "warm" else (0.43, 0.70, 1.02)
        )
    ]
    im = Image.fromarray(np.uint8(np.clip(np.stack(planes, axis=2), 0, 255)))
    pen = Ink(im)
    for j in range(112):
        y = rng.uniform(0, 1080)
        x = rng.uniform(-80, 1920)
        ln = rng.uniform(7, 69)
        pen.rule([(x, y), (x + ln, y - 0.22)], (34, 44, 48), 0.5)
    return im


def camera(im, zoom=1, cx=0.5, cy=0.5):
    if abs(zoom - 1) < 0.00001:
        return im.copy()
    w, h = im.size
    nw = w / zoom
    nh = h / zoom
    l = (w - nw) * clamp(cx)
    t = (h - nh) * clamp(cy)
    return im.resize((W, H), Image.Resampling.BILINEAR, box=(l, t, l + nw, t + nh))


def iris(im, other, x, y, radius):
    if radius <= 0:
        return im
    if radius > 2240:
        return other.copy()
    mask = Image.new("L", (W, H))
    p = Ink(mask)
    p.dot(x, y, radius, 255)
    im.paste(other, (0, 0), mask)
    return im


def engraving(p, cx, cy, r, angle, colour=BRASS):
    xx = cx + r * np.cos(angle)
    yy = cy + r * np.sin(angle)
    p.rule([(cx, cy), (xx, yy)], colour, 2.7)
    p.dot(xx, yy, 5.3, colour)


def steel_gauge(ev):
    im = surface("cool").copy()
    p = Ink(im)
    cx, cy = 1290, 760
    for radius in (505, 500, 468, 454, 422, 364, 303, 292, 128):
        p.arc(
            cx,
            cy,
            radius,
            radius,
            math.radians(188),
            math.radians(354),
            mix(LINE, BRASS, 0.32 if radius in (500, 454) else 0.03),
            2 if radius == 500 else 1.0,
        )
    dangle = lambda sig: math.radians(-90 + sig * 44)
    p.arc(cx, cy, 448, 448, dangle(-1), dangle(1), mix(BG, ICE, 0.68), 21)
    for n in range(-35, 36):
        v = n / 20
        a = dangle(v)
        length = 29 if n % 10 == 0 else 16 if n % 5 == 0 else 7
        r1 = 491
        r2 = r1 - length
        p.rule(
            [
                (cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                (cx + r2 * math.cos(a), cy + r2 * math.sin(a)),
            ],
            SILVER if n % 5 == 0 else LINE,
            1.3,
        )
    for n, lab in ((-1, "−1σ"), (0, "DATA"), (1, "+1σ")):
        a = dangle(n)
        p.type(
            cx + 539 * math.cos(a), cy + 539 * math.sin(a), lab, 22, "mono", ICE, "mm"
        )
    p.type(cx, cy + 108, "D_M / r_d    ·    z = 0.706", 23, "mono", SILVER, "ma")
    return im


def needles(p, ev, u=1):
    cx, cy = 1290, 760
    for j, (v, col, r) in enumerate(zip(ev.means, (CORAL, ICE), (480, 420))):
        dest = (v - ev.anchor) / ev.error
        # The arms sweep from their mechanical stops into the observed uncertainty band.
        a = math.radians(-90 + 44 * ((-1.56 + j * 0.08) * (1 - u) + dest * u))
        engraving(p, cx, cy, r, a, col)
    p.dot(cx, cy, 19, (63, 66, 64))
    p.dot(cx, cy, 12, BRASS)
    p.dot(cx, cy, 5, BG)


def format_range(row, wide=False):
    return f"{row['q025' if wide else 'q16']:.3f}–{row['q975' if wide else 'q84']:.3f}"
