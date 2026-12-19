"""Published halo velocities and the statistical feasibility of their signed calibration."""

import json, sys
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def run(root):
    r = root / "verification/results"
    h = json.loads((r / "common-halo.json").read_text())
    j = json.loads((r / "common-joint.json").read_text())
    data = np.array(h["halo_sets"]["A3"]["velocity_and_sigma"])
    ed = np.array(h["bands_k_h_Mpc"])[:4]
    x = ed.mean(axis=1)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.4,
            "svg.fonttype": "none",
            "svg.hashsalt": "CosmosHaloControl",
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.edgecolor": "#9ba7ae",
            "axes.labelcolor": "#223844",
            "text.color": "#172a34",
        }
    )
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.15, 3.0), layout="constrained")
    a.axhline(0, lw=0.8, color="#677a83", ls=":")
    for ii, lab, color in [(0, "Redshift 0", "#165673"), (3, "Redshift 2", "#ac5238")]:
        y = data[ii, :4]
        a.errorbar(
            x,
            100 * (y[:, 0] - 1),
            yerr=100 * y[:, 1],
            xerr=(ed[:, 1] - ed[:, 0]) / 2,
            fmt="o" if ii == 0 else "s",
            ms=4,
            capsize=2,
            lw=0.9,
            color=color,
            label=lab,
        )
    a.legend(frameon=False, fontsize=8)
    a.set(
        xlabel=r"Wavenumber $k$ ($h$ Mpc$^{-1}$)",
        ylabel="Halo velocity bias minus unity (%)",
        xlim=(-0.005, 0.207),
    )
    a.set_title(
        "A   Measured in the same simulation", fontsize=10, loc="left", weight="bold"
    )
    groups = j["observed_halo_controls"]
    bounds = np.array([x["primary"]["std_bounds"][1] for x in groups.values()]) * 100
    b.bar([0, 1, 2], bounds, 0.52, color=["#657482", "#23827b", "#15546c"])
    limit = j["design"]["required_external_sigma"] * 100
    b.axhline(limit, ls="--", color="#9b402f", lw=1.3)
    b.annotate(
        "Required for 3σ",
        (2.18, limit),
        xytext=(0, 4),
        textcoords="offset points",
        ha="right",
        fontsize=7.3,
        color="#903b2c",
    )
    b.set_xticks(
        [0, 1, 2], ["A1 · massive", "A2 · intermediate", "A3 · light"], fontsize=7.6
    )
    b.set(
        xlabel="Fixed halo mass selection",
        ylabel="Statistical error ceiling on B (%)",
        ylim=(0, 1.2 * max(bounds)),
    )
    b.set_title(
        "B   Does the calibration reach the target?",
        fontsize=10,
        loc="left",
        weight="bold",
    )
    for ax in (a, b):
        ax.grid(axis="y", lw=0.4, alpha=0.22)
        ax.set_axisbelow(True)
    p = root / "whitepaper/figures/common-control.png"
    fig.savefig(p, metadata={"Date": None})
    plt.close(fig)
    p.write_text("\n".join(s.rstrip() for s in p.read_text().splitlines()) + "\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
