"""Light passing through a star plate, a pressure wave, a microwave map and a gravitational lens."""

from functools import lru_cache
import math
import numpy as np
from PIL import Image
from bell_optics import (
    BG,
    WHITE,
    BRASS,
    ICE,
    CORAL,
    SILVER,
    W,
    H,
    T,
    Ink,
    camera,
    clamp,
    ease,
    mix,
    surface,
    wash,
)
from bell_story import BAO_STRIKES
from observed_film_cinema import skytexture
from observed_film_art import globe_vector, project, radius_for_z


@lru_cache(maxsize=4)
def load_rgb(path):
    with Image.open(path) as f:
        return f.convert("RGB")


def star(c, t):
    # Hold the last exposure. At this source cadence the star fades before the end of the shot.
    ix = round(126 * ease(min(t, 6.4) / 6.4))
    im = load_rgb(c.archive / "hubble" / f"{ix:03d}.jpg").copy()
    p = Ink(im)
    if t < 3.5:
        u = ease(t / 0.75)
        r = 48 + 43 * (1 - u)
        for a in (-2.55, 0.56):
            p.arc(580, 530, r, r, a, a + 0.63, BRASS, 1.5, 20)
    wash(im, "head")
    p.signature(100, 72, "HUBBLE   /   NGC 2525")
    p.type(98, 130, "Watch the star disappear.", 65, "head")
    p.type(
        102, 226, "SN 2018gv   ·   February 2018 to February 2019", 24, "body", WHITE
    )
    wash(im, "foot")
    p.type(
        100,
        945,
        "Brightness gives us a distance once the explosion is standardized.",
        28,
    )
    p.type(
        100,
        1006,
        "ESA/Hubble & NASA, M. Kornmesser, M. Zamani, A. Riess and the SH0ES team",
        17,
        "body",
        SILVER,
    )
    return im


def prepare_negatives(c):
    rows = c.ev.rows("pantheonplus")
    c.z = np.array([r["z"] for r in rows])
    c.v = (
        globe_vector([r["ra"] for r in rows], [r["dec"] for r in rows])
        * radius_for_z(c.z)[:, None]
    )
    # Form a separate photographed strip for each distance reduction. The horizontal axis is log redshift.
    im = surface("warm").copy()
    p = Ink(im)
    for j, (key, title, col, yr) in enumerate(
        (
            ("desy5", "DES Y5", BRASS, (32.0, 47.0)),
            ("desdovekie", "DES Dovekie", ICE, (32.0, 47.0)),
            ("union3", "Union3", CORAL, (32.0, 47.0)),
        )
    ):
        x = 110 + j * 583
        y = 520
        p.box(x, y, x + 535, y + 355, (16, 26, 34))
        for k in range(9):
            p.box(x + 13 + 58 * k, y + 12, x + 31 + 58 * k, y + 17, (59, 70, 67))
            p.box(x + 13 + 58 * k, y + 337, x + 31 + 58 * k, y + 342, (59, 70, 67))
        rows = c.ev.rows(key)
        for r in rows:
            xx = x + 38 + (math.log10(max(0.01, r["z"])) + 2) / 2.4 * 455
            yy = y + 286 - (r["v"] - yr[0]) / (yr[1] - yr[0]) * 216
            if not (x + 20 < xx < x + 520 and y + 48 < yy < y + 309):
                continue
            if len(rows) < 30:
                dy = r["e"] / (yr[1] - yr[0]) * 216
                p.rule([(xx, yy - dy), (xx, yy + dy)], col, 1.3)
            p.dot(xx, yy, 2.8 if len(rows) < 30 else 1.22, col)
        p.type(x + 26, y + 35, title, 25, "body", col)
        p.type(x + 27, y + 295, f"{len(rows):,} entries", 20, "mono", SILVER)
    c.strips = im


def negatives(c, t):
    if t < 4.8:
        im = surface("cool").copy()
        p = Ink(im)
        u = ease(t / 4.8)
        xx, yy, depth = project(c.v, 0.30 + 0.34 * u, 0.19 + 0.16 * u)
        di = 1.13 - depth - 0.27 * u
        f = 930 / np.maximum(0.115, di)
        x = 1150 + xx * f
        y = 520 - yy * f
        for i in np.argsort(-di):
            if di[i] < 0.14 or not (-30 < x[i] < 1950 and -20 < y[i] < 1100):
                continue
            r = min(8.0, 0.8 + 1.35 / max(0.28, di[i]))
            co = mix((51, 87, 108), BRASS, clamp((1.2 - di[i]) * 1.52))
            if r > 3.7:
                p.rule([(x[i] - r * 2, y[i]), (x[i] + r * 2, y[i])], co, 0.8)
                p.rule([(x[i], y[i] - r * 2), (x[i], y[i] + r * 2)], co, 0.8)
            p.dot(x[i], y[i], r, co)
        wash(im, "left")
        p.signature(100, 123, "PANTHEON+   /   RECORDED SIGHTLINES", ICE)
        p.type(98, 295, "Each point had", 85, "head")
        p.type(98, 385, "a sky address.", 85, "head")
        p.type(103, 620, "1,590 entries. Sky direction and redshift.", 29)
        p.type(
            104, 678, "Radial positions use a fiducial distance.", 22, "body", SILVER
        )
    else:
        im = c.strips.copy()
        p = Ink(im)
        p.signature(110, 92, "SUPERNOVA DISTANCE RECORDS", BRASS)
        p.type(104, 177, "Develop the sky three ways.", 74, "head")
        p.type(110, 309, "Distance modulus in magnitudes against log redshift.", 30)
        p.type(
            110,
            378,
            "Shared supernovae make these alternative reductions.",
            25,
            "body",
            SILVER,
        )
        # A moving line develops the exposures from left to right, then clears the screen.
        u = ease((t - 4.8) / 1.15)
        edge = 100 + u * 1740
        if u < 1:
            p.box(edge, 517, 1850, 882, BG)
            p.rule([(edge, 517), (edge, 882)], BRASS, 3)
    return im


def shells(c, t):
    times = (0, 3.70, 7.675)
    ix = 0 if t < times[1] else 1 if t < times[2] else 2
    u = ease((t - times[ix]) / 0.52)
    im = camera(c.relief[ix], 1.0 + 0.065 * ease((t - times[ix]) / 3.7), 0.56, 0.48)
    if ix and u < 1:
        im = Image.blend(c.relief[ix - 1], im, u)
    p = Ink(im)
    cx, cy = 1190, 560
    z = c.ev.redshifts
    n = sum(t >= q - 30 for q in BAO_STRIKES)
    if n:
        elapsed = t - (BAO_STRIKES[n - 1] - 30)
        if elapsed < 0.82:
            r = 28 + 295 * ease(elapsed / 0.82)
            p.arc(
                cx,
                cy,
                r,
                r * (0.24 + 0.11 * ix),
                0,
                T,
                mix((84, 83, 66), WHITE, (1 - elapsed / 0.82) ** 1.4),
                2,
            )
    wash(im, "left")
    p.signature(100, 100, "THE ACOUSTIC FOSSIL", BRASS)
    if t < 4.2:
        p.type(96, 221, "Sound crossed", 79, "head")
        p.type(96, 310, "the hot plasma.", 79, "head")
        p.type(101, 543, "The wave stopped travelling.", 29)
        p.type(101, 596, "Its preferred spacing survived.", 29)
    else:
        p.type(96, 221, "A ruler written", 79, "head")
        p.type(96, 310, "in galaxies.", 79, "head")
        p.type(101, 543, "DESI measures this statistical spacing", 29)
        p.type(101, 596, "along and across our line of sight.", 29)
    if n:
        r = next(v for v in c.ev.rows("bao") if v["z"] == z[n - 1])
        p.type(
            101,
            803,
            f"z = {r['z']:.3f}     {r['label']} = {r['v']:.2f} ± {r['e']:.2f}",
            26,
            "mono",
            BRASS,
        )
    if t >= 6.38:
        # Each tine comes from one released distance with its marginal standard error.
        p.box(934, 625, 1850, 915, (15, 26, 32))
        p.type(960, 642, "13 distances in sound-horizon units", 22, "body", WHITE)
        for j, zv in enumerate(z):
            xx = 1000 + j * 127
            p.rule([(xx, 695), (xx, 858)], (52, 71, 76), 1)
            p.type(xx, 873, f"{zv:.2f}", 16, "mono", SILVER, "ma")
            for r in (a for a in c.ev.rows("bao") if a["z"] == zv):
                label = r["label"]
                off = -8 if "D_M" in label else 8 if "D_H" in label else 0
                yy = 857 - r["v"] * 3.65
                err = r["e"] * 3.65
                col = ICE if "D_M" in label else BRASS if "D_H" in label else WHITE
                p.rule([(xx + off, yy - err), (xx + off, yy + err)], col, 1.6)
                p.dot(xx + off, yy, 3.5, col)
        p.type(
            958,
            925,
            "Redshift     transverse / ice    radial / bronze    isotropic / white",
            17,
            "body",
            WHITE,
        )
    p.type(
        101,
        961,
        "DESI DR2  ·  13 distances in 7 redshift bins  ·  wave geometry schematic",
        21,
        "body",
        SILVER,
    )
    return im


def sky(c, t):
    grid = c.skyim
    u = ease(t / 9)
    w, h = grid.size
    cw = 3110 - 238 * u
    ch = cw * 9 / 16
    xx = 610 + 228 * u
    yy = 112 + 71 * u
    im = grid.resize((W, H), Image.Resampling.BILINEAR, box=(xx, yy, xx + cw, yy + ch))
    p = Ink(im)
    wash(im, "foot")
    p.signature(100, 701, "PLANCK   /   TEMPERATURE ANISOTROPY", WHITE)
    p.type(98, 759, "Light older than stars.", 77, "head")
    p.type(102, 885, "Blue is colder. Copper is warmer. Grey sky was masked.", 27)
    # Coordinate transform follows the archived equatorial sampling convention in observed_film_sky.
    if t > 3.15:
        px = (240.2 / 360 * w - xx) / cw * 1920
        py = ((90 - 6.7) / 180 * h - yy) / ch * 1080
        p.dot(px, py, 21, WHITE, True, 2)
        p.rule([(px + 23, py), (px + 66, py - 48), (px + 168, py - 48)], WHITE, 2)
        p.box(px + 56, py - 120, px + 302, py - 53, BG)
        p.type(px + 70, py - 110, "−156 μK", 38, "mono", ICE)
    if t < 1.55:
        from bell_optics import iris

        before = c.mouth.copy()
        return iris(before, im, 1062, 760, 2420 * ease((t + 0.1) / 1.65))
    return im


def prepare_reeds(c):
    f = surface("cool").copy()
    p = Ink(f)
    c.spectrum = []
    for j, (k, col) in enumerate(
        (
            ("camEE", CORAL),
            ("camTE", SILVER),
            ("cam217x217", BRASS),
            ("cam143x217", (212, 185, 133)),
            ("cam143x143", ICE),
        )
    ):
        r = c.ev.rows(k)
        raw = []
        for i in range(0, len(r), 17):
            chunk = r[i : i + 17]
            raw.append(
                (np.mean([a["ell"] for a in chunk]), np.mean([a["v"] for a in chunk]))
            )
        a = np.array(raw)
        a[:, 1] /= max(abs(a[:, 1]))
        xx = 460 + a[:, 0] / 2500 * 1330 + j * 10
        yy = 755 - j * 71 - a[:, 1] * 167
        for dx in (0, 4, 8):
            p.rule(zip(xx + dx, yy + dx * 0.56), mix(BG, col, 1 - dx * 0.078), 2.4)
        c.spectrum.append((xx, yy, col))
        p.type(
            63,
            728 - j * 71,
            ["EE", "TE", "217 × 217", "143 × 217", "143 × 143"][j],
            22,
            "mono",
            col,
        )
    c.reeds = f


def reeds(c, t):
    im = c.reeds.copy()
    p = Ink(im)
    p.signature(75, 72, "THE ANGULAR POWER SPECTRUM", ICE)
    p.type(72, 122, "Listen to the spacing of the peaks.", 59, "head")
    p.type(
        76,
        213,
        "Temperature and polarization  ·  each trace scaled to its own peak",
        23,
        "body",
        SILVER,
    )
    if t >= 5.0:
        im = surface("cool").copy()
        p = Ink(im)
        p.signature(82, 77, "PLANCK   /   LARGEST ANGLES", ICE)
        p.type(79, 136, "Even the lowest notes carry evidence.", 60, "head")
        p.type(
            85,
            233,
            "Large-angle T and E likelihood inputs at multipoles 2 through 29.",
            26,
        )
        for j, (key, title, col) in enumerate(
            (
                ("lowT", "T   /   transformed likelihood coordinate", BRASS),
                ("lowE", "E   /   EE band power (μK²)", ICE),
            )
        ):
            rows = c.ev.rows(key)
            xx = [152 + (r["ell"] - 2) * 59 for r in rows]
            vs = [r["v"] for r in rows]
            lo, hi = min(vs), max(vs)
            ybar = 433 + j * 228
            yy = [ybar + 64 - (v - lo) / (hi - lo) * 119 for v in vs]
            p.rule(zip(xx, yy), mix(BG, col, 0.55), 2)
            for x, y in zip(xx, yy):
                p.dot(x, y, 4.3, col)
            p.type(88, ybar - 97, title, 21, "mono", col)
            p.type(1518, ybar - 97, f"{lo:.3g} to {hi:.3g}", 18, "mono", SILVER)
        val = c.ev.rows("cmbprior")[0]
        p.type(
            86,
            890,
            f"Acoustic angle    θ* = {val['v']:.8f} ± {val['e']:.8f} rad",
            28,
            "mono",
            BRASS,
        )
        return im
    colx = 455 + 1385 * ease(t / 7.45)
    for xx, yy, col in c.spectrum:
        if xx[0] <= colx <= xx[-1]:
            y = float(np.interp(colx, xx, yy))
            p.rule([(colx, y + 11), (colx, 891)], mix(BG, col, 0.6), 1)
            p.dot(colx, y, 6.4, col)
    pri = c.ev.rows("cmbprior")[0]
    p.type(77, 904, f"θ* = {pri['v']:.8f} ± {pri['e']:.8f} rad", 26, "mono", BRASS)
    p.type(
        78,
        963,
        "9,915 high-ℓ entries  ·  low-ℓ T and E, 28 entries each  ·  curves binned for display",
        21,
        "body",
        SILVER,
    )
    return im


def glass(c, t):
    w, h = c.webb.size
    u = ease(t / 8)
    cw = 4400 - 440 * u
    ch = cw * 9 / 16
    x = (w - cw) * (0.44 + 0.23 * u)
    y = (h - ch) * (0.53 - 0.12 * u)
    im = c.webb.resize((W, H), Image.Resampling.BILINEAR, box=(x, y, x + cw, y + ch))
    p = Ink(im)
    if t < 4.2:
        wash(im, "foot")
        p.signature(96, 722, "WEBB   /   SMACS 0723", WHITE)
        p.type(93, 773, "Light took the long way round.", 68, "head")
        p.type(
            99, 888, "Strong gravitational lensing  ·  NASA, ESA, CSA, and STScI", 24
        )
    else:
        wash(im, "right")
        p.signature(1030, 145, "WEAK LENSING", ICE)
        p.type(1025, 200, "Weigh the dark.", 64, "head")
        p.type(1030, 311, "Shear across galaxies  ·  DES Y1", 23)
        grouped = {}
        for r in c.ev.rows("shear"):
            if r["component"] == "xip":
                grouped.setdefault(tuple(r["bins"]), []).append(r)
        for j, rs in enumerate(grouped.values()):
            pts = [
                (
                    1030 + max(0, math.log10(max(1, r["theta"])) - 0.7) * 412,
                    576 - (math.log10(max(2e-8, abs(r["v"]))) + 7) * 67,
                )
                for r in sorted(rs, key=lambda x: x["theta"])
            ]
            p.rule(pts, mix((74, 96, 104), ICE, (j + 1) / len(grouped)), 1.7)
        a = c.ev.rows("lens3")[0]
        b = c.ev.rows("lens4")[0]
        p.type(1030, 638, "227 shear correlations", 24, "mono", ICE)
        p.type(1030, 703, "Planck lensing  ·  first of 9 bands", 24)
        p.type(
            1030,
            760,
            f"PR3   {a['v'] * 1e7:.2f} ± {a['e'] * 1e7:.2f}     ×10⁻⁷",
            22,
            "mono",
            SILVER,
        )
        p.type(
            1030,
            805,
            f"PR4   {b['v'] * 1e7:.2f} ± {b['e'] * 1e7:.2f}     ×10⁻⁷",
            22,
            "mono",
            SILVER,
        )
        p.type(1030, 925, "Webb  ·  NASA, ESA, CSA, and STScI", 18, "body", WHITE)
    return im


def prepare(c, key):
    if key == "negatives":
        prepare_negatives(c)
    if key == "shells":
        c.relief = [load_rgb(c.out / "hero" / f"pressure-{i}.png") for i in range(3)]
    if key == "sky":
        c.skyim = skytexture(np.load(c.archive / "sky.npy", mmap_mode="r"))
        c.mouth = load_rgb(c.out / "hero/mouth.png")
    if key == "reeds":
        prepare_reeds(c)
    if key == "glass":
        c.webb = load_rgb(c.archive / "archive/weic2209a.tif")


EXPOSURES = {
    "star": star,
    "negatives": negatives,
    "shells": shells,
    "sky": sky,
    "reeds": reeds,
    "glass": glass,
}
