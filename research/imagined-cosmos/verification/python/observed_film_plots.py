"""Quantitative graphics for the film. All plotted marks originate in the archived catalog."""

import math
import numpy as np
from observed_film_art import (
    Chart,
    Pen,
    GOLD,
    BLUE,
    TEAL,
    ROSE,
    LILAC,
    PAPER,
    MUTED,
    notes,
    ruler_ticks,
)


def legend(p, x, y, items):
    for label, col in items:
        p.disk(x, y + 11, 4, col)
        p.text(x + 13, y, label, 19, col)
        x += max(113, 16 + len(label) * 11.5)


def draw_chart(im, key, groups):
    p = Pen(im)
    rows = lambda k: groups[k]["rows"]
    if key == "candles":
        ax = Chart(
            p,
            (137, 305, 1137, 742),
            (0.01, 2.4),
            (32, 48),
            [(0.01, "0.01"), (0.1, "0.1"), (1, "1"), (2, "2")],
            ruler_ticks([32, 36, 40, 44, 48]),
            "redshift z · logarithmic scale",
            "Distance modulus μ  [mag]",
            logx=True,
        )
        for id, col in [
            ("desy5", (100, 151, 164)),
            ("desdovekie", (219, 151, 105)),
            ("union3", PAPER),
        ]:
            for r in rows(id):
                if id == "union3":
                    ax.error(r["z"], r["v"], r["e"], r["e"], col, 3.5)
                else:
                    ax.scatter(r["z"], r["v"], 1.75, col)
        legend(
            p, 141, 825, [("DES-SN5YR", BLUE), ("DES-Dovekie", GOLD), ("Union3", PAPER)]
        )
        notes(
            p,
            "ALTERNATIVE FITS",
            "Four releases",
            "Brightness across redshifts",
            [
                f"Pantheon+ contributes {len(rows('pantheonplus')):,} fitted light-curve entries.",
                f"The DES five-year release has {len(rows('desy5')):,} entries. Its recalibration has {len(rows('desdovekie')):,}. Union3 supplies {len(rows('union3'))} compressed bins.",
                "The releases overlap. Each fit uses its own covariance.",
            ],
        )
    elif key == "spectra":
        settings = [
            (
                ["cam143x143", "cam143x217", "cam217x217"],
                (0, 6500),
                [0, 3000, 6000],
                "TT",
                [(102, 178, 202), GOLD, LILAC],
            ),
            (["camTE"], (-190, 190), [-150, 0, 150], "TE", [TEAL]),
            (["camEE"], (-10, 55), [0, 25, 50], "EE", [ROSE]),
        ]
        for i, (ids, yr, ys, lab, cols) in enumerate(settings):
            ax = Chart(
                p,
                (136, 281 + i * 181, 1142, 393 + i * 181),
                (0, 2500),
                yr,
                ruler_ticks([0, 1000, 2000]) if i == 2 else [],
                ruler_ticks(ys),
                "multipole ℓ" if i == 2 else "",
                lab + "  Dℓ  [µK²]",
            )
            for id, col in zip(ids, cols):
                rr = rows(id)
                bins = []
                for j in range(0, len(rr), 50):
                    q = rr[j : j + 50]
                    bins.append(
                        (np.mean([v["ell"] for v in q]), np.mean([v["v"] for v in q]))
                    )
                ax.series(*zip(*bins), col, 2)
        n = sum(
            len(rows(i))
            for i in ["cam143x143", "cam143x217", "cam217x217", "camTE", "camEE"]
        )
        p.text(
            137,
            840,
            "Display averages over 50 successive multipoles. The likelihood uses the released inputs.",
            18,
            MUTED,
        )
        prior = rows("cmbprior")[0]
        notes(
            p,
            "PRIMARY MICROWAVE SKY",
            f"{n:,}",
            "high-multipole entries",
            [
                "Three temperature frequency combinations, temperature–polarization, and E polarization.",
                f"Low multipoles add {len(rows('lowT'))} temperature inputs and {len(rows('lowE'))} polarization modes.",
                f"The alternative compressed fit gives θ* = {prior['v']:.7f} rad.",
            ],
        )
    elif key == "lensing":
        rr = rows("shear")
        ax = Chart(
            p,
            (143, 281, 1142, 473),
            (5, 240),
            (2e-7, 8e-4),
            [(10, "10"), (50, "50"), (200, "200")],
            [(1e-6, "10⁻⁶"), (1e-5, "10⁻⁵"), (1e-4, "10⁻⁴")],
            "angular separation [arcmin]",
            "DES Y1 · positive ξ₊ shape correlations",
            True,
            True,
        )
        for r in rr:
            if r["component"] == "xip" and r["v"] > 0:
                ax.scatter(
                    r["theta"], r["v"], 2.8, [GOLD, TEAL, LILAC, ROSE][r["bins"][0] - 1]
                )
        ax = Chart(
            p,
            (143, 623, 1142, 783),
            (0, 405),
            (0, 1.8),
            ruler_ticks([0, 100, 200, 300, 400]),
            [(0, "0"), (0.8, "0.8"), (1.6, "1.6")],
            "lensing multipole L",
            "Planck lensing power · [L(L+1)]² Cᴸφφ / 2π  (×10⁻⁷)",
        )
        for id, col in [("lens3", GOLD), ("lens4", BLUE)]:
            vals = rows(id)
            for r in vals:
                ax.error(r["ell"], r["v"] * 1e7, r["e"] * 1e7, r["e"] * 1e7, col, 3)
        legend(p, 140, 853, [("PR3", GOLD), ("PR4", BLUE)])
        notes(
            p,
            "LIGHT ALONG THE PATH",
            str(len(rr)),
            "DES shear correlations after cuts",
            [
                "Four source-redshift bins sample galaxy shapes. Color indexes the first source bin.",
                f"Two Planck reconstructions each give {len(rows('lens4'))} lensing bandpowers. The lower panel shows their reported marginal errors.",
                "Each measurement integrates intervening structure.",
            ],
        )
    elif key == "growth":
        ax = Chart(
            p,
            (145, 325, 1144, 734),
            (0, 1.60),
            (0.28, 0.60),
            ruler_ticks([0, 0.5, 1, 1.5]),
            ruler_ticks([0.3, 0.4, 0.5, 0.6]),
            "effective redshift z",
            "Observed growth rate × fluctuation amplitude  fσ₈",
        )
        for id, col in [("6df", GOLD), ("rsdLRG", TEAL), ("rsdQSO", LILAC)]:
            for r in rows(id):
                if r["label"] == "fσ₈":
                    ax.error(r["z"], r["v"], r["e"], r["e"], col, 6)
        legend(
            p,
            144,
            827,
            [("6dFGS", GOLD), ("SDSS galaxies", TEAL), ("SDSS quasars", LILAC)],
        )
        r = next(r for r in rows("rsdLRG") if r["label"] == "fσ₈" and r["z"] == 0.698)
        notes(
            p,
            "GALAXY VELOCITIES",
            f"{r['v']:.3f} ± {r['e']:.3f}",
            f"fσ₈ at z = {r['z']:.3f}",
            [
                "Individual points show measured velocities statistically, through their imprint on galaxy clustering.",
                "Radial and transverse distance terms share a covariance with the SDSS growth entries.",
                "Whiskers show marginal 1σ uncertainties.",
            ],
        )
    elif key == "constraints":
        ax = Chart(
            p,
            (153, 292, 1143, 751),
            (-1.13, 0.02),
            (-3.15, 0.6),
            [(-1, "−1"), (-0.75, "−0.75"), (-0.5, "−0.5"), (-0.25, "−0.25"), (0, "0")],
            ruler_ticks([-3, -2, -1, 0]),
            "present equation of state  w₀",
            "evolution parameter  wₐ",
        )
        vals = rows("posteriors")
        for j, (name, col) in enumerate(
            [
                ("BAO + CMB", BLUE),
                ("+ Pantheon+", TEAL),
                ("+ Union3", GOLD),
                ("+ DES-SN5YR", ROSE),
            ]
        ):
            a, b = vals[2 * j : 2 * j + 2]
            rho = a["rho"]
            phi = np.linspace(0, 2 * math.pi, 320)
            k = math.sqrt(2.30)
            xs = a["v"] + k * a["e"] * np.cos(phi)
            ys = b["v"] + k * b["e"] * (
                rho * np.cos(phi) + math.sqrt(1 - rho * rho) * np.sin(phi)
            )
            ax.series(xs, ys, col, 2)
            ax.scatter(a["v"], b["v"], 4, col)
        ax.p.disk(ax.x(-1), ax.y(0), 8, PAPER, True, 1.5)
        ax.p.text(ax.x(-1) + 14, ax.y(0) - 25, "ΛCDM", 19, PAPER)
        legend(
            p,
            152,
            831,
            [
                ("BAO + CMB", BLUE),
                ("+ Pantheon+", TEAL),
                ("+ Union3", GOLD),
                ("+ DES-SN5YR", ROSE),
            ],
        )
        h = rows("hubble")
        s = rows("s8")[-1]
        legacy = rows("legacy")
        notes(
            p,
            "DERIVED CONSTRAINTS",
            "68%",
            "Gaussian joint contours in w₀ and wₐ",
            [
                f"H₀ from the SH0ES ladder is {h[0]['v']:.2f} ± {h[0]['e']:.2f}. Planck in flat ΛCDM gives {h[1]['v']:.1f} ± {h[1]['e']:.1f} km/s/Mpc.",
                f"Joint KiDS + DES finds S₈ = {s['v']:.3f} (+{s['hi']:.3f}, −{s['lo']:.3f}).",
                f"Reference Ωₘ = {legacy[0]['v']:.3f}. The earlier DESI DR1 fit centered on w₀ = {legacy[2]['v']:.3f}.",
            ],
        )
    elif key == "prediction":
        ax = Chart(
            p,
            (155, 406, 1135, 724),
            (0.30, 2.05),
            (0.66, 1.12),
            ruler_ticks([0.35, 0.8, 1.5, 2]),
            ruler_ticks([0.7, 0.8, 0.9, 1, 1.1]),
            "redshift z",
            "Predicted fσ₈ / fσ₈(0.10) · linear interpolation between six model evaluations",
        )
        for en, col in [
            ("Octic / GR", TEAL),
            ("Constant density / altered clustering", ROSE),
        ]:
            rr = [r for r in rows("growthModel") if r["label"] == en]
            ax.series([r["z"] for r in rr], [r["v"] for r in rr], col, 3)
            for r in rr:
                ax.scatter(r["z"], r["v"], 4, col)
        legend(
            p,
            152,
            815,
            [("Octic / GR", TEAL), ("Constant density / altered clustering", ROSE)],
        )
        r = [v for v in rows("growthModel") if v["z"] == 2]
        notes(
            p,
            "PREDICTION AT z = 2",
            f"{r[0]['v']:.4f}  /  {r[1]['v']:.4f}",
            "normalized growth",
            [
                "The two examples use z = 0.10 for normalization and have matched means at z = 0.35.",
                "A precise independent growth measurement could distinguish these histories. The plotted curves are conditional model forecasts.",
            ],
        )
