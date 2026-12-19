"""Build the two-panel figure from the measured feedback trajectories."""
from argparse import ArgumentParser
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("figure", type=Path)
    args = parser.parse_args()
    cases = json.loads(args.results.read_text())["cases"]
    mpl.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "svg.hashsalt": "imagined-cosmos-clock-feedback",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(6.5, 4.25), sharex=True, layout="constrained")
    colors = ("#155474", "#99431d", "#425856")
    markers = ("o", "s", "^")
    for label, (case, color, marker) in enumerate(zip(cases, colors, markers), 1):
        rows = case["sampled_evolution"]
        radii = np.array([row["radius_over_first_instability"] for row in rows])
        baseline = next(row["hubble"] for row in rows if row["radius_over_first_instability"] == 4)
        top.plot(radii, [row["hubble"] / baseline for row in rows], color=color, marker=marker,
                 linewidth=1.1, markersize=3.5, fillstyle="none", label=f"Run {label}")
        bottom.plot(radii, [row["deceleration"] for row in rows], color=color, marker=marker,
                    linewidth=1.1, markersize=3.5, fillstyle="none")
    reference = np.geomspace(4, 64, 70)
    top.plot(reference, (reference / 4)**(-.5), color="#1a2026", linestyle="--", linewidth=1.15,
             label=r"$R^{-1/2}$ guide")
    bottom.axhline(-.25, color="#1a2026", linestyle="--", lw=.9)
    bottom.axhline(0, color="#9ca5ad", lw=.7)
    for ax in (top, bottom):
        ax.set_xscale("log")
        ax.axvline(1, color="#7a8793", linestyle=":", lw=1)
        ax.grid(axis="y", color="#e4eaef", linewidth=.5)
        ax.set_axisbelow(True)
    top.set_yscale("log")
    top.set_ylabel(r"$H/H(4R_c)$")
    top.legend(loc="upper right", frameon=False, ncol=2)
    bottom.set_ylabel(r"Deceleration, $q$")
    bottom.set_xlabel(r"Condensate radius, $R/R_c$")
    bottom.set_xticks([.5, 1, 2, 4, 16, 64], labels=["0.5", "1", "2", "4", "16", "64"])
    fig.savefig(args.figure, metadata={"Date": None})
    svg = args.figure.read_text()
    args.figure.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n")


if __name__ == "__main__":
    main()
