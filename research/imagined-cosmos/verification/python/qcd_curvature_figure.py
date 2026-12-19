#!/usr/bin/env python3
"""Plot the measured controls and the fixed-offset comparison."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("prediction", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
prediction = json.loads(args.prediction.read_text())

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.labelcolor": "#20252b",
    "svg.hashsalt": "imagined-cosmos-qcd-curvature",
})
fig, (curvature, vacuum) = plt.subplots(1, 2, figsize=(10.3, 3.8), layout="constrained")

series = prediction["spectrum"]["samples"]
curvature.axhline(0, color="#929ba3", linewidth=0.8)
curvature.axhspan(0, 0.09, color="#eaf4f0", alpha=0.75)
for key, label, color, style in (
    ("unshifted", "Published gluon kernel", "#882a38", "-"),
    ("positive_gap", "Positive mass gap", "#294d73", "--"),
    ("gapless_continuum", "Continuous mass weight", "#776b3b", ":"),
    ("negative_atom_and_continuum", "Negative weight at zero (control)", "#0c735d", "-."),
):
    curvature.plot([s["H_over_Lambda"] for s in series], [s["slope"][key] for s in series],
                   linestyle=style, linewidth=1.7, color=color, label=label)
curvature.set(xscale="log", ylim=(-0.365, 0.10), xlabel=r"$H/\Lambda_{\rm QCD}$",
              ylabel=r"$\Delta\rho/(\Lambda_{\rm QCD}^3 H)$", title="Vacuum slope at small curvature")
curvature.legend(loc="center left", fontsize=8.0, frameon=False, bbox_to_anchor=(0, 0.49))

shifts = prediction["expansion"]["offset_samples"]
fit = [p for p in shifts if p["added_density_over_branch_density"] <= 1]
dx = [p["added_density_over_branch_density"] for p in fit]
dy = [p["H_squared_over_unshifted"] for p in fit]
vacuum.plot(dx, [1+x for x in dx], "--", color="#595f68", linewidth=1.5,
            label="General relativity at matched baseline")
# Draw the analytic branch and overlay the reproduced points.
scan = [-0.25 + j * 1.25 / 250 for j in range(251)]
vacuum.plot(scan, [(0.5 + (0.25+x)**0.5)**2 for x in scan], color="#294d73",
            linewidth=1.8, label=r"Fixed positive $H$-linear term")
vacuum.scatter(dx, dy, s=14, color="#294d73", zorder=3)
vacuum.set(xlabel=r"Added vacuum density $\Delta\rho/\rho_*$", ylabel=r"$H^2/H_*^2$",
           title="Response to a constant vacuum shift")
vacuum.axvline(0, color="#929ba3", linewidth=0.8)
vacuum.legend(loc="upper left", fontsize=8.0, frameon=False)
fig.savefig(args.output, metadata={"Date": None})
figure_lines = args.output.read_text().splitlines()
args.output.write_text("\n".join(line.rstrip() for line in figure_lines) + "\n")
