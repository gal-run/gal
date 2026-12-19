"""Generate the reported window comparison and signed dipole support figure."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np


def plot(root):
    values = json.loads((root / "verification/results/time-potential-dense.json").read_text())
    rows = values["samples"]
    target = root / "whitepaper/figures/time-potential-windows.png"
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8.8, "svg.fonttype": "none",
        "svg.hashsalt": "time-potential", "axes.spines.top": False,
        "axes.spines.right": False, "axes.edgecolor": "#9cb0bb", "text.color": "#17334b",
        "axes.labelcolor": "#17334b",
    })
    fig, (left, right) = plt.subplots(1, 2, figsize=(8.0, 3.65), layout="constrained")
    baseline = values["model"]["point"]["R"]
    ratios = [baseline, *[r["same_weyl_ratio"] for r in rows.values()]]
    ys = np.arange(3)
    colors = ["#466c83", "#765099", "#298780"]
    left.axvline(1, lw=1.1, ls="--", color="#5d6979")
    left.hlines(ys, ratios, 1, color=colors, linewidth=2.0)
    left.scatter(ratios, ys, c=colors, s=43, zorder=3)
    for y, ratio in enumerate(ratios):
        left.text(ratio, y-.18, f"{ratio:.3f}", fontsize=8.5, ha="center")
    left.text(1, 2.63, "Smooth GR", fontsize=8, ha="right")
    left.set(yticks=ys, yticklabels=["Ideal point", "LOWZ", "CMASS"],
             ylim=(2.85, -.47), xlim=(.81, 1.025), xlabel="Weyl potential / time potential")
    left.set_title("Same lensing amplitude", loc="left", fontweight="bold")

    bins = values["dipole_support"]["rows"]
    distances = [r["separation_mpc_over_h"] for r in bins]
    bottom = np.zeros(len(bins))
    for i, (label, color) in enumerate((
        ("Below retained band", "#b4c9d6"), ("Retained band", "#377c85"), ("Above retained band", "#ad89bb")
    )):
        heights = 100 * np.array([r["below_inside_above"][i] for r in bins])
        right.bar(distances, heights, bottom=bottom, width=10, label=label, color=color)
        bottom += heights
    right.set(ylim=(0, 102), xlabel=r"Separation ($h^{-1}$ Mpc)", ylabel="Absolute kernel weight (%)",
              xticks=distances)
    right.set_title("A dipole shell mixes wavelengths", loc="left", fontweight="bold")
    handles, labels = right.get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=3, fontsize=8, frameon=False)
    left.grid(axis="x", alpha=.2)
    right.grid(axis="y", alpha=.2)
    fig.savefig(target, metadata={"Date": None}, bbox_inches="tight")
    target.write_text("\n".join(line.rstrip() for line in target.read_text().splitlines())+"\n")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    plot(parser.parse_args().root)
