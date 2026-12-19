"""Native UHD photographic double exposures directed for The Same Note."""

import json, math
from functools import lru_cache
import numpy as np
from PIL import Image
from bell_optics import Ink, W, H, camera, wash, ease, clamp, mix
from bell_story import Evidence

# The two registration inks are used consistently on photographic plates, spectra and predictions.
PAPER = (243, 235, 210)
BLACK = (15, 21, 24)
RUST = (247, 142, 118)
AZURE = (122, 229, 219)
BRASS = (236, 198, 117)
MUTED = (178, 189, 182)
GRID = (69, 82, 83)
BLUE = (22, 41, 49)
TAU = 2 * np.pi


@lru_cache(maxsize=5)
def pic(path):
    with Image.open(path) as f:
        return f.convert("RGB")


def fit(source, box):
    return source.resize((W, H), Image.Resampling.BILINEAR, box=box)


def mark(p, x, y, r, col=PAPER):
    for a in (-2.88, 0.26):
        p.arc(x, y, r, r, a, a + 0.69, col, 1.8, 15)
    p.rule([(x - r - 22, y), (x - r - 5, y)], col, 1.4)
    p.rule([(x + r + 5, y), (x + r + 22, y)], col, 1.4)


def letter(p, x, y, text, size=23, col=MUTED, anchor="la"):
    p.type(x, y, text, size, "mono", col, anchor)


def main(p, x, y, text, size=72, col=PAPER, anchor="la"):
    p.type(x, y, text, size, "head", col, anchor)


def line(p, x, y, text, size=26, col=PAPER, anchor="la"):
    p.type(x, y, text, size, "body", col, anchor)


def reg(p, x, y, col):
    p.arc(x, y, 12, 12, 0, TAU, col, 1.2, 40)
    p.rule([(x - 24, y), (x + 24, y)], col, 1)
    p.rule([(x, y - 24), (x, y + 24)], col, 1)


def header(p, text, col=MUTED):
    letter(p, 82, 62, text, 19, col)


def foot(p, text):
    letter(p, 82, 995, text, 18, MUTED)


def tracing(bg=BLACK):
    return Image.new("RGB", (W, H), bg)


def graticule(p, x0, x1, y0, y1, nx=14, ny=5):
    for x in np.linspace(x0, x1, nx + 1):
        p.rule([(x, y0), (x, y1)], GRID, 0.6)
    for y in np.linspace(y0, y1, ny + 1):
        p.rule([(x0, y), (x1, y)], GRID, 0.6)


class CuttingRoom:
    def __init__(self, idx, root, archive, stage, out):
        self.i = idx
        self.r = root
        self.archive = archive
        self.stage = stage
        self.out = out
        self.e = Evidence(root)
        read = lambda p: json.loads(p.read_text())
        self.result = read(root / "verification/results/same-note-growth.json")
        self.control = read(root / "verification/results/same-note-controls.json")
        self.windows = read(root / "verification/results/same-note-windows.json")[
            "tracers"
        ]
        self.curves = read(out / "plates/curves.json")
        if idx == 2:
            self.xyz = np.load(out / "plates/lrg.npy")
        if idx == 5:
            with Image.open(out / "plates/planck.png") as f:
                self.sky = f.convert("RGBA")
        if idx == 7:
            self.epochs = [
                (pic(stage / f"{s}-A.jpg").copy(), pic(stage / f"{s}-B.jpg").copy())
                for s in ["early", "middle", "late"]
            ]

    def frame(self, t):
        return (
            self.star,
            self.title,
            self.fossil,
            self.ruler,
            self.choice,
            self.microwave,
            self.pair_windows,
            self.simulate,
            self.retune,
            self.return_note,
            self.reveal,
            self.frontier,
        )[self.i](t)

    def star(self, t):
        ix = round(125 * ease((t - 1) / 8))
        im = pic(self.archive / "hubble" / f"{ix:03}.jpg").copy()
        wash(im, "foot")
        p = Ink(im)
        mark(p, 580, 530, 27 + 47 * (1 - ease(t / 1.3)), mix(MUTED, PAPER, 0.68))
        header(p, "HUBBLE  /  SN 2018gv   ·   NGC 2525", PAPER)
        main(p, 75, 771, "Here." if t < 6.8 else "Almost gone.", 92)
        line(
            p,
            83,
            899,
            "February 2018"
            if t < 4.6
            else (
                "One year of Hubble exposures"
                if t < 7.0
                else "The light curve calibrates the peak brightness. The peak gives a distance."
            ),
            28,
        )
        letter(p, 1834, 995, "ESA/Hubble & NASA  ·  SH0ES", 17, MUTED, "ra")
        return im

    def title(self, t):
        im = camera(
            pic(self.stage / "hero/lip.png"), 1.09 + 0.11 * ease(t / 12), 0.68, 0.5
        )
        wash(im, "left")
        p = Ink(im)
        header(p, "THE UNSTRUCK BELL   /   IMAGINED COSMOS", BRASS)
        if t < 5.6:
            main(p, 79, 324, "“I want to solve", 80)
            main(p, 79, 405, "dark energy from a", 80)
            main(p, 79, 489, "software perspective.”", 80)
            line(p, 85, 714, "Shay", 28, BRASS)
        else:
            main(p, 73, 250, "The Same", 126)
            main(p, 69, 383, "Note", 184)
            line(p, 84, 737, "Two universes. One instrument.", 32)
        for j in range(3):
            r = 116 + 57 * j + 24 * ease(t / 12)
            a = 0.22 + t * 0.013 + j * 0.06
            p.arc(
                1475,
                509,
                r * 1.28,
                r * 0.74,
                a,
                a + 4.9,
                mix(GRID, BRASS, 0.47 - j * 0.1),
                1.25,
            )
        return im

    def fossil(self, t):
        im = tracing()
        p = Ink(im)
        u = ease(t / 13)
        xp, yp, zp = self.xyz.T
        ang = -0.22 + 0.43 * u
        xx = xp * np.cos(ang) + zp * np.sin(ang)
        dep = zp * np.cos(ang) - xp * np.sin(ang)
        focal = 1130 / (1270 - dep)
        xx = 1222 + xx * focal
        yy = 535 - yp * focal
        order = np.argsort(dep)
        d = p.d
        for j in order:
            x, y = xx[j], yy[j]
            if not (690 < x < 1920 and 101 < y < 935):
                continue
            k = clamp((dep[j] + 550) / 1100)
            r = (0.65 + 1.95 * k) * 2
            cx, cy = x * 2, y * 2
            d.ellipse(
                (cx - r, cy - r, cx + r, cy + r),
                fill=mix((74, 94, 108), (244, 222, 174), k),
            )
        rings = (t % 4.25) / 4.25
        for j in range(3):
            a = (rings + j / 3) % 1
            p.arc(
                1286,
                520,
                61 + 440 * a,
                (61 + 440 * a) * 0.58,
                0,
                TAU,
                mix((29, 54, 59), AZURE, (1 - a) * 0.64),
                1.5,
            )
        mark(p, 1286, 520, 26, BRASS)
        header(p, "SDSS DR16  /  THREE-DIMENSIONAL GALAXY POSITIONS", AZURE)
        main(p, 75, 275, "How long", 92)
        main(p, 75, 368, "was a sound?", 83)
        line(p, 83, 621, "A pressure wave travelled", 30)
        line(p, 83, 668, "before the first stars.", 30)
        if t > 5.3:
            line(p, 83, 793, "Its reach survives as a preferred", 25, BRASS)
            line(p, 83, 835, "spacing among many galaxy pairs.", 25, BRASS)
        foot(
            p,
            "Galaxies are observed. Rings illustrate acoustic propagation. A single pair cannot define the ruler.",
        )
        return im

    def ruler(self, t):
        im = tracing((235, 228, 207))
        p = Ink(im)
        dark = (29, 35, 34)
        steel = (91, 104, 104)
        red = (164, 63, 49)
        cyan = (12, 103, 108)
        letter(p, 82, 61, "DESI DR2  /  TRANSVERSE DISTANCE  /  z = 0.706", 20, steel)
        main(p, 76, 119, "The ruler holds still.", 87, dark)
        x0, x1 = 184, 1740
        lo, hi = (
            self.e.anchor - 1.45 * self.e.error,
            self.e.anchor + 1.45 * self.e.error,
        )
        xp = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
        cx = xp(self.e.anchor)
        sig = (x1 - x0) / 2.9
        p.box(cx - sig, 457, cx + sig, 637, (199, 212, 198))
        for v in np.arange(-1.4, 1.45, 0.05):
            x = cx + v * sig
            big = abs(v * 2 - round(v * 2)) < 1e-7
            p.rule(
                [(x, 494 if big else 522), (x, 576 if big else 553)],
                steel,
                1.55 if big else 0.75,
            )
        p.rule([(x0, 537), (x1, 537)], dark, 2)
        p.rule([(cx, 393), (cx, 660)], dark, 1.6)
        letter(p, cx, 655, f"{self.e.anchor:.3f}  measured", 23, dark, "ma")
        letter(p, cx - sig, 399, "−1σ", 22, cyan, "ma")
        letter(p, cx + sig, 399, "+1σ", 22, cyan, "ma")
        for j, (n, v, col) in enumerate(zip("AB", self.e.means, [red, cyan])):
            f = ease((t - 0.35 - j * 0.29) / 2.4)
            x = xp(lo + (v - lo) * f)
            y = 320 if j == 0 else 756
            direction = 1 if j == 0 else -1
            tip = 507 if j == 0 else 574
            p.rule([(x, y + 12 * direction), (x, tip)], col, 3.6)
            p.polygon([(x, tip + 10 * direction), (x - 6, tip), (x + 6, tip)], col)
            letter(p, x + 14, y - 9, f"{n}  {v:.3f}", 25, col)
        main(p, 84, 858, f"{self.e.gap:.2f}σ", 62, dark)
        line(
            p,
            307,
            871,
            "between the predictions. Both land inside the measured band.",
            31,
            dark,
        )
        letter(
            p,
            82,
            996,
            "Distance / sound horizon    ·    shaded width = ±1 measured standard error    ·    predictions excluded this DESI slice",
            17,
            steel,
        )
        return im

    def choice(self, t):
        im = camera(
            pic(self.stage / "hero/mouth.png"), 1.10 + 0.04 * ease(t / 9), 0.65, 0.45
        )
        wash(im, "left")
        p = Ink(im)
        header(p, "FIRST CHOICE", BRASS)
        main(p, 79, 256, "Which universe", 94)
        main(p, 79, 351, "do you live in?", 98)
        for x, s, col in [(91, "A", RUST), (263, "B", AZURE)]:
            mark(p, x + 25, 653, 49, col)
            main(p, x + 25, 617, s, 58, col, "ma")
        line(p, 448, 637, "Too close to tell", 36)
        foot(p, "In the interactive screening, move the gauge and cast your vote.")
        return im

    def microwave(self, t):
        im = tracing()
        p = Ink(im)
        u = ease(t / 15)
        x = 1052 + round(58 * u)
        y = 132 - round(36 * u)
        sz = 1512 + round(100 * u)
        disc = self.sky.resize((sz, sz), Image.Resampling.BILINEAR)
        im.paste(disc, (x * 2, y * 2), disc)
        p.arc(x + sz / 4, y + sz / 4, sz / 4 + 8, sz / 4 + 8, -0.3, 5.1, GRID, 1)
        mark(p, x + sz / 4, y + sz / 4, 19, PAPER)
        header(p, "PLANCK  /  TEMPERATURE ON THE SKY", AZURE)
        main(p, 75, 235, "Light before", 92)
        main(p, 75, 328, "the stars.", 101)
        line(p, 82, 541, "The same acoustic ruler left", 32)
        line(p, 82, 590, "an angle on the microwave sky.", 32)
        r = self.e.rows("cmbprior")[0]
        if t > 4.0:
            letter(p, 84, 741, f"θ*   {r['v']:.8f} rad", 32, BRASS)
            letter(p, 85, 799, f"    ± {r['e']:.8f} rad", 23, MUTED)
        foot(
            p,
            "Planck PR3 map  ·  blue = colder, copper = warmer, charcoal = masked  ·  the angular measurement constrains early geometry",
        )
        return im

    def pair_windows(self, t):
        im = tracing()
        p = Ink(im)
        header(p, "SDSS-IV  /  OBSERVED GALAXIES AND QUASARS", AZURE)
        main(p, 75, 116, "When did those pairs live?", 81)
        x = lambda z: 170 + (z - 0.55) / 1.71 * 1565
        left, right, base, top = 140, 1765, 794, 363
        graticule(p, left, right, top, base, 16, 4)
        for j, (key, col) in enumerate([("LRGpCMASS", BRASS), ("QSO", AZURE)]):
            w = self.windows[key]
            z = np.array(w["z"])
            weight = np.array(w["weight"])
            mask = z <= 0.6 + 1.64 * ease((t - 0.2) / 3.8)
            yy = base - weight / 0.081 * 415
            if np.count_nonzero(mask) > 1:
                pts = list(zip(x(z[mask]), yy[mask]))
                p.rule(pts, col, 3.3)
            g = self.e.rows("rsdLRG" if j == 0 else "rsdQSO")
            r = next(
                r
                for r in g
                if r["label"] == "fσ₈"
                and abs(r["z"] - (0.698 if j == 0 else 1.48)) < 0.001
            )
            bx = 174 + 790 * j
            letter(p, bx, 252, "GALAXIES" if j == 0 else "QUASARS", 20, col)
            line(p, bx, 295, f"fσ₈ = {r['v']:.3f} ± {r['e']:.3f}", 30)
        for z in (0.6, 0.8, 1.0, 1.4, 1.8, 2.2):
            letter(p, x(z), 817, f"{z:.1f}", 19, MUTED, "ma")
        letter(p, 1782, 817, "z", 20, PAPER)
        line(
            p,
            81,
            905,
            "Each curve shows the fraction of weighted pairs per 0.01 in redshift.",
            28,
        )
        foot(
            p,
            "50–150 h⁻¹ Mpc  ·  both Galactic caps  ·  released uncertainties above are marginal standard errors",
        )
        return im

    def simulate(self, t):
        j = 0 if t < 3 else (1 if t < 5.2 else 2)
        a, b = self.epochs[j]
        im = a.copy()
        xx = round(W * (0.52 + 0.18 * math.sin(0.62 * t)))
        im.paste(b.crop((xx, 0, W, H)), (xx, 0))
        wash(im, "head")
        wash(im, "foot")
        p = Ink(im)
        p.rule([(xx / 2, 190), (xx / 2, 793)], PAPER, 1.2)
        header(p, "PAIRED MATTER SIMULATIONS  /  SAME INITIAL PHASES", BRASS)
        main(p, 75, 123, "The same patch, twice.", 68)
        letter(p, xx / 2 - 18, 278, "A", 25, RUST, "ra")
        letter(p, xx / 2 + 18, 278, "B", 25, AZURE)
        if t < 6:
            main(p, 77, 846, "z = " + ("2.00", "0.35", "0.10")[j], 56)
            line(
                p,
                560,
                863,
                "Time runs forward. Both cameras follow the same matter.",
                28,
            )
        else:
            p.box(65, 790, 1855, 968, BLACK)
            letter(
                p,
                102,
                819,
                "FORECAST  /  z = 2   ·   one gravity adjustment",
                23,
                BRASS,
            )
            main(p, 98, 873, "A   0.750", 53, RUST)
            main(p, 558, 873, "B   0.713", 53, AZURE)
            line(p, 1022, 899, "Relative growth, normalized at z = 0.10.", 26)
        foot(
            p,
            "Simulation of a 240 Mpc/h volume  ·  first-order displacement  ·  model means calibrated at z = 0.35",
        )
        return im

    def retune(self, t):
        im = tracing()
        p = Ink(im)
        header(p, "SOFTWARE EXPERIMENT  /  FORECAST", BRASS)
        if t > 7.3:
            main(p, 74, 122, "How wide is each prediction?", 70)
            line(p, 81, 243, "Relative growth at redshift 2", 30)
            x = lambda q: 510 + (q - 0.67) / 0.13 * 1190
            for j, (key, label, col) in enumerate(
                [
                    ("A", "A", RUST),
                    ("one", "B  /  one control", AZURE),
                    ("two", "B  /  two controls", PAPER),
                ]
            ):
                rr = self.result["models"][key]["2.0"]
                yy = 392 + 143 * j
                u = ease((t - 7.3 - 0.13 * j) / 0.65)
                v = rr["mean"]
                l = x(v + (rr["q025"] - v) * u)
                h = x(v + (rr["q975"] - v) * u)
                letter(p, 85, yy - 16, label, 24, col)
                p.rule([(l, yy), (h, yy)], col, 4)
                for bx in [l, h]:
                    p.rule([(bx, yy - 12), (bx, yy + 12)], col, 2)
                p.dot(x(v), yy, 8, col)
                letter(p, 1778, yy - 15, f"{v:.3f}", 22, col, "ra")
            p.rule([(x(0.67), 790), (x(0.80), 790)], MUTED, 1)
            for q in np.arange(0.68, 0.81, 0.02):
                p.rule([(x(q), 780), (x(q), 803)], MUTED, 1)
                letter(p, x(q), 820, f"{q:.2f}", 19, MUTED, "ma")
            line(
                p,
                83,
                906,
                "The bands overlap. The extra control reaches 1.33 times ordinary gravity.",
                29,
            )
            foot(
                p,
                "Bars = central 95% within each model   ·   dots = posterior means   ·   no new growth measurement",
            )
            return im
        main(p, 74, 112, "Move one more control.", 80)
        x = lambda z: 175 + (np.asarray(z) - 0.1) / 2.1 * 1540
        y = lambda v: 797 - (np.asarray(v) - 0.63) / 0.47 * 486
        graticule(p, 175, 1715, 311, 797, 14, 5)
        for v in [0.7, 0.8, 0.9, 1.0]:
            letter(p, 142, y(v), f"{v:.1f}", 21, MUTED, "rm")
        for v in [0.1, 0.35, 0.8, 1.5, 2.0]:
            letter(p, x(v), 818, f"{v:g}", 19, MUTED, "ma")
        zz = np.array(self.curves["z"])
        for key, col in [("A", RUST), ("one", AZURE), ("two", PAPER)]:
            if key == "two" and t < 2.3:
                continue
            m = (
                (zz <= (0.1 + 2.1 * ease((t - 2.3) / 2.2)))
                if key == "two"
                else np.ones(len(zz), dtype=bool)
            )
            if sum(m) > 1:
                p.rule(list(zip(x(zz[m]), y(np.array(self.curves[key])[m]))), col, 2.8)
        for j, (name, col) in enumerate(
            [
                ("A  ·  Octic identity sealed", RUST),
                ("B  ·  one control", AZURE),
                ("B  ·  two controls", PAPER),
            ]
        ):
            letter(
                p,
                158 + 525 * j,
                249,
                name.replace("Octic identity sealed", "original fit"),
                20,
                col,
            )
        r = self.result["models"]
        i = "two" if t >= 2.3 else "one"
        line(
            p,
            83,
            901,
            f"At z = 2       A  {r['A']['2.0']['mean']:.3f}       B  {r[i]['2.0']['mean']:.3f}",
            34,
        )
        foot(
            p,
            "Relative growth R(z) ↑  ·  redshift z →  ·  two controls matched at z = 0.35 and 0.80  ·  fitted strength reaches 1.327, above 1.25",
        )
        return im

    def return_note(self, t):
        im = camera(
            pic(self.stage / "hero/lip.png"), 1.1 + 0.07 * ease(t / 15), 0.68, 0.5
        )
        wash(im, "left")
        p = Ink(im)
        header(p, "SECOND CHOICE  /  AN INVERSE CALCULATION", BRASS)
        main(p, 78, 212, "Did you hear", 87)
        main(p, 78, 305, "two instruments?", 85)
        xx = np.linspace(88, 1055, 510)
        xx0 = (xx - 88) / 967
        env = (0.4 + 0.6 * xx0) * np.exp(-0.5 * xx0)
        for j, col in enumerate([RUST, AZURE]):
            split = 1 - ease(t / 5)
            yy = (
                677
                + (j * 2 - 1) * 39 * split
                + 54
                * env
                * np.sin(TAU * 4.8 * xx0 + 0.61 * t + (j * 2 - 1) * 0.37 * split)
            )
            p.rule(zip(xx, yy), col, 3.7 if j == 0 else 1.65)
        if t > 4.5:
            line(
                p,
                82,
                856,
                "A different gravity law can match the full growth history.",
                29,
            )
        foot(
            p,
            "Illustrated for paired background parameters  ·  35% of A’s posterior weight admits this match inside the ±25% response band",
        )
        return im

    def reveal(self, t):
        im = tracing((234, 227, 209))
        p = Ink(im)
        dark = (27, 35, 36)
        red = (153, 60, 45)
        aqua = (12, 102, 105)
        letter(p, 82, 60, "OPEN THE TWO ENVELOPES", 20, (85, 96, 95))
        if t >= 7.5:
            main(p, 75, 121, "What could rule A out?", 82, dark)
            line(
                p,
                83,
                239,
                "Independent growth at redshift 2, relative to redshift 0.10.",
                30,
                dark,
            )
            x = lambda q: 200 + (q - 0.66) / 0.15 * 1500
            band = self.e.bands["future_gaussian_central95"]["0.010"]["A"]
            p.box(x(band[0]), 462, x(band[1]), 542, (216, 184, 158))
            p.rule([(x(0.66), 502), (x(0.81), 502)], dark, 1.4)
            for q in np.arange(0.66, 0.811, 0.025):
                p.rule([(x(q), 490), (x(q), 550)], dark, 1)
                letter(p, x(q), 565, f"{q:.3f}", 18, dark, "ma")
            letter(
                p,
                (x(band[0]) + x(band[1])) / 2,
                409,
                "A  /  95% predictive range",
                24,
                red,
                "ma",
            )
            pos = x(0.690)
            p.rule([(pos, 654), (pos, 513)], aqua, 3)
            p.dot(pos, 502, 8, aqua)
            p.rule([(x(0.680), 659), (x(0.700), 659)], aqua, 3)
            for q in (0.680, 0.700):
                p.rule([(x(q), 646), (x(q), 672)], aqua, 2)
            main(p, 76, 758, "0.690 ± 0.010", 70, dark)
            line(p, 707, 783, "That result would challenge this Octic fit.", 33, dark)
            letter(
                p,
                82,
                939,
                "HYPOTHETICAL FUTURE MEASUREMENT  /  band includes measurement noise at this precision",
                20,
                red,
            )
            return im
        for j, (letter_, title, detail, col) in enumerate(
            [
                (
                    "A",
                    "Octic",
                    "Evolving density. Gravity follows general relativity.",
                    red,
                ),
                (
                    "B",
                    "Constant density",
                    "Matter can respond to gravity differently.",
                    aqua,
                ),
            ]
        ):
            v = 186 + 258 * j
            main(p, 78, v, letter_, 128, col)
            main(p, 292, v + 15, title, 84, dark)
            line(p, 301, v + 124, detail, 29, dark)
        p.rule([(82, 744), (1836, 744)], (135, 144, 133), 1.5)
        if t >= 4.4:
            main(p, 78, 779, "0.690 ± 0.010", 73, dark)
            line(
                p,
                705,
                805,
                "An independent R(2) this low would challenge Octic here.",
                28,
                dark,
            )
            letter(
                p,
                83,
                924,
                "HYPOTHETICAL  /  Octic 95% predictive interval at that precision: 0.717–0.784",
                22,
                red,
            )
        return im

    def frontier(self, t):
        im = camera(
            pic(self.stage / "hero/verdict.png"), 1.12 + 0.04 * ease(t / 16), 0.71, 0.39
        )
        wash(im, "left")
        p = Ink(im)
        header(p, "THE NEXT OBSERVATION", BRASS)
        if t < 8:
            main(p, 75, 220, "Turn the ruler.", 91)
            line(p, 83, 431, "Compare its width across the sky", 31)
            line(p, 83, 481, "with its length along our sightline.", 31)
            letter(p, 83, 652, "Dₘ H / c     ·     z = 0.80", 25, BRASS)
            line(p, 83, 715, "A   1.025       B   1.018", 33)
            line(p, 83, 776, "The 95% model intervals overlap.", 25, MUTED)
        else:
            main(p, 75, 263, "Who set", 96)
            main(p, 74, 365, "the scale?", 99)
            line(p, 83, 639, "Our calculation still takes the absolute", 30)
            line(p, 83, 693, "acceleration scale as an input.", 30)
        if t < 8:
            # Rotate an orthogonal pair of rulers into the two directions being measured.
            xx, yy = 1467, 534
            phi = 0.45 + 0.55 * ease(t / 6)
            for theta, ln, col, lab, off in [
                (phi, 240, AZURE, "across", -35),
                (phi + math.pi / 2, 167, BRASS, "along", 30),
            ]:
                dx, dy = math.cos(theta) * ln, math.sin(theta) * ln
                p.rule([(xx - dx, yy - dy), (xx + dx, yy + dy)], col, 2)
                for v in np.linspace(-1, 1, 17):
                    cx, cy = xx + v * dx, yy + v * dy
                    h = 9 if round(v * 8) % 2 == 0 else 5
                    p.rule(
                        [
                            (cx - h * math.sin(theta), cy + h * math.cos(theta)),
                            (cx + h * math.sin(theta), cy - h * math.cos(theta)),
                        ],
                        col,
                        1.1,
                    )
                letter(p, xx + dx + 12, yy + dy + off, lab, 22, col)
        if t > 11.0:
            from PIL import Image as PImage

            sky = (
                pic(self.archive / "hubble/126.jpg")
                .crop((630, 579, 1700, 1180))
                .resize((W, H), PImage.Resampling.BILINEAR)
            )
            wash(sky, "left")
            im = PImage.blend(im, sky, ease((t - 11.0) / 1.1))
            p = Ink(im)
            if t > 11.35:
                main(p, 75, 263, "Who set", 96)
                main(p, 74, 365, "the scale?", 99)
                line(p, 83, 639, "Our calculation still takes the absolute", 30)
                line(p, 83, 693, "acceleration scale as an input.", 30)
                mark(
                    p, (1160 - 630) / 1070 * 1920, (1060 - 579) / 601 * 1080, 34, PAPER
                )
        else:
            mark(p, 1515, 538, 37, PAPER)
        if t > 12.5:
            letter(p, 83, 951, "THE SAME NOTE   /   IMAGINED COSMOS", 21, BRASS)
        return im
