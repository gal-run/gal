"""Plot the public BAO shape test and the conditional spectator-volume replays."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from current_distance_benchmark import FIXTURE, distances


def plot(output, measurements):
    matplotlib.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9, "svg.fonttype": "path",
        "svg.hashsalt": "imagined-cosmos-present-data-condensate",
        "axes.spines.top": False, "axes.spines.right": False,
    })
    bao = json.loads((FIXTURE / "bao.json").read_text())
    fits = json.loads((measurements / "current-distance-benchmark.json").read_text())
    volume = json.loads((measurements / "gft-volume-clock.json").read_text())
    fit = fits["panels"]["bao_all"]["model_fits"]["lcdm"]
    redshift = np.asarray(bao["z"])
    kinds = np.asarray(bao["kind"])
    value = np.asarray(bao["value"])
    covariance = np.asarray(bao["cov"])
    paired = np.intersect1d(redshift[kinds == "DM_over_rs"], redshift[kinds == "DH_over_rs"])
    ratios, errors = [], []
    for z in paired:
        i, = np.flatnonzero((redshift == z) & (kinds == "DM_over_rs"))
        j, = np.flatnonzero((redshift == z) & (kinds == "DH_over_rs"))
        ratio = value[i] / value[j]
        derivative = np.array([1, -ratio]) / value[j]
        ratios.append(ratio)
        errors.append(np.sqrt(derivative @ covariance[np.ix_([i, j], [i, j])] @ derivative))

    grid = np.linspace(0.3, 2.4, 240)
    fig, (left, right) = plt.subplots(1, 2, figsize=(7.25, 3.16), layout="constrained")
    for model, params, style, color, label in (
        ("lcdm", fit["parameters"], "-", "#005a8f", r"Flat $\Lambda$CDM"),
        ("power_law", (0.75,), "--", "#9b3600", r"Fixed $t^{4/3}$"),
    ):
        transverse, radial = distances(grid, model, params)
        left.plot(grid, transverse / radial, style, color=color, label=label, linewidth=1.5)
    left.errorbar(paired, ratios, yerr=errors, fmt="o", markersize=3.6, color="#222222",
                  capsize=2, label="DESI DR2")
    left.set(title="A   BAO distance shape", xlabel="Redshift", ylabel=r"$D_M/D_H$")
    left.legend(loc="upper left", frameon=False, fontsize=7.6)

    colors = ("#005a8f", "#9b3600", "#4d6e00")
    for index, (case, color) in enumerate(zip(volume["cases"], colors), 1):
        radii = [sample["radius_over_first_instability"] for sample in case["samples"]]
        ratio = [sample["dictionaries"]["fixed_reference_oscillator_number"]["hubble"]
                 / sample["dictionaries"]["condensate"]["hubble"] for sample in case["samples"]]
        right.plot(radii, ratio, marker="o", markersize=3.2, linewidth=1.25,
                   color=color, label=f"Preparation {index}")
    right.axhline(1, color="#666666", linewidth=0.9, linestyle="--")
    right.set(xscale="log", title="B   Spectator volume replay", xlabel=r"$R/R_c$",
              ylabel="Hubble-rate ratio")
    right.legend(loc="lower left", frameon=False, fontsize=7.6)

    fig.savefig(output, metadata={"Date": None, "Title": "Condensate volume and BAO distance shape"})
    plt.close(fig)
    if output.suffix.lower() == ".svg":
        output.write_text("\n".join(line.rstrip() for line in output.read_text().splitlines()) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--measurements", type=Path, default=Path(__file__).resolve().parents[1] / "results")
    args = parser.parse_args()
    plot(args.output, args.measurements)
