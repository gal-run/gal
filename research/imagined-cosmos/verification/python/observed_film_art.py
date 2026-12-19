"""Native-pixel cinematography and quantitative plots for the observational film."""

from functools import lru_cache
from pathlib import Path
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 3840, 2160
PAPER = (246, 239, 219)
MUTED = (165, 184, 188)
FAINT = (69, 89, 100)
DARK = (12, 21, 32)
GOLD = (245, 196, 119)
BLUE = (115, 189, 225)
TEAL = (123, 223, 205)
ROSE = (238, 141, 145)
LILAC = (188, 163, 231)
DEJAVU = Path("/usr/share/fonts/truetype/dejavu")
TAU = 2 * math.pi


@lru_cache(maxsize=72)
def font(kind, size):
    files = {
        "serif": os.environ.get("FILM_SERIF", str(DEJAVU / "DejaVuSerif.ttf")),
        "sans": str(DEJAVU / "DejaVuSans.ttf"),
        "mono": str(DEJAVU / "DejaVuSansMono.ttf"),
        "bold": str(DEJAVU / "DejaVuSans-Bold.ttf"),
    }
    return ImageFont.truetype(files[kind], round(size * S))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


class Pen:
    def __init__(self, im):
        self.im = im
        self.d = ImageDraw.Draw(im)

    def text(self, x, y, message, size=24, color=PAPER, kind="sans", anchor="la"):
        # The installed monospace face has no script ell. Keep the full mathematical label legible.
        if kind == "mono" and "ℓ" in str(message):
            kind = "sans"
        self.d.text(
            (round(x * S), round(y * S)),
            str(message),
            font=font(kind, size),
            fill=color,
            anchor=anchor,
            stroke_width=0,
        )

    def line(self, points, color=FAINT, width=1):
        p = [(round(x * S), round(y * S)) for x, y in points]
        if len(p) > 1:
            self.d.line(p, color, max(1, round(width * S)), joint="curve")

    def disk(self, x, y, r, color, outline=False, width=1):
        box = tuple(round(v * S) for v in (x - r, y - r, x + r, y + r))
        if outline:
            self.d.ellipse(box, outline=color, width=max(1, round(width * S)))
        else:
            self.d.ellipse(box, fill=color)

    def rect(self, x, y, u, v, color):
        self.d.rectangle(tuple(round(n * S) for n in (x, y, u, v)), fill=color)

    def lines(self, x, y, messages, size=24, color=MUTED, leading=1.42, kind="sans"):
        for i, t in enumerate(messages):
            self.text(x, y + i * size * leading, t, size, color, kind)


def wrap(message, size, width):
    rows = []
    line = ""
    for word in message.split():
        candidate = (line + " " + word).strip()
        if line and font("sans", size).getlength(candidate) > width * S:
            rows.append(line)
            line = word
        else:
            line = candidate
    if line:
        rows.append(line)
    return rows


@lru_cache(maxsize=1)
def backdrop():
    y, x = np.mgrid[:270, :480]
    v = 18 * np.exp(-(((x - 125) / 172) ** 2) - ((y - 111) / 150) ** 2)
    rgb = np.stack((5 + v * 0.46, 9 + v * 0.89, 17 + v * 1.34), axis=2)
    return Image.fromarray(rgb.astype("uint8")).resize((W, H), Image.Resampling.BICUBIC)


class Chart:
    def __init__(
        self,
        p,
        box,
        xrange,
        yrange,
        xticks,
        yticks,
        xlabel,
        ylabel,
        logx=False,
        logy=False,
    ):
        self.p = p
        self.l, self.t, self.r, self.b = box
        self.xr = xrange
        self.yr = yrange
        self.lx = logx
        self.ly = logy
        p.text(self.l, self.t - 43, ylabel, 20, MUTED)
        for v, label in yticks:
            y = self.y(v)
            p.line([(self.l, y), (self.r, y)], (46, 62, 74), 0.8)
            p.text(self.l - 12, y, label, 16, MUTED, "mono", "rm")
        for v, label in xticks:
            x = self.x(v)
            p.line([(x, self.b), (x, self.b + 6)], FAINT, 1)
            p.text(x, self.b + 12, label, 16, MUTED, "mono", "ma")
        p.line(
            [(self.l, self.t), (self.l, self.b), (self.r, self.b)], (109, 131, 141), 1
        )
        p.text(self.r, self.b + 38, xlabel, 19, MUTED, "sans", "ra")

    @staticmethod
    def norm(v, rg, log):
        a, b = rg
        if log:
            v, a, b = map(math.log10, (v, a, b))
        return (v - a) / (b - a)

    def x(self, v):
        return self.l + (self.r - self.l) * self.norm(v, self.xr, self.lx)

    def y(self, v):
        return self.b - (self.b - self.t) * self.norm(v, self.yr, self.ly)

    def scatter(self, x, y, r=2, col=GOLD):
        if self.xr[0] <= x <= self.xr[1] and self.yr[0] <= y <= self.yr[1]:
            self.p.disk(self.x(x), self.y(y), r, col)

    def error(self, x, y, down, up, col, r=4):
        px = self.x(x)
        y1 = self.y(max(self.yr[0], y - down))
        y2 = self.y(min(self.yr[1], y + up))
        self.p.line([(px, y1), (px, y2)], col, 1.2)
        for yy in [y1, y2]:
            self.p.line([(px - 3.5, yy), (px + 3.5, yy)], col, 1)
        self.scatter(x, y, r, col)

    def series(self, xs, ys, col, width=2):
        pts = [
            (self.x(x), self.y(y))
            for x, y in zip(xs, ys)
            if self.xr[0] <= x <= self.xr[1] and self.yr[0] <= y <= self.yr[1]
        ]
        self.p.line(pts, col, width)


def notes(p, head, number, unit, lines, source=None):
    x = 1260
    p.text(x, 292, head, 23, TEAL, "mono")
    p.text(x, 352, number, 63, PAPER, "serif")
    p.text(x, 440, unit, 24, GOLD)
    y = 517
    for line in lines:
        rows = wrap(line, 23, 545)
        p.lines(x, y, rows, 23, MUTED)
        y += len(rows) * 33 + 22
    if source:
        p.text(x, min(808, y + 5), source, 17, TEAL, "mono")


def ruler_ticks(values):
    return [(n, str(n)) for n in values]


class Sphere:
    def __init__(self, field, radius=358):
        self.grid = field
        self.r = radius
        rp = radius * S
        yy, xx = np.mgrid[: 2 * rp, : 2 * rp].astype("f4")
        u = (xx + 0.5 - rp) / rp
        v = (rp - yy - 0.5) / rp
        disc = u * u + v * v
        self.mask = disc <= 1
        z = np.sqrt(np.maximum(0, 1 - disc))
        tilt = math.radians(14)
        ct, st = math.cos(tilt), math.sin(tilt)
        lat = np.arcsin(np.clip(v * ct + z * st, -1, 1))
        lon = np.arctan2(u, z * ct - v * st)
        h, w = field.shape
        self.ix = np.floor(lon * w / TAU).astype("i4")
        self.iy = np.clip(((0.5 - lat / math.pi) * h).astype("i4"), 0, h - 1)
        self.light = np.clip(0.63 + 0.30 * z + 0.13 * v - 0.10 * u, 0.22, 1.0)
        self.alpha = Image.fromarray(
            np.uint8(np.clip((1 - np.sqrt(disc)) * rp + 0.52, 0, 1) * 255)
        )
        indices = np.arange(-512, 513)
        stops = [-512, -210, -95, -30, 0, 35, 100, 220, 512]
        rgb = np.array(
            [
                [22, 44, 70],
                [42, 76, 119],
                [73, 115, 154],
                [124, 162, 176],
                [191, 190, 165],
                [206, 166, 122],
                [180, 104, 72],
                [117, 57, 48],
                [77, 41, 51],
            ]
        )
        self.palette = np.stack(
            [np.interp(indices, stops, rgb[:, i]) for i in range(3)], axis=1
        ).astype("uint8")

    def draw(self, im, cx, cy, angle):
        h, w = self.grid.shape
        vals = self.grid[self.iy, (self.ix + round(angle * w / TAU)) % w]
        ind = np.clip(vals.astype("i4"), -512, 512) + 512
        rgb = self.palette[ind]
        rgb[vals == -32768] = (36, 43, 52)
        rgb = (rgb * self.light[:, :, None]).astype("uint8")
        left = round((cx - self.r) * S)
        top = round((cy - self.r) * S)
        im.paste(Image.fromarray(rgb), (left, top), self.alpha)
        p = Pen(im)
        p.disk(cx, cy, self.r, (102, 122, 129), True, 1)


def globe_vector(ra, dec):
    a = np.radians(ra)
    d = np.radians(dec)
    return np.column_stack((np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)))


def project(v, yaw, pitch=0.34):
    c, s = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    xx = -s * v[:, 0] + c * v[:, 1]
    depth = c * v[:, 0] + s * v[:, 1]
    yy = cp * v[:, 2] - sp * depth
    zz = sp * v[:, 2] + cp * depth
    return xx, yy, zz


def radius_for_z(z):
    z = np.asarray(z)
    grid = np.linspace(0, 2.4, 2401)
    f = 1 / np.sqrt(
        0.315 * (1 + grid) ** 3 + 0.000092 * (1 + grid) ** 4 + 1 - 0.315 - 0.000092
    )
    d = np.r_[0, np.cumsum((f[1:] + f[:-1]) * 0.5 * np.diff(grid))] * 299792.458 / 67.4
    chi = np.interp(z, grid, d)
    return np.log1p(chi / 110) / np.log1p(d[-1] / 110)


def field_orbit(p, v, z, t, chosen):
    center = (640, 522)
    yaw = 1.0 + 0.25 * t
    a, b, dep = project(v, yaw)
    f = 327 / (1 - 0.10 * dep)
    xx = center[0] + a * f
    yy = center[1] - b * f
    for rv in [0.32, 0.60, 0.92]:
        phase = np.linspace(0, TAU, 200)
        plane = np.column_stack(
            (rv * np.cos(phase), rv * np.sin(phase), np.zeros_like(phase))
        )
        q, r, dd = project(plane, yaw)
        k = 327 / (1 - 0.1 * dd)
        p.line(zip(center[0] + q * k, center[1] - r * k), (61, 85, 98), 1)
    cutoff = 0.015 + 2.30 * ease(min(1, t / 5.0))
    for i in np.argsort(dep):
        if z[i] <= cutoff:
            hue = tuple(
                int(x) for x in np.array(GOLD) * (0.62 + 0.32 * (dep[i] + 1) / 2)
            )
            p.disk(xx[i], yy[i], 1.6 + 1.5 * (dep[i] + 1) / 2, hue)
    p.disk(*center, 4, PAPER)
    p.text(center[0] + 10, center[1] + 5, "observer", 17, MUTED)
    x, y = xx[chosen], yy[chosen]
    p.disk(x, y, 9 + 2 * math.sin(t * 2), GOLD, True, 1.4)
    p.line([(x - 9, y), (x - 115, y - 86), (x - 231, y - 86)], GOLD, 1)
    p.text(x - 233, y - 112, "SN 2013ex", 19, GOLD)
    p.text(
        132,
        800,
        "Measured sightlines · fiducial comoving distance, expanded scale",
        18,
        MUTED,
    )


def sound_shells(p, rows, t):
    cx, cy = 630, 504
    zs = sorted({r["z"] for r in rows})
    radii = radius_for_z(zs) * 342
    angle = np.linspace(0, TAU, 230)
    phase = 0.45 + 0.07 * t
    for i, (z, r) in enumerate(zip(zs, radii)):
        q = angle + phase
        xx = cx + r * np.cos(q)
        yy = cy + 0.47 * r * np.sin(q)
        col = (
            GOLD
            if z == 0.51
            else tuple(int(v) for v in (0.55 + 0.25 * i / 6) * np.array(BLUE))
        )
        p.line(zip(xx, yy), col, 2.5 if z == 0.51 else 1.2)
        if t > 0.25 + i * 0.46:
            alpha = 0.8 + i * 0.69 + phase
            p.disk(cx + r * math.cos(alpha), cy + 0.47 * r * math.sin(alpha), 4, col)
    chosen = next(r for r in rows if r["label"] == "D_M / r_d" and r["z"] == 0.51)
    theta = 1 / chosen["v"]
    r = radii[1]
    ref = -1.0
    for al in [ref - theta / 2, ref + theta / 2]:
        p.line(
            [(cx, cy), (cx + r * math.cos(al), cy + 0.47 * r * math.sin(al))], GOLD, 1.6
        )
    ax = cx + r * math.cos(ref)
    ay = cy + 0.47 * r * math.sin(ref)
    p.line([(ax, ay), (ax + 95, ay - 92), (ax + 235, ay - 92)], GOLD, 1)
    p.text(ax + 85, ay - 124, f"{math.degrees(theta):.2f}° at z = 0.51", 22, GOLD)
    p.disk(cx, cy, 4, PAPER)
    p.text(
        132,
        800,
        "Shells give effective redshifts. Angle projected at a reference direction.",
        18,
        MUTED,
    )
