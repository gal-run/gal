"""Direct the 4K camera through the source texture, measured sightlines and paired fields."""

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

from observed_film_art import (
    S,
    W,
    H,
    PAPER,
    MUTED,
    GOLD,
    BLUE,
    TEAL,
    ROSE,
    Chart,
    Pen,
    Sphere,
    backdrop,
    ease,
    field_orbit,
    font,
    globe_vector,
    notes,
    radius_for_z,
    ruler_ticks,
    sound_shells,
    wrap,
)
from observed_film_chapters import CHAPTERS, bounds
from observed_film_plots import draw_chart, legend
from observed_film_motion import n_distributions, track
from observed_film_cinema import Passages


def correct_plate(path):
    im = Image.open(path).convert("RGB")
    if im.size != (W, H):
        raise ValueError(f"Native 4K plate required: {path} has {im.size}")
    return im


def grade(photo, side=False):
    y, x = np.mgrid[:135, :240]
    if side:
        gain = np.clip(
            0.98 - 0.77 * ((x / 239) ** 1.65) - 0.25 * np.maximum(0, (y - 96) / 39),
            0.16,
            1.0,
        )
    else:
        gain = np.clip(
            0.92 - 0.45 * ((x / 239) ** 1.35) - 0.37 * np.maximum(0, (y - 89) / 46),
            0.20,
            1.0,
        )
    overlay = Image.fromarray(np.uint8(gain * 255)).resize(
        (W, H), Image.Resampling.BILINEAR
    )
    return Image.composite(photo, Image.new("RGB", (W, H), (4, 8, 14)), overlay)


def dolly(img, t, span=0.050, at=(0.55, 0.45)):
    # Crop directly from a native optical exposure, keeping titles at output resolution.
    z = 1 + span * ease(t)
    w, h = img.size
    cw = w / z
    ch = h / z
    x = (w - cw) * at[0]
    y = (h - ch) * at[1]
    if z == 1:
        return img.copy()
    return img.resize((w, h), Image.Resampling.BILINEAR, box=(x, y, x + cw, y + ch))


def typefit(p, x, y, message, size, width, color=PAPER, kind="serif"):
    while font(kind, size).getlength(message) > width * S and size > 20:
        size -= 2
    p.text(x, y, message, size, color, kind)


def title_bar(im, c):
    p = Pen(im)
    p.text(82, 53, c.source, 20, MUTED)
    p.text(1828, 56, "IMAGINED COSMOS", 16, MUTED, "mono", "ra")
    typefit(p, 77, 109, c.heading, 77, 1680)
    p.line([(81, 229), (1833, 229)], (59, 73, 82), 1)


def caption_plate(c, beat):
    result = Image.new("RGBA", (W, 270), (0, 0, 0, 0))
    p = Pen(result)
    d = ImageDraw.Draw(result)
    for y in range(270):
        d.line((0, y, W, y), fill=(4, 8, 14, min(229, round(115 + 100 * y / 270))))
    msg = c.cues[beat][1]
    lines = wrap(msg, 31, 1705)
    y = 26 if len(lines) > 1 else 41
    p.lines(83, y, lines, 31, PAPER, 1.21)
    return result


def draw_bao_plot(im, rows):
    p = Pen(im)
    ax = Chart(
        p,
        (140, 338, 1111, 742),
        (0.22, 2.40),
        (4, 43),
        [(0.3, "0.3"), (0.7, "0.7"), (1.3, "1.3"), (2.3, "2.3")],
        ruler_ticks([10, 20, 30, 40]),
        "effective redshift z",
        "Distance in units of the sound horizon",
    )
    for lab, col in [("D_M / r_d", GOLD), ("D_H / r_d", BLUE), ("D_V / r_d", TEAL)]:
        v = sorted((r for r in rows if r["label"] == lab), key=lambda r: r["z"])
        for r in v:
            ax.error(r["z"], r["v"], r["e"], r["e"], col, 5)
    legend(p, 138, 826, [("D_M / r_d", GOLD), ("D_H / r_d", BLUE), ("D_V / r_d", TEAL)])
    return ax


class Shot:
    def __init__(self, index, catalog, assets):
        self.index = index
        self.c = c = CHAPTERS[index]
        self.begin, self.end = bounds(index)
        self.duration = self.end - self.begin
        self.groups = g = {item["key"]: item for item in catalog["groups"]}
        self.captions = [caption_plate(c, i) for i in range(len(c.cues))]
        self.base = backdrop().copy()
        self.plates = {}
        path = Path(assets) / "plates"
        if c.key in ("opening", "bao", "coda"):
            self.plates["ring"] = grade(
                correct_plate(
                    path / ("ring-0696.png" if c.key == "coda" else "ring-0336.png")
                ),
                True,
            )
        if c.key in ("growth", "prediction", "coda", "lensing"):
            left = correct_plate(path / "growth-octic.webp")
            right = correct_plate(path / "growth-response.webp")
            composite = left.copy()
            composite.paste(right.crop((W // 2, 0, W, H)), (W // 2, 0))
            self.plates["pair"] = grade(composite, True)
            if c.key in ("growth", "lensing", "prediction"):
                # The observation layer carries its own axes. A dark matt keeps every datum legible.
                self.base = Image.blend(self.base, grade(left), 0.12)
        self.cinema = Passages(c.key, g, assets)
        self.background = self.base.copy()
        if c.key not in ("opening", "coda"):
            title_bar(self.base, c)
        if c.key == "sightlines":
            r = g["pantheonplus"]["rows"]
            self.z = np.array([x["z"] for x in r])
            self.chosen = next(i for i, x in enumerate(r) if x["label"] == "2013ex")
            self.v = (
                globe_vector([x["ra"] for x in r], [x["dec"] for x in r])
                * radius_for_z(self.z)[:, None]
            )
            x = r[self.chosen]
            notes(
                Pen(self.base),
                "PANTHEON+  /  SN 2013ex",
                f"z = {x['z']:.5f}",
                "Hubble-diagram redshift",
                [
                    f"Right ascension {x['ra']:.4f}°. Declination {x['dec']:.4f}°. Heliocentric z = {x['zh']:.5f}.",
                    f"Corrected apparent magnitude {x['v']:.4f} ± {x['e']:.4f} mag.",
                    f"The camera orbits {len(r):,} measured light-curve entries. Multiple entries may trace the same star.",
                ],
            )
        elif c.key == "bao":
            r = next(
                r
                for r in g["bao"]["rows"]
                if r["z"] == 0.51 and r["label"] == "D_M / r_d"
            )
            a, b = r["models"]["constant"], r["models"]["octic"]
            notes(
                Pen(self.base),
                "DESI  /  REDSHIFT 0.51",
                f"{r['v']:.3f} ± {r['e']:.3f}",
                "D_M / r_d  ·  transverse distance",
                [
                    f"The sound horizon spans approximately {math.degrees(1 / r['v']):.2f}° at this distance.",
                    f"With this redshift held out, the constant model gives {a[0]:.3f} ± {a[1]:.3f}. The octic model gives {b[0]:.3f} ± {b[1]:.3f}.",
                    "One ring leaves both histories in play.",
                ],
            )
            self.bao_chart = self.base.copy()
            self.axis = draw_bao_plot(self.bao_chart, g["bao"]["rows"])
        elif c.key == "sky":
            self.grid = np.load(Path(assets) / "sky.npy", mmap_mode="r")
            self.sphere = Sphere(self.grid)
            self.ra, self.dec = 240.2, 6.7
            h, w = self.grid.shape
            self.kelvin = int(
                self.grid[int((90 - self.dec) * h / 180), int(self.ra * w / 360)]
            )
            assert self.kelvin != -32768
            notes(
                Pen(self.base),
                "PLANCK  /  TEMPERATURE",
                f"{self.kelvin:+d} μK",
                "deviation from the mean at the marked direction",
                [
                    "Right ascension 240.2°. Declination +6.7°.",
                    "Colors encode temperature at finer angular resolution than the interactive atlas. Charcoal regions failed the temperature mask.",
                    "The last-scattering surface is drawn at a representative redshift of about 1,090.",
                ],
            )
        elif c.key in (
            "candles",
            "spectra",
            "lensing",
            "growth",
            "constraints",
            "prediction",
        ):
            draw_chart(self.base, c.key, self.groups)

    def cinematic(self, t, key):
        u = t / self.duration
        if key == "opening":
            im = dolly(self.plates["ring"], 1 - u, 0.085, (0.37, 0.46))
            p = Pen(im)
            p.text(87, 71, "IMAGINED COSMOS", 20, GOLD, "mono")
            p.text(91, 280, "One ring,", 97, PAPER, "serif")
            p.text(90, 391, "two histories.", 97, PAPER, "serif")
            if t > 2.1:
                p.text(94, 566, "Which universe are we in?", 39, PAPER)
            p.text(
                95, 826, "A film from the Imagined Cosmos research project", 20, MUTED
            )
            return im
        if key == "coda":
            im = dolly(self.plates["pair"], u, 0.037, (0.45, 0.48))
            p = Pen(im)
            p.text(86, 68, "IMAGINED COSMOS  /  THE OPEN TEST", 21, GOLD, "mono")
            p.text(83, 320, "Measure growth", 89, PAPER, "serif")
            p.text(83, 415, "at redshift two.", 89, PAPER, "serif")
            p.text(
                89, 565, "Two conditional forecasts. One independent test.", 30, PAPER
            )
            p.text(
                92, 787, "The physical origin of dark energy remains open.", 22, TEAL
            )
            p.text(
                92,
                826,
                "Simulated density at z = 0.35 · fixed initial phases and exposure",
                17,
                MUTED,
            )
            return im
        im = dolly(self.plates["pair"], min(1, t / 3.0), 0.028, (0.52, 0.52))
        p = Pen(im)
        p.text(
            80, 69, "MATCHED SIMULATIONS  /  FIXED INITIAL PATTERN", 21, GOLD, "mono"
        )
        p.text(82, 178, "Give both universes", 65, PAPER, "serif")
        p.text(82, 251, "the same beginning.", 65, PAPER, "serif")
        p.line([(960, 365), (960, 809)], (159, 165, 160), 1.2)
        p.text(91, 840, "Octic with general relativity", 21, TEAL)
        p.text(1000, 840, "Constant density with altered clustering", 21, ROSE)
        return im

    def frame(self, n):
        t = n / 24.0
        u = t / self.duration
        k = self.c.key
        if k in ("opening", "coda"):
            im = self.cinematic(t, k)
        else:
            im = self.base.copy()
            if k == "sightlines":
                field_orbit(Pen(im), self.v, self.z, t, self.chosen)
            elif k == "bao":
                if t < 7.2:
                    sound_shells(Pen(im), self.groups["bao"]["rows"], t)
                    if t < 1.45:
                        im = Image.blend(self.plates["ring"], im, ease(t / 1.45))
                    if t > 6.65:
                        im = Image.blend(im, self.bao_chart, ease((t - 6.65) / 0.55))
                else:
                    im = self.bao_chart.copy()
            elif k == "sky":
                angle = math.radians(205 + u * 66)
                self.sphere.draw(im, 651, 541, angle)
                delta = math.radians(self.ra) - angle
                dec = math.radians(self.dec)
                tilt = math.radians(14)
                xx = math.cos(dec) * math.sin(delta)
                yy = math.sin(dec) * math.cos(tilt) - math.cos(dec) * math.cos(
                    delta
                ) * math.sin(tilt)
                x, y = 651 + 358 * xx, 541 - 358 * yy
                p = Pen(im)
                p.disk(x, y, 10, PAPER, True, 1)
                p.line([(x + 9, y), (x + 58, y - 38), (x + 110, y - 38)], PAPER, 1)
                p.text(x + 67, y - 70, f"{self.kelvin:+d} μK", 23, PAPER)
                p.text(85, 844, "Cold", 18, BLUE)
                p.text(1130, 844, "Warm", 18, GOLD)
            elif k == "prediction" and t < 3.6:
                pic = self.cinematic(t, "pair")
                if t < 2.7:
                    im = pic
                else:
                    im = Image.blend(pic, im, ease((t - 2.7) / 0.9))
            elif (
                k in ("candles", "spectra", "lensing", "growth", "constraints")
                and t < 1.8
            ):
                # Reveal the data at a common speed, keeping the axes and values stationary.
                left, right = 122, 1165
                edge = round(S * (left + (right - left) * ease(t / 1.8)))
                top, bot = round(239 * S), round(880 * S)
                rr = right * S
                if edge < rr:
                    reg = (edge, top, rr, bot)
                    im.paste(self.background.crop(reg), (edge, top))
                    Pen(im).line([(edge / S + 1, 273), (edge / S + 1, 800)], TEAL, 1)
        if k == "lensing" and t < 3.9:
            area = (125 * S, 249 * S, 1180 * S, 888 * S)
            tmp = im.copy()
            tmp.paste(self.background.crop(area), area[:2])
            n_distributions(tmp, self.groups["shear"]["distributions"], t)
            im = tmp if t < 3.30 else Image.blend(tmp, im, ease((t - 3.30) / 0.60))
        if t > 1.86 and (k != "lensing" or t >= 3.9):
            track(im, k, self.groups, t, self.duration)
        passage, amount = self.cinema.passage(self, t)
        if passage is not None and amount > 0:
            im = passage if amount >= 1 else Image.blend(im, passage, amount)
        beat = next(
            (i for i in reversed(range(len(self.c.cues))) if t >= self.c.cues[i][0]),
            None,
        )
        if beat is not None:
            overlay = self.captions[beat]
            a = ease((t - self.c.cues[beat][0]) / 0.35)
            if a < 1:
                overlay = overlay.copy()
                overlay.putalpha(overlay.getchannel("A").point(lambda v: int(v * a)))
            im.paste(overlay, (0, H - overlay.height), overlay)
        if t < 0.24 or self.duration - t < 0.25:
            alpha = ease(min(t / 0.24, (self.duration - t) / 0.25))
            im = Image.blend(Image.new("RGB", (W, H), (4, 8, 14)), im, alpha)
        return im
