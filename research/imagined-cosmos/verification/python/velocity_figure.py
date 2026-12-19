"""Generate the manuscript's two-panel velocity and lensing comparison."""

import json, sys
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def run(root):
    folder = root / "verification/results"

    def get(n):
        return json.loads((folder / ("velocity-" + n + ".json")).read_text())

    th, sv, nu, lens, act = map(get, ("theory", "survey", "neutrinos", "weyl", "act"))
    k = np.array(th["k_h_Mpc"])
    show = (k >= 0.03) & (k <= 0.10)
    q = k[show]
    y = np.log(np.asarray(th["epochs"]["paper"]["B_growth"])[show])
    y -= y[0]
    hard = y + th["epochs"]["paper"]["cancel_log_velocity_c2_Mpc_h_squared"] * (
        q * q - q[0] ** 2
    )
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.5,
            "svg.fonttype": "none",
            "svg.hashsalt": "CosmosVelocity",
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.labelcolor": "#243443",
            "text.color": "#142533",
            "axes.edgecolor": "#a4afb5",
            "ytick.color": "#243443",
            "xtick.color": "#243443",
        }
    )
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(8.2, 3.5), gridspec_kw={"width_ratios": [1.18, 1]}
    )
    a.axhline(0, color="#65737b", ls=":", lw=1)
    a.plot(q, 100 * np.expm1(y), color="#a04730", lw=2.3, label="Matter velocity")
    a.plot(
        q,
        100 * np.expm1(hard),
        color="#205f78",
        lw=2.3,
        label="Tracer matched at both endpoints",
    )
    ratios = np.array(lens["cases"]["paper"]["B_transfers"])
    a.plot(
        [0.03, 0.06, 0.10],
        100 * (ratios / ratios[0] - 1),
        marker="o",
        ms=3.4,
        lw=1.4,
        color="#635184",
        label="Weyl potential",
    )
    a.scatter(
        [0.06],
        [100 * np.expm1(th["epochs"]["paper"]["I3"])],
        s=25,
        facecolor="white",
        edgecolor="#205f78",
        zorder=4,
    )
    a.set(
        xlabel=r"Wavenumber $k$ ($h$ Mpc$^{-1}$)",
        ylabel="Change from long wavelength (%)",
        xlim=(0.028, 0.102),
    )
    a.set_title("A   Shapes at redshift two", loc="left", weight="bold", fontsize=10)
    a.legend(frameon=False, fontsize=7.6, loc="lower left")
    ch = sv["cases"]["primary"]["channels"]
    labels = [
        "Fixed velocity channel",
        "Density and cross free",
        "Shape and amplitudes free",
        r"Plus velocity $k^2$",
        r"Plus velocity $k^4$",
        "ACT light, amplitude + tilt",
    ]
    values = [
        ch[key]["D"]
        for key in (
            "fixed_velocity_channel",
            "density_cross",
            "free_shape_norm",
            "free_k2",
            "free_k4",
        )
    ] + [act["cases"]["sharp"]["amplitude_tilt"]["D"]]
    pos = np.arange(len(labels))[::-1]
    b.axvline(1, color="#717c82", lw=1, ls="--")
    for j, (x, p, label) in enumerate(zip(values, pos, labels)):
        b.plot([1e-5, x], [p, p], lw=1.3, color="#c2cacc")
        b.scatter(x, p, color="#635184" if j == 5 else "#205f78", s=26)
    b.set_xscale("log")
    b.set_xlim(min(1e-4, min(values) / 1.7), 1.6)
    b.set_ylim(-0.65, 5.6)
    b.set_yticks(pos, labels, fontsize=7.5)
    b.set_xlabel(r"Expected separation $D$ (noise units)")
    b.set_title("B   Information in the survey", loc="left", weight="bold", fontsize=10)
    b.grid(axis="x", color="#d8dedd", lw=0.45)
    a.grid(axis="y", color="#d8dedd", lw=0.45)
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.19, top=0.87, wspace=0.95)
    file = root / "whitepaper/figures/velocity-spectrum.png"
    fig.savefig(file, format="svg", metadata={"Date": None})
    plt.close(fig)
    file.write_text("\n".join(s.rstrip() for s in file.read_text().splitlines()) + "\n")

    from velocity_volume_figure import plot

    plot(root)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
