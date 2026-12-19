"""Render the completion dependence of the two-mode quantum benchmark."""

import argparse
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.results.read_text())
    trajectories = data["trajectory"]
    metrics = data["summary"]

    mpl.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "svg.hashsalt": "imagined-cosmos-bc-quantum-real-time",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": "#182732",
        "text.color": "#182732",
    })
    figure, axes = plt.subplots(1, 2, figsize=(6.7, 2.7), layout="constrained")
    volume, kurtosis = axes
    for axis in axes:
        axis.grid(axis="y", color="#dfe6ea", linewidth=0.65)
        axis.set_axisbelow(True)
    styles = (("#164e70", "-"), ("#9b411d", "--"))
    for (match, rows), (color, line_style) in zip(trajectories.items(), styles):
        style = {"color": color, "linestyle": line_style, "linewidth": 1.8,
                 "label": rf"$R_m={match}$"}
        volume.plot([row["proper_time"] for row in rows], [row["volume"] for row in rows], **style)
        kurtosis.plot([row["clock"] for row in rows], [row["timelike_excess_kurtosis"] for row in rows], **style)
    volume.set(xlabel="Proper time", ylabel="Expected spatial volume",
               xlim=(0, metrics["end_of_common_proper_time"]))
    volume.legend(loc="lower right", frameon=False)
    kurtosis.set(xlabel="Scalar-clock time", ylabel="Timelike excess kurtosis", xlim=(0, .48))
    early_values = [
        row["timelike_excess_kurtosis"] for rows in trajectories.values()
        for row in rows if row["clock"] <= .5
    ]
    kurtosis.set_ylim(min(early_values) - 0.03, max(early_values) + 0.05)
    kurtosis.axvline(metrics["first_negative_hessian_clock"], color="#536573", linestyle=":", linewidth=1.0)
    kurtosis.axhline(0, color="#a3b0b7", linewidth=0.75)
    kurtosis.text(metrics["first_negative_hessian_clock"] + .014,
                  max(early_values) - .01, "Gaussian crossing", color="#536573", size=8)
    figure.savefig(args.output, metadata={"Date": None})
    text = args.output.read_text()
    args.output.write_text("\n".join(line.rstrip() for line in text.splitlines()) + "\n")


if __name__ == "__main__":
    main()
