#!/usr/bin/env python3
"""Figure for the preregistered electroweak test."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("prediction", type=Path)
parser.add_argument("comparison", type=Path)
parser.add_argument("table", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
prediction = json.loads(args.prediction.read_text())
comparison = json.loads(args.comparison.read_text())
table = np.loadtxt(args.table)
table[:, 0] /= 1000
t, p, e = table[(table[:, 0] >= 100) & (table[:, 0] <= 300), :3].T
mass = prediction["reduced_Planck_mass_GeV"]
gain_55 = prediction["inflation_normalizations"][1]["A_gain"]
thermal = (0.5 * gain_55 * (((e - 3*p) * t**4) / mass**2)**2)**0.25 * 1e12

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.labelcolor": "#20252b",
    "svg.hashsalt": "imagined-cosmos-electroweak-crossover",
})
figure, (source, windows) = plt.subplots(1, 2, figsize=(10.5, 3.8), layout="constrained")
source.axvspan(157, 162, color="#daeae5", label="5 GeV crossover window")
source.plot(t, thermal, color="#1a6556", linewidth=1.8, label=r"Thermal drive, $N=55$")
source.set(xlabel="Temperature (GeV)", ylabel=r"Fourth root of energy density (meV)",
           title="Standard Model thermal trace", xlim=(100, 300), ylim=(0, 2.6))
source.legend(loc="lower right", fontsize=8.0, frameon=False)

bar = prediction["windows"]
i = np.arange(len(bar))
windows.bar(i-0.18, [row["unrestricted_inflation_scale_meV"][-1] for row in bar],
            width=0.36, color="#285584", label="Perfect retention")
windows.bar(i+0.18, [row["capped_schedule"][1]["max_frozen_inflation_scale_meV"][-1] for row in bar],
            width=0.36, color="#159177", label=r"Rate cap $2H(T_c)$")
ref = comparison["project_reference_density_GeV4"]**0.25 * 1e12
for value, style, label in (
    (ref, "--", "Project benchmark"),
    (comparison["Pantheon_flat_LCDM_density_fourth_root_meV"], ":", "Pantheon+ and SH0ES"),
):
    windows.axhline(value, color="#774034", linewidth=1.25, linestyle=style, label=label)
windows.set(xticks=i, xticklabels=["157–162", "150–170", "100–300"],
            xlabel="Active temperature window (GeV)", ylim=(0, 2.6),
            title=r"Most favorable calibrated case, $N=60$")
windows.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncols=2,
               fontsize=8.0, columnspacing=1.15, frameon=False)
figure.savefig(args.output, metadata={"Date": None})
lines = args.output.read_text().splitlines()
args.output.write_text("\n".join(line.rstrip() for line in lines) + "\n")
