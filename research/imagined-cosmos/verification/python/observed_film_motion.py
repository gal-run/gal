"""Follow real catalog marks through the charts on the film's second beat."""

import math
import numpy as np
from observed_film_art import Pen, GOLD, TEAL, BLUE, ROSE, PAPER, MUTED, FAINT, ease


def linear(v, a, b, left, right):
    return left + (v - a) * (right - left) / (b - a)


def point(p, x, y, color, t):
    p.disk(x, y, 7, color, True, 1.6)
    p.disk(x, y, 12 + 2 * math.sin(2.5 * t), color, True, 0.85)


def guide(p, x, a, b, col):
    for y in np.arange(a, b, 13):
        p.line([(x, y), (x, min(y + 6, b))], col, 1)


def n_distributions(im, rows, t):
    p = Pen(im)
    values = np.asarray(rows)
    zs = values[:, 0]
    p.text(145, 320, "Where the background galaxies lie", 38, PAPER, "serif")
    p.text(147, 384, "DES Y1 · measured source-redshift distributions", 20, MUTED)
    lo, hi = 0.0, 2.0
    l, r, base, top = 145, 1125, 735, 440
    peak = values[:, 1:].max()
    for j, col in enumerate((TEAL, BLUE, GOLD, ROSE)):
        pts = []
        for z, v in zip(zs, values[:, j + 1]):
            if lo <= z <= hi and z <= max(0.12, hi * ease(t / 1.7)):
                pts.append((linear(z, lo, hi, l, r), linear(v, 0, peak, base, top)))
        p.line(pts, col, 2.8)
        p.text(145 + 220 * j, 787, f"Source bin {j + 1}", 20, col)
    p.line([(l, base), (r, base)], FAINT, 1.4)
    for z in [0, 0.5, 1.0, 1.5, 2.0]:
        x = linear(z, 0, 2, l, r)
        p.text(x, base + 12, f"{z:g}", 16, MUTED, "mono", "ma")
    p.text(r, base + 10, "z", 18, MUTED, "sans", "la")


def track(im, key, groups, t, duration):
    p = Pen(im)
    u = ease((t - 1.2) / (duration - 3.0))
    rows = lambda key: groups[key]["rows"]
    if key == "candles":
        rr = rows("union3")
        v = rr[min(len(rr) - 1, int(u * len(rr)))]
        x = linear(math.log(v["z"]), math.log(0.01), math.log(2.4), 137, 1137)
        y = linear(v["v"], 32, 48, 742, 305)
        guide(p, x, 311, 741, (99, 101, 87))
        point(p, x, y, PAPER, t)
        p.text(
            550,
            248,
            f"Union3  ·  z {v['z']:.2f}  ·  μ {v['v']:.2f} mag",
            20,
            GOLD,
            "mono",
        )
    elif key == "spectra":
        rr = rows("cam143x143")
        bidx = min((len(rr) - 1) // 50, int(u * 39))
        v = rr[bidx * 50 : (bidx + 1) * 50]
        ell = np.mean([r["ell"] for r in v])
        val = np.mean([r["v"] for r in v])
        x = linear(ell, 0, 2500, 136, 1142)
        for i in range(3):
            guide(p, x, 283 + i * 181, 391 + i * 181, (96, 106, 102))
        point(p, x, linear(val, 0, 6500, 393, 281), GOLD, t)
        p.text(
            689, 239, f"TT 143 GHz  ·  ℓ {v[0]['ell']}–{v[-1]['ell']}", 19, GOLD, "mono"
        )
    elif key == "lensing":
        vals = rows("lens4")
        v = vals[min(len(vals) - 1, int(u * len(vals)))]
        x = linear(v["ell"], 0, 405, 143, 1142)
        y = linear(v["v"] * 1e7, 0, 1.8, 783, 623)
        point(p, x, y, BLUE, t)
        p.text(772, 568, f"PR4  ·  {v['label']}", 20, BLUE, "mono")
    elif key == "growth":
        rr = sorted(
            [
                r
                for k in ["rsdLRG", "rsdQSO", "6df"]
                for r in rows(k)
                if r["label"] == "fσ₈"
            ],
            key=lambda r: r["z"],
        )
        v = rr[min(len(rr) - 1, int(u * len(rr)))]
        x = linear(v["z"], 0, 1.6, 145, 1144)
        y = linear(v["v"], 0.28, 0.60, 734, 325)
        point(p, x, y, GOLD, t)
        guide(p, x, y + 12, 733, FAINT)
        p.text(
            583, 252, f"z {v['z']:.3f}  ·  measured fσ₈ {v['v']:.3f}", 19, GOLD, "mono"
        )
    elif key == "constraints":
        pairs = rows("posteriors")
        j = min(3, int(u * 4))
        a, b = pairs[2 * j : 2 * j + 2]
        x = linear(a["v"], -1.13, 0.02, 153, 1143)
        y = linear(b["v"], -3.15, 0.6, 751, 292)
        col = [BLUE, TEAL, GOLD, ROSE][j]
        point(p, x, y, col, t)
        p.text(622, 244, f"w₀ {a['v']:+.2f}  ·  wₐ {b['v']:+.2f}", 20, col, "mono")
    elif key == "prediction" and t >= 3.7:
        z = 0.35 + 1.65 * ease((t - 3.7) / max(1, duration - 4.8))
        x = linear(z, 0.30, 2.05, 155, 1135)
        guide(p, x, 407, 724, FAINT)
        for label, col in [
            ("Octic / GR", TEAL),
            ("Constant density / altered clustering", ROSE),
        ]:
            v = [r for r in rows("growthModel") if r["label"] == label]
            val = np.interp(z, [r["z"] for r in v], [r["v"] for r in v])
            point(p, x, linear(val, 0.66, 1.12, 724, 406), col, t)
        p.text(157, 290, f"Forecast sweep    z = {z:.2f}", 29, PAPER, "mono")
