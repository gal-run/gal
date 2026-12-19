"""Render the shared-curvature witnesses and the independent acoustic geometry test."""

import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def read(path):
    return json.loads(Path(path).read_text())


def main():
    scale, clock, boss = [read(path) for path in sys.argv[1:4]]
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10, "svg.hashsalt": "causal-past",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.labelcolor": "#172633", "text.color": "#172633",
        "xtick.color": "#263947", "ytick.color": "#263947",
    })
    fig, axes = plt.subplots(1, 2, figsize=(11.1, 3.5), layout="constrained")
    left, right = axes
    records = scale["scale_grid"]
    x = np.array([row["effective_vacuum_L"] for row in records])
    curvature = 1000 * np.array([row["physical_curvature_K"] for row in records])
    pair = scale["same_early_densities_and_physical_curvature_opposite_tides"]
    threshold = pair[0]["physical_matter_M"] / 2 + pair[0]["physical_radiation_R"]
    left.axvspan(-0.05, threshold, color="#dfe9ec", alpha=0.8, lw=0)
    left.plot(x, curvature, color="#214867", lw=2, label="Baryon coefficient 0.50")
    shared = 1000 * pair[0]["physical_curvature_K"]
    left.axhline(shared, color="#777775", linestyle=(0, (4, 4)), linewidth=1)
    colors = ("#b05b25", "#087f75")
    markers = ("v", "^")
    labels = ("Decelerating history", "Accelerating history")
    for row, color, marker, label in zip(pair, colors, markers, labels, strict=True):
        left.scatter(row["effective_vacuum_L"], shared, s=58, color=color, marker=marker, label=label, zorder=4)
    left.set(
        xlim=(-0.05, 0.67), ylim=(2.54, 3.00),
        xlabel=r"Effective vacuum density $L$",
        ylabel=r"Physical curvature $10^3 K$",
        title="One curvature admits two histories",
    )
    left.legend(loc="lower right", frameon=False, borderaxespad=0.7, fontsize=8)
    left.grid(axis="y", alpha=0.18)

    z = np.array(boss["redshifts"])
    control = np.array(clock["flat_constant_vacuum_control"]["central"]["F_AP"])
    predicted = np.array(boss["AP_vector_causal_minus_flat"])
    observed = np.array(boss["BOSS_AP_estimate"])
    sigma = np.sqrt(np.diag(boss["BOSS_AP_covariance"]))
    right.axhline(0, color="#858985", linewidth=1, linestyle=(0, (4, 4)), label="Flat GR at the same stellar age")
    right.plot(z, 100 * predicted / control, "o-", c="#087f75", lw=1.8, ms=4, label="Causal-past prediction")
    right.errorbar(z, 100 * (observed - control) / control, yerr=100 * sigma / control,
                   c="#b05b25", fmt="D", ms=4.5, capsize=3, label="BOSS DR12 BAO")
    right.set(xlim=(0.35, 0.64), xticks=z, xlabel="Redshift", ylabel=r"$F_{\mathrm{AP}}$ relative to flat GR (%)",
              title="The measured geometry cannot separate them")
    right.legend(loc="upper center", bbox_to_anchor=(0.50, -0.19), ncol=2, frameon=False, fontsize=7.5)
    right.grid(axis="y", alpha=0.18)
    output = Path(sys.argv[4])
    fig.savefig(output, metadata={"Date": None}, facecolor="white")
    lines = output.read_text().splitlines()
    output.write_text("\n".join(line.rstrip() for line in lines) + "\n")


if __name__ == "__main__":
    main()
