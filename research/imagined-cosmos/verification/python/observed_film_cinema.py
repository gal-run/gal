"""Full-frame telescope and survey camera passages in the evidence cut."""

from pathlib import Path
import math

import numpy as np
from PIL import Image, ImageChops

from observed_film_archive import HUBBLE_CREDIT, WEBB_CREDIT
from observed_film_art import (
    Pen,
    S,
    W,
    H,
    TAU,
    PAPER,
    MUTED,
    GOLD,
    BLUE,
    TEAL,
    ROSE,
    backdrop,
    ease,
    globe_vector,
    project,
    radius_for_z,
)


def lower_band(im, height=150):
    grad = Image.linear_gradient("L").resize((1, height * S)).resize((W, height * S))
    im.paste(
        Image.new("RGB", (W, height * S), (3, 8, 13)),
        (0, H - height * S),
        grad.point(lambda k: int(0.72 * k)),
    )


def tag(p, source):
    # A narrow opaque strap keeps the original observatory credit readable over an exposure.
    from observed_film_art import font

    end = min(1840, 94 + font("sans", 18).getlength(source) / S + 17)
    p.rect(70, 49, end, 93, (9, 17, 25))
    p.text(86, 57, source, 18, PAPER)


def skytexture(grid):
    stops = [-650, -240, -110, -38, 0, 42, 110, 240, 650]
    cols = np.array(
        [
            [23, 38, 58],
            [37, 66, 101],
            [71, 115, 151],
            [113, 160, 178],
            [200, 203, 182],
            [221, 177, 123],
            [190, 110, 69],
            [139, 67, 48],
            [89, 40, 43],
        ]
    )
    vals = np.arange(-650, 651)
    colors = np.stack(
        [np.interp(vals, stops, cols[:, i]) for i in range(3)], axis=1
    ).astype("uint8")
    rgb = colors[np.clip(grid.astype("i4"), -650, 650) + 650]
    rgb[grid == -32768] = (30, 37, 49)
    return Image.fromarray(rgb)


class Passages:
    def __init__(self, key, data, assets):
        self.key = key
        self.assets = Path(assets)
        self.g = data
        self.trav = self.assets / "travel"
        if key == "lensing":
            self.webb = Image.open(self.assets / "archive/weic2209a.tif").convert("RGB")
            assert self.webb.size == (4537, 4630)
        if key in ("opening", "sky"):
            self.texture = skytexture(np.load(self.assets / "sky.npy", mmap_mode="r"))
        if key in ("sightlines", "candles"):
            r = data["pantheonplus"]["rows"]
            zs = np.array([x["z"] for x in r])
            self.v = (
                globe_vector([v["ra"] for v in r], [v["dec"] for v in r])
                * radius_for_z(zs)[:, None]
            )
            self.zs = zs
        if key == "bao":
            self.zs = sorted({r["z"] for r in data["bao"]["rows"]})
            self.rr = radius_for_z(self.zs)
            a = np.linspace(0, TAU, 160)
            self.curves = [
                np.column_stack(
                    (
                        np.cos(a) * np.cos(lat),
                        np.sin(a) * np.cos(lat),
                        np.full_like(a, np.sin(lat)),
                    )
                )
                for lat in np.radians([-56, -28, 0, 28, 56])
            ]
            b = np.linspace(-math.pi / 2, math.pi / 2, 95)
            self.curves += [
                np.column_stack(
                    (np.cos(b) * math.cos(lon), np.cos(b) * math.sin(lon), np.sin(b))
                )
                for lon in np.linspace(0, TAU, 8, endpoint=False)
            ]

    def travel_frame(self, i):
        p = self.trav / f"{min(119, max(0, int(i))):03d}.jpg"
        with Image.open(p) as raw:
            if raw.size != (W, H):
                raise ValueError(p)
            return raw.convert("RGB")

    def panoramic_sky(self, t):
        w, h = self.texture.size
        off = int(63 * t)
        tex = ImageChops.offset(self.texture, off, 0)
        width = 3452 + 135 * ease(t / 6)
        height = width * 9 / 16
        y = (h - height) * (0.35 + 0.42 * ease(t / 6))
        x = (w - width) * 0.40
        return tex.resize(
            (W, H), Image.Resampling.BILINEAR, box=(x, y, x + width, y + height)
        )

    def sightline_camera(self, t):
        im = backdrop().copy()
        p = Pen(im)

        def screen(dt):
            u = ease((t + dt) / 5.0)
            x, y, d = project(self.v, 1.05 + 0.28 * u, 0.18 + 0.12 * u)
            distance = 1.12 - d - 0.42 * u
            f = 1080 / np.maximum(0.06, distance)
            return 930 + x * f, 480 - y * f, distance

        x, y, depth = screen(0)
        px, py, _ = screen(-0.045)
        for i in np.argsort(-depth):
            if depth[i] < 0.13 or not (-10 < x[i] < 1930 and 0 < y[i] < 1070):
                continue
            r = min(7.0, 1.1 + 1.9 / max(0.30, depth[i]))
            strength = min(1.0, 0.3 + 0.48 / max(0.30, depth[i]))
            col = tuple(int(v * strength) for v in GOLD)
            p.line(
                [(px[i], py[i]), (x[i], y[i])],
                tuple(int(v * 0.78) for v in col),
                max(1, r * 0.50),
            )
            p.disk(x[i], y[i], r, col)
            if r > 4:
                p.disk(x[i], y[i], r * 0.4, PAPER)
        tag(p, "Pantheon+ · measured sky directions and fiducial redshift distances")
        p.text(84, 156, "1,590 lines of sight.", 65, PAPER, "serif")
        p.text(87, 257, "One light curve at a time.", 29, GOLD)
        return im

    def acoustic(self, t):
        im = backdrop().copy()
        p = Pen(im)
        idx = min(6, max(0, int((t - 0.25) / 1.05)))
        yaw = 0.65 + 0.10 * t
        cx, cy = 1060, 534
        for j, rv in enumerate(self.rr):
            if j > idx + 1:
                continue
            radius = rv * (395 + 85 * ease(t / 6.0))
            factor = 1.0 if j <= idx else ease((t - 0.25) / 1.05 - idx)
            for k, curve in enumerate(self.curves):
                xx, yy, depth = project(curve, yaw, 0.32)
                pers = 1 / (1 - 0.23 * rv * depth)
                x = cx + radius * xx * pers
                y = cy - radius * yy * pers
                intensity = (0.23 if j != idx else 0.68) * factor
                col = np.array(GOLD if j == idx else BLUE)
                if k == 2:
                    intensity = min(1, intensity * 1.8)
                p.line(
                    zip(x, y),
                    tuple((col * intensity).astype(int)),
                    2.1 if k == 2 and j == idx else 0.95,
                )
        p.disk(cx, cy, 6, PAPER)
        tag(p, "DESI DR2 · effective-redshift shells · geometry is schematic")
        p.text(82, 193, "A sound wave", 75, PAPER, "serif")
        p.text(82, 283, "outlived the plasma.", 66, PAPER, "serif")
        p.text(86, 475, f"z = {self.zs[idx]:.3f}", 53, GOLD, "mono")
        p.text(86, 565, f"Redshift shell {idx + 1} of {len(self.zs)}", 22, MUTED)
        return im

    def wave(self, t):
        im = backdrop().copy()
        p = Pen(im)
        rr = self.g["cam143x143"]["rows"]
        vals = []
        for j in range(0, len(rr), 25):
            v = rr[j : j + 25]
            vals.append((np.mean([x["ell"] for x in v]), np.mean([x["v"] for x in v])))
        for j in range(28):
            u = j / 27
            offset = 125 * u
            gain = 0.55 + 0.42 * u
            pts = []
            for ell, am in vals:
                x = 210 + ell * 0.73 + offset
                yy = (
                    755
                    - u * 220
                    - max(0, am)
                    / 6500
                    * (315 + 42 * math.sin(t * 0.55))
                    * (1 - 0.18 * u)
                )
                pts.append((x, yy))
            strength = 0.13 + 0.73 * u
            p.line(pts, tuple(int(v * strength) for v in BLUE), 1 + 1.1 * gain)
        sel = min(len(vals) - 1, int(ease(t / 4.8) * (len(vals) - 1)))
        ell, power = vals[sel]
        tag(p, "Planck PR4 · 143 × 143 GHz temperature spectrum")
        p.text(81, 142, "The early plasma rang.", 72, PAPER, "serif")
        p.text(
            84, 250, "One measured spectrum, repeated in depth for display.", 25, MUTED
        )
        p.text(84, 808, f"ℓ ≈ {ell:.0f}    Dℓ ≈ {power:,.0f} μK²", 33, GOLD, "mono")
        return im

    def contours(self, t):
        im = backdrop().copy()
        p = Pen(im)
        vals = self.g["posteriors"]["rows"]
        cols = [BLUE, TEAL, GOLD, ROSE]
        names = ["BAO + CMB", "+ Pantheon+", "+ Union3", "+ DES-SN5YR"]
        active = min(3, int(t / 0.95))
        conv = lambda x, y: (492 + (x + 1.13) * 940, 765 - (y + 3.15) * 147)
        for j in range(active + 1):
            a, b = vals[2 * j : 2 * j + 2]
            fraction = ease((t - 0.95 * j) / 0.82)
            phi = np.linspace(0, TAU * fraction, max(3, round(240 * fraction)))
            k = math.sqrt(2.3)
            rho = a["rho"]
            xs = a["v"] + k * a["e"] * np.cos(phi)
            ys = b["v"] + k * b["e"] * (
                rho * np.cos(phi) + np.sqrt(1 - rho * rho) * np.sin(phi)
            )
            pts = [conv(x, y) for x, y in zip(xs, ys)]
            p.line(pts, cols[j], 3)
            x, y = conv(a["v"], b["v"])
            p.disk(x, y, 4, cols[j])
        tag(p, "DESI DR2 · marginal Gaussian 68% joint contours")
        p.text(82, 147, "One catalog changes the fit.", 66, PAPER, "serif")
        p.text(86, 805, names[active], 34, cols[active], "mono")
        p.text(1480, 805, "w₀   /   wₐ plane", 23, MUTED)
        return im

    def passage(self, shot, t):
        k = self.key
        if k == "opening":
            if t < 3.3:
                im = self.travel_frame(round(t / 3.30 * 77))
                lower_band(im)
                p = Pen(im)
                tag(p, "Simulated cosmic web · fixed redshift 0.35 · camera flight")
                p.text(81, 295, "Imagine a second universe.", 69, PAPER, "serif")
                p.text(84, 403, "It fits the same distance measurements.", 32, GOLD)
                return im, 1.0 if t < 2.7 else 1 - ease((t - 2.7) / 0.6)
            return None, 0
        if k == "sightlines" and t < 5.8:
            n = min(127, int(t * 24))
            with Image.open(self.assets / "hubble" / f"{n:03d}.jpg") as f:
                im = f.convert("RGB")
            p = Pen(im)
            tag(p, HUBBLE_CREDIT)
            p.text(78, 180, "Watch this star fade.", 67, PAPER, "serif")
            p.text(82, 273, "SN 2018gv · Hubble reference time-lapse", 24, PAPER)
            p.text(82, 322, "February 2018 – February 2019", 22, GOLD)
            return im, 1.0 if t < 5.10 else 1 - ease((t - 5.10) / 0.7)
        if k == "candles" and t < 4.6:
            return self.sightline_camera(t), 1.0 if t < 4 else 1 - ease((t - 4) / 0.6)
        if k == "bao" and t < 8.8:
            return self.acoustic(t), 1.0 if t < 8 else 1 - ease((t - 8) / 0.8)
        if k == "sky" and t < 5.55:
            im = self.panoramic_sky(t)
            p = Pen(im)
            tag(
                p,
                "Planck PR3 SMICA · measured microwave temperature · equatorial projection",
            )
            p.rect(72, 560, 979, 761, (13, 23, 33))
            p.text(93, 578, "Before the first star.", 71, PAPER, "serif")
            p.text(
                96, 691, "A temperature imprint on the last-scattering sky.", 24, MUTED
            )
            return im, 1.0 if t < 4.65 else 1 - ease((t - 4.65) / 0.9)
        if k == "spectra" and t < 4.7:
            return self.wave(t), 1.0 if t < 4.1 else 1 - ease((t - 4.1) / 0.6)
        if k == "lensing" and t < 5.6:
            u = ease(t / 5.6)
            width = 4440 - 490 * u
            height = width * 9 / 16
            x = (self.webb.width - width) * (0.15 + 0.61 * u)
            y = (self.webb.height - height) * (0.49 + 0.08 * u)
            im = self.webb.resize(
                (W, H), Image.Resampling.BICUBIC, box=(x, y, x + width, y + height)
            )
            p = Pen(im)
            tag(p, WEBB_CREDIT)
            p.rect(71, 617, 1167, 805, (9, 17, 25))
            p.text(94, 627, "Gravity wrote those arcs.", 63, PAPER, "serif")
            p.text(
                97, 732, "SMACS 0723 · Webb strong-lensing reference image", 23, MUTED
            )
            return im, 1.0 if t < 4.85 else 1 - ease((t - 4.85) / 0.75)
        if k == "growth" and t < 5.6:
            im = self.travel_frame(round(min(1, t / 5.0) * 119))
            p = Pen(im)
            tag(p, "Simulated density · first-order Zel’dovich field · 240 Mpc/h box")
            p.text(80, 151, "Let gravity move them.", 68, PAPER, "serif")
            return im, 1.0 if t < 4.85 else 1 - ease((t - 4.85) / 0.75)
        if k == "constraints" and t < 4.4:
            return self.contours(t), 1.0 if t < 3.85 else 1 - ease((t - 3.85) / 0.55)
        if k == "prediction" and t < 4.0:
            im = self.travel_frame(75 + round(min(1, t / 3.2) * 44))
            other = shot.plates["pair"]
            # Switch to the locked comparison exposure at the end of the dolly.
            if t > 2.2:
                im = Image.blend(im, other, ease((t - 2.2) / 0.8))
            p = Pen(im)
            tag(p, "Two fixed model examples · matched phases · simulated matter")
            p.text(82, 175, "Same beginning.", 70, PAPER, "serif")
            p.text(82, 275, "Different growth.", 70, PAPER, "serif")
            if t > 2.7:
                p.line([(960, 460), (960, 846)], PAPER, 1)
            return im, 1.0 if t < 3.35 else 1 - ease((t - 3.35) / 0.65)
        return None, 0
