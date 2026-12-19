"""Plot measured redshift leverage and the original calibration budget."""

import json
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from high_redshift_velocity import step


def run(root):
    results = root / "verification/results"
    get = lambda f: json.loads((results / f).read_text())
    v = get("high-redshift-velocity.json")
    a = get("high-redshift-anchor.json")
    law = get("sahyadri-coverage.json")["designs"]["only_above_1_4"][
        "separable_quadratic"
    ]
    points = np.linspace(1.22, 2.34, 550)
    names = ("default2048", "var_Om_p2048")
    labels = ("Fiducial", "5% more matter")
    colors = ("#165b72", "#ab4e36")
    p = v["archived_response_alpha"]
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.4,
            "svg.fonttype": "none",
            "svg.hashsalt": "CosmosHighZ",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#96a6ac",
            "text.color": "#1c3440",
            "axes.labelcolor": "#1c3440",
        }
    )
    fig, (left, right) = plt.subplots(
        1,
        2,
        figsize=(8.55, 3.4),
        layout="constrained",
        gridspec_kw={"width_ratios": [1, 1.18]},
    )
    left.plot(points, 100 * np.expm1(p * step(points, law)), color=colors[0], lw=1.65)
    left.axvspan(1.4, 1.55, color="#dce8eb", alpha=0.85)
    cand = a[names[0]]
    z0 = cand["anchor_near_onset"]["z"][0]
    z1 = cand["high_only"]["z"]
    left.scatter(
        z1,
        100 * np.expm1(p * step(np.array(z1), law)),
        marker="o",
        facecolors="white",
        edgecolors=colors[0],
        s=29,
        zorder=4,
        label="High-redshift snapshots",
    )
    left.scatter(
        [z0],
        [0],
        marker="D",
        color=colors[1],
        s=26,
        zorder=4,
        label="Added anchor snapshot",
    )
    left.set(
        xlabel="Redshift",
        ylabel="Constructed velocity change at k = 0.10 h/Mpc (%)",
        ylim=(-0.027, 0.505),
        xlim=(1.24, 2.35),
    )
    left.set_title(
        "A   Measure both sides of the transition", loc="left", weight="bold", size=10
    )
    left.legend(fontsize=7, loc="lower right", frameon=False)
    keys = ["high_only", "anchor_near_1", "anchor_near_onset"]
    x = np.arange(3)
    for ii, (name, label, col) in enumerate(zip(names, labels, colors)):
        data = [
            a[name][k]["data_fit"]["stationary_quadratic"]["sigma_over_probe"]
            for k in keys
        ]
        quartic = [
            a[name][k]["data_fit"]["quartic_each_epoch"]["sigma_over_probe"]
            for k in keys
        ]
        right.bar(x + (ii - 0.5) * 0.27, data, width=0.25, color=col, label=label)
        right.scatter(x + (ii - 0.5) * 0.27, quartic, c=col, s=28, zorder=3, marker="_")
    right.axhline(1, color="#667079", ls=":", lw=1)
    right.set_yscale("log")
    right.set(
        xticks=x,
        xticklabels=["High only", "Add z ≈ 1.00", "Add z ≈ 1.35"],
        ylabel="Uncertainty / constructed signal amplitude",
    )
    right.set_title(
        "B   Test against a constant scale bias", loc="left", weight="bold", size=10
    )
    right.legend(
        fontsize=7.1, frameon=False, loc="lower left", bbox_to_anchor=(0, -0.24), ncol=2
    )
    fig.supylabel("")
    for ax in (left, right):
        ax.grid(axis="y", lw=0.45, alpha=0.23)
        ax.set_axisbelow(True)
    path = root / "whitepaper/figures/high-redshift-anchor.png"
    fig.savefig(path, metadata={"Date": None}, bbox_inches="tight")
    plt.close(fig)
    path.write_text(
        "\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
