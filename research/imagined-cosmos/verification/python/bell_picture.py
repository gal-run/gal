"""Direct the camera, the conditionally matched universes and the withheld last strike."""

import json
import math
from pathlib import Path
import numpy as np
from PIL import Image
from bell_optics import (
    BG,
    WHITE,
    BRASS,
    ICE,
    CORAL,
    SILVER,
    LINE,
    W,
    H,
    T,
    Ink,
    camera,
    clamp,
    ease,
    format_range,
    iris,
    mix,
    needles,
    steel_gauge,
    surface,
    wash,
)
from bell_exposures import EXPOSURES, load_rgb, prepare
from bell_story import SCENES


def striker(im, scene, c, t):
    path = c.out / "striker"
    if scene == "threshold":
        if t < 1.75:
            v = ease((t - 0.35) / 1.40)
        else:
            v = (
                1
                - 0.77 * ease((t - 1.75) / 0.85)
                + 0.025 * math.exp(-max(0, t - 2.6) * 2) * math.sin(7 * (t - 2.60))
            )
    else:
        # Retrace the opening motion. Stop one pose step short of contact and keep the silence.
        v = 0.28 + 0.64 * ease(t / 2.1) - 0.025 * ease((t - 9) / 3.0)
    idx = round(12 * clamp(v))
    q = (scene, idx)
    if c.last_hammer is None or c.last_hammer[0] != q:
        with Image.open(path / f"{scene}-{idx:02d}.png") as src:
            rgba = src.convert("RGBA")
        box = json.loads((path / (scene + ".json")).read_text())
        c.last_hammer = q, rgba, box
    _, part, box = c.last_hammer
    im.paste(part, (box[0], box[1]), part.getchannel("A"))


def ring(p, x, y, t, factor=1):
    for j in range(3):
        age = t - j * 0.16
        if age < 0 or age > 2.1:
            continue
        u = age / 2.1
        r = (16 + 243 * u) * factor
        p.arc(
            x,
            y,
            r,
            r * 0.29,
            -0.03,
            T - 0.03,
            mix((42, 47, 43), BRASS, (1 - u) ** 1.6),
            1.1 + 2.6 * (1 - u) ** 2,
        )


def metal(c, t):
    im = c.base.copy()
    striker(im, "threshold", c, t)
    wash(im, "left")
    p = Ink(im)
    if t > 1.75:
        ring(p, 1675, 801, t - 1.75)
    p.signature(97, 131, "IMAGINED COSMOS", BRASS)
    if t < 1.8:
        p.type(92, 354, "Listen.", 108, "head")
    else:
        p.type(92, 290, "“I want to solve", 81, "head")
        p.type(92, 380, "dark energy from", 81, "head")
        p.type(92, 470, "a software perspective.”", 76, "head")
    return im


def title(c, t):
    im = camera(c.base, 1 + 0.10 * ease(t / 6), 0.81, 0.61)
    wash(im, "left")
    p = Ink(im)
    p.signature(97, 103, "A FILM BY IMAGINED COSMOS", BRASS)
    p.type(87, 225, "The Unstruck", 111, "head")
    p.type(84, 325, "Bell", 164, "head")
    p.type(99, 683, "What if two universes", 38)
    p.type(99, 741, "rang almost exactly alike?", 38)
    if t > 4.85:
        other = load_rgb(c.archive / "hubble/000.jpg")
        iris(im, other, 583, 531, 2180 * ease((t - 4.85) / 1.15))
    return im


def gauge(c, t):
    im = c.gauge.copy()
    p = Ink(im)
    needles(p, c.ev, ease((t - 0.3) / 2.7))
    p.signature(96, 106, "WITHHELD DISTANCE   /   DESI DR2", ICE)
    p.type(94, 189, "Two needles.", 73, "head")
    p.type(94, 268, "One reading.", 73, "head")
    p.type(100, 440, "Measured", 23, "mono", SILVER)
    p.type(94, 478, f"{c.ev.anchor:.3f} ± {c.ev.error:.3f}", 55, "head")
    if t > 2.7:
        p.type(99, 606, f"A   {c.ev.means[0]:.3f}", 35, "mono", CORAL)
        p.type(99, 675, f"B   {c.ev.means[1]:.3f}", 35, "mono", ICE)
    if t > 4.6:
        p.type(99, 804, f"Their separation is {c.ev.gap:.2f}σ.", 34)
    p.type(
        99,
        950,
        "Transverse distance in units of the sound horizon  ·  band = one observational standard error",
        22,
        "body",
        SILVER,
    )
    return im


def choose(c, t):
    # Recompute the same projection for both needles after this optical push.
    temp = c.gauge.copy()
    needles(Ink(temp), c.ev)
    im = camera(temp, 1.16 + 0.036 * ease(t / 9), 0.78, 0.62)
    wash(im, "left")
    p = Ink(im)
    p.signature(98, 110, "YOUR FIRST CHOICE", BRASS)
    p.type(94, 224, "Which universe", 79, "head")
    p.type(94, 311, "do you live in?", 79, "head")
    p.type(99, 500, "A", 69, "head", CORAL)
    p.type(210, 526, "or", 29, "italic", SILVER)
    p.type(292, 500, "B", 69, "head", ICE)
    p.type(100, 653, "Too close to tell is an answer.", 31)
    p.type(100, 880, "Take a breath. Remember your choice.", 26, "body", SILVER)
    return im


def motions(c, t):
    im = surface("warm").copy()
    p = Ink(im)
    p.signature(88, 72, "REDSHIFT-SPACE DISTORTIONS", ICE)
    p.type(83, 137, "Matter also has a velocity.", 69, "head")
    p.type(90, 251, "Absolute growth amplitude  fσ₈", 28)
    rows = [
        (r, name)
        for k, name in (
            ("6df", "6dFGS"),
            ("rsdLRG", "SDSS LRG"),
            ("rsdQSO", "SDSS QSO"),
        )
        for r in c.ev.rows(k)
        if r["label"] == "fσ₈"
    ]
    left, right = 175, 1730
    for j, (r, group) in enumerate(rows):
        x = left + (right - left) * r["z"] / 1.58
        y = 445 + (0.50 - r["v"]) * 1280
        err = r["e"] * 1280
        wake = ease((t - j * 0.60) / 0.65)
        if wake <= 0:
            continue
        co = BRASS if j == len(rows) - 1 else ICE
        p.rule([(x, y - err * wake), (x, y + err * wake)], co, 3)
        for yy in (y - err * wake, y + err * wake):
            p.rule([(x - 12, yy), (x + 12, yy)], co, 2)
        p.dot(x, y, 8 * wake, co)
        p.type(x, 727, group, 20, "mono", co, "ma")
        p.type(x, 769, f"z {r['z']:.3f}", 20, "mono", SILVER, "ma")
        p.type(x, y - err - 32, f"{r['v']:.3f}", 23, "mono", co, "mm")
    p.rule([(left, 688), (right, 688)], LINE, 1)
    if t > 3.7:
        r = rows[-1][0]
        p.type(88, 891, f"Quasars   {r['v']:.3f} ± {r['e']:.3f}", 36, "mono", BRASS)
        p.type(
            810,
            905,
            "The ratio at redshift 2 still needs its own measurement.",
            24,
            "body",
            WHITE,
        )
    return im


def weave(c, t):
    # Dissolves connect actual snapshots. There is no intermediate-time N-body solution in this shot.
    times = [0, 3.4, 6.65]
    ix = 0 if t < 3.4 else 1 if t < 6.65 else 2
    u = ease((t - times[ix]) / 0.8) if ix else 1
    sep = round((0.49 + 0.21 * math.sin(t * 0.65)) * W)

    def plane(j):
        a, b = c.epochs[j]
        im = a.copy()
        im.paste(b.crop((sep, 0, W, H)), (sep, 0))
        return im

    im = plane(ix)
    if u < 1:
        im = Image.blend(plane(ix - 1), im, u)
    wash(im, "head")
    wash(im, "foot")
    p = Ink(im)
    x = sep / 2
    p.rule([(x, 180), (x, 846)], BRASS, 1.4)
    p.type(x - 22, 186, "A", 30, "mono", CORAL, "ra")
    p.type(x + 22, 186, "B", 30, "mono", ICE)
    p.signature(90, 66, "SIMULATION   /   IDENTICAL INITIAL PHASES", BRASS)
    p.type(87, 118, "Give the same matter two histories.", 57, "head")
    z = ("2.00", "0.35", "0.10")[ix]
    p.type(91, 860, f"z = {z}", 53, "mono", WHITE)
    p.type(525, 877, "Shared camera, seed and exposure. Time runs forward.", 28)
    p.type(
        92,
        981,
        "First-order gravitational displacement  ·  240 Mpc/h cube  ·  three fixed-parameter epochs joined by dissolves",
        20,
        "body",
        SILVER,
    )
    return im


def strings(c, t):
    im = camera(c.gallery, 1.03 + 0.075 * ease(t / 4.4), 0.73, 0.63)
    # A lit string in a dark vault. Both lengths use the same slowed motion mapping.
    im = Image.blend(im, Image.new("RGB", (W, H), (5, 12, 19)), 0.72)
    p = Ink(im)
    p.signature(87, 69, "GROWTH FORECAST   /   THE CALIBRATION", ICE)
    p.type(81, 134, "Tune two universes to unison.", 64, "head")
    p.type(88, 241, "At z = 0.35 both predict 1.046 times their anchor growth.", 27)
    x = np.linspace(112, 1815, 490)
    q = (x - 112) / (1815 - 112)
    # Integrate phases across the score's stepped pitches; 80-fold visual slowing.
    from bell_story import GROWTH_NOTES

    def phase(which):
        phi = 0.0
        for j, st in enumerate(GROWTH_NOTES):
            a = max(0, min(100 + t, GROWTH_NOTES[j + 1] if j < 5 else 113) - st)
            freq = 220 * (
                c.ev.growth["A"][j]["mean"] / c.ev.growth["B"][j]["mean"]
                if which == "A"
                else 1.0
            )
            phi += T * freq * a / 80
        return phi

    for k, y, col in (("A", 516, CORAL), ("B", 716, ICE)):
        phi = phase(k)
        motion = ease((t - 0.62) / 0.52)
        yy = y + motion * (
            52 * np.sin(math.pi * q) * np.cos(phi)
            + 16 * np.sin(3 * math.pi * q) * np.cos(3 * phi + 0.22)
        )
        for off, co, w in (
            (0, mix(BG, col, 0.29), 18),
            (0, mix(BG, col, 0.64), 7),
            (-1, col, 2),
        ):
            p.rule(zip(x, yy + off), co, w)
        p.dot(x[0], y, 10, BRASS)
        p.dot(x[-1], y, 10, BRASS)
        p.type(85, y - 76, k, 32, "mono", col)
    p.type(
        89,
        933,
        "String motion slowed 80×  ·  model growth controls the pitch ratio",
        24,
        "body",
        SILVER,
    )
    return im


def fork(c, t):
    if t < 4.5:
        return strings(c, t)
    im = surface("cool").copy()
    p = Ink(im)
    p.signature(86, 68, "PREDICTION   /   NORMALIZED GROWTH", ICE)
    p.type(82, 123, "Now listen for the second tone.", 62, "head")
    p.type(
        88,
        226,
        "fσ₈(z) / fσ₈(0.10)     ·     bands enclose 68% of each conditional model distribution",
        24,
        "body",
        SILVER,
    )
    a, b = c.ev.growth["A"], c.ev.growth["B"]
    px = lambda z: 180 + 1470 * (z - 0.35) / 1.65
    py = lambda v: 778 - (v - 0.66) * 1000
    # The physical uncertainty envelopes share an axis and faithful common scale.
    zvis = np.interp(t, [1, 2.55, 4.1, 5.65, 7.2, 8.75], [r["z"] for r in a])
    zz = np.linspace(0.35, zvis, max(2, round((zvis - 0.35) * 122)))
    for seq, col, fill in ((a, CORAL, (73, 48, 47)), (b, ICE, (30, 69, 79))):
        zs = [r["z"] for r in seq]

        def interp(k):
            return np.interp(zz, zs, [r[k] for r in seq])

        upper = list(zip(px(zz), py(interp("q84"))))
        lower = list(zip(px(zz), py(interp("q16"))))
        if zvis > 0.355:
            p.polygon(upper + lower[::-1], fill)
    for seq, col, k in ((a, CORAL, "A"), (b, ICE, "B")):
        ys = np.interp(zz, [r["z"] for r in seq], [r["mean"] for r in seq])
        pts = list(zip(px(zz), py(ys)))
        p.rule(pts, col, 4)
        x, y = pts[-1]
        p.dot(x, y, 7, col)
        if t > 8.5:
            p.type(
                x + 20,
                y + (-27 if k == "A" else 2),
                f"{k}  {seq[-1]['mean']:.3f}",
                29,
                "mono",
                col,
            )
    for z in [0.35, 0.8, 1.5, 2.0]:
        x = px(z)
        p.rule([(x, 817), (x, 831)], LINE, 2)
        p.type(x, 853, f"{z:.2f}", 22, "mono", SILVER, "ma")
    p.rule([(px(0.35), 818), (px(2.0), 818)], LINE)
    p.type(1742, 852, "redshift", 20, "mono", SILVER)
    if t < 4.1:
        p.type(
            89,
            958,
            "The agreement at z = 0.35 is set by calibration.",
            27,
            "body",
            BRASS,
        )
    else:
        p.type(
            89,
            958,
            "Each successive pair of tones uses the ratio of the plotted means.",
            25,
            "body",
            BRASS,
        )
    return im


def supplementary(c, p):
    # A typeset contact print records other derived constraints, separate from the primary experiment.
    p.signature(1018, 202, "ALTERNATIVE FITS   /   REFERENCE", SILVER)
    rows = c.ev.rows("posteriors")
    for j in range(4):
        a, b = rows[2 * j : 2 * j + 2]
        phi = np.linspace(0, T, 130)
        rho = a["rho"]
        xx = a["v"] + 1.5166 * a["e"] * np.cos(phi)
        yy = b["v"] + 1.5166 * b["e"] * (
            rho * np.cos(phi) + math.sqrt(1 - rho * rho) * np.sin(phi)
        )
        p.rule(
            zip(1240 + (xx + 0.83) * 540, 464 - (yy + 1.1) * 83),
            [ICE, BRASS, SILVER, CORAL][j],
            2.1,
        )
    p.type(1020, 590, "w₀, wₐ  ·  BAO + CMB with 3 SN alternatives", 19, "body", SILVER)
    h = c.ev.rows("hubble")[0]
    s = c.ev.rows("s8")[1]
    g = c.ev.rows("legacy")[0]
    p.type(
        1020,
        656,
        f"SH0ES  H₀   {h['v']:.2f} ± {h['e']:.2f} km/s/Mpc",
        21,
        "mono",
        BRASS,
    )
    p.type(1020, 707, f"DES Y3  S₈   {s['v']:.3f} ± {s['e']:.3f}", 21, "mono", ICE)
    p.type(1020, 758, f"Planck  Ωₘ   {g['v']:.3f} ± {g['e']:.3f}", 21, "mono", SILVER)


def names(c, t):
    im = surface("warm").copy()
    p = Ink(im)
    if t < 6:
        p.signature(92, 111, "YOUR SECOND CHOICE", BRASS)
        p.type(87, 246, "Would you change", 76, "head")
        p.type(87, 335, "your mind?", 77, "head")
        p.type(93, 583, "You heard two predictions.", 32)
        p.type(93, 655, "Which observation could decide?", 32)
        supplementary(c, p)
    else:
        p.signature(92, 92, "OPEN THE ENVELOPES", BRASS)
        p.type(87, 219, "A", 121, "head", CORAL)
        p.type(325, 237, "Octic expansion", 62, "head")
        p.type(328, 331, "Evolving dark density. General relativity sets growth.", 26)
        p.rule([(98, 486), (1810, 486)], LINE)
        p.type(87, 537, "B", 121, "head", ICE)
        p.type(325, 554, "Constant dark density", 62, "head")
        p.type(328, 646, "Clustering responds differently to the same matter.", 26)
        p.type(
            98,
            894,
            "Both are model universes. Our universe still gets a vote.",
            28,
            "body",
            BRASS,
        )
    return im


def rest(c, t):
    im = c.base.copy()
    striker(im, "verdict", c, t)
    wash(im, "left")
    p = Ink(im)
    if t < 5.25:
        p.signature(92, 111, "THE MISSING STRIKE", BRASS)
        p.type(89, 250, "Wait for it.", 90, "head")
        if t > 2.0:
            p.type(95, 601, "We still don’t know what drives", 32)
            p.type(95, 659, "cosmic acceleration.", 32)
    elif t < 10.7:
        p.signature(92, 111, "ONE MEASUREMENT TO MAKE", ICE)
        p.type(89, 211, "Weigh growth twice.", 71, "head")
        p.type(94, 351, "Near us, at z = 0.10.", 36)
        p.type(94, 419, "Far back, at z = 2.", 36)
        p.type(94, 577, "Take their ratio. Carry the shared", 29, "body", SILVER)
        p.type(94, 626, "calibration and covariance through.", 29, "body", SILVER)
        for j, k, col in ((0, "A", CORAL), (1, "B", ICE)):
            p.type(
                94,
                780 + j * 52,
                f"{k}   {format_range(c.ev.growth[k][-1], True)}",
                25,
                "mono",
                col,
            )
        p.type(
            94, 933, "95% model ranges before observational error", 20, "body", SILVER
        )
    else:
        p.signature(92, 109, "THE TEST", BRASS)
        p.type(89, 224, "Give nature the", 72, "head")
        p.type(89, 301, "last note.", 76, "head")
        p.type(95, 488, "Suppose R = 0.690 ± 0.010.", 35, "body", WHITE)
        p.type(95, 572, "Repeated independently, that would", 28)
        p.type(95, 621, "challenge Octic. B could survive.", 28)
        p.type(95, 700, "A different result could challenge both.", 23, "body", SILVER)
        p.type(95, 879, "THE UNSTRUCK BELL   /   IMAGINED COSMOS", 20, "mono", BRASS)
    return im


FEATURES = {
    "metal": metal,
    "title": title,
    "gauge": gauge,
    "choose": choose,
    "motions": motions,
    "weave": weave,
    "fork": fork,
    "names": names,
    "rest": rest,
}


class Shot:
    def __init__(self, i, ev, archive, output):
        self.ev = ev
        self.archive = Path(archive)
        self.out = Path(output)
        self.key = SCENES[i].key
        self.last_hammer = None
        prepare(self, self.key)
        if self.key in ("metal", "title", "rest"):
            self.base = load_rgb(
                self.out
                / "hero"
                / (
                    {"metal": "threshold", "title": "lip", "rest": "verdict"}[self.key]
                    + ".png"
                )
            )
        if self.key in ("choose", "gauge"):
            self.gauge = steel_gauge(ev)
        if self.key == "fork":
            self.gallery = load_rgb(self.out / "hero/gallery.png")
        if self.key == "weave":
            self.epochs = [
                tuple(load_rgb(self.out / f"{e}-{p}.jpg") for p in "AB")
                for e in ("early", "middle", "late")
            ]

    def frame(self, t):
        painter = EXPOSURES.get(self.key) or FEATURES[self.key]
        return painter(self, t)
