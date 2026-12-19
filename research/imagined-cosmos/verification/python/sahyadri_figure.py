"""Two journal panels for the precision and satellite-selection tests."""

import json
import sys
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def run(root):
    res = root / "verification/results"
    get = lambda f: json.loads((res / f).read_text())
    p = get("sahyadri-velocity.json")
    mix = get("sahyadri-mixture.json")
    t = get("sahyadri-thinning.json")
    names = [p["reference"], p["variant"]]
    labels = ["Fiducial", "5% more matter"]
    colors = ["#176279", "#ae5237"]
    limit = 100 * p["required_external_sigma"]
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.4,
            "svg.fonttype": "none",
            "svg.hashsalt": "SahyadriCosmos",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#9ba7ae",
            "text.color": "#1b303b",
            "axes.labelcolor": "#1b303b",
        }
    )

    def finish(f, name):
        f.savefig(
            root / "whitepaper/figures" / name,
            format="svg",
            bbox_inches="tight",
            metadata={"Date": None},
        )
        plt.close(f)
        path = root / "whitepaper/figures" / name
        path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")

    fig, (a, b) = plt.subplots(
        1,
        2,
        figsize=(8.5, 3.12),
        layout="constrained",
        gridspec_kw={"width_ratios": [1.06, 1]},
    )
    groups = ["hosts", "all", "peak_all"]
    y = np.arange(3)[::-1]
    for n, title, color, off, marker in zip(
        names, labels, colors, [0.11, -0.11], ["o", "s"]
    ):
        data = [p["fits"][n]["96"][s] for s in groups]
        a.errorbar(
            [100 * v["B"] for v in data],
            y + off,
            xerr=[100 * v["sigma_delete_mode"] for v in data],
            fmt=marker,
            label=title,
            color=color,
            capsize=2.5,
            ms=4.3,
            lw=1.05,
        )
    a.axvline(0, color="#73848b", lw=0.8, ls=":")
    a.set(
        yticks=y,
        yticklabels=["Distinct hosts", "All, virial mass", "All, peak mass"],
        xlabel="Signed velocity moment B (%)",
        ylim=(-0.55, 2.55),
    )
    a.legend(
        fontsize=7.2, loc="upper left", bbox_to_anchor=(0, -0.21), ncol=2, frameon=False
    )
    a.set_title("A   Who traces the matter?", loc="left", size=10, weight="bold")
    measures = [p["fits"][n]["96"]["hosts"]["sigma_delete_mode"] * 100 for n in names]
    b.barh([2, 1, 0], [limit, *measures], height=0.47, color=["#79858a", *colors])
    for i, v in zip([2, 1, 0], [limit, *measures]):
        b.text(v + 0.002, i, f"{v:.4f}%", va="center", fontsize=8)
    b.set(
        yticks=[2, 1, 0],
        yticklabels=["Required", "Fiducial", "5% more matter"],
        xlabel="Standard uncertainty on B (%)",
        xlim=(0, max(measures) * 1.51),
        ylim=(-0.6, 2.6),
    )
    b.set_title(
        "B   Can either box reach the target?", loc="left", size=10, weight="bold"
    )
    finish(fig, "sahyadri-precision.svg")
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.5, 3.25), layout="constrained")
    a.axhline(1, color="#60747d", lw=0.8, ls=":")
    for name, color, label, marker in zip(names, colors, labels, ["o", "s"]):
        mm = mix[name]
        examples = mm["examples"]
        x = (
            [0]
            + [100 * float(k) for k in examples]
            + [100 * mm["finite_fraction_error"]]
        )
        y = (
            [0]
            + [examples[k]["worst_displacement"] / mm["target"] for k in examples]
            + [1]
        )
        order = np.argsort(x)
        a.plot(
            np.array(x)[order],
            np.array(y)[order],
            marker=marker,
            label=label,
            color=color,
            lw=1.15,
            ms=3.5,
        )
        a.scatter(x[-1], 1, s=68, edgecolors=color, facecolors="none", linewidth=1.1)
    a.legend(fontsize=7.1, frameon=False, loc="upper left")
    a.set(
        xlabel="Allowed error in satellite fraction (percentage points)",
        ylabel="Largest shift / calibration target",
        xlim=(-0.1, 6.3),
        ylim=(-0.03, 1.75),
    )
    a.set_title("A   Change the satellite fraction", loc="left", size=10, weight="bold")
    v = [
        100 * t["absolute_particle_half_difference_over_two"],
        100 * t["halo_half_difference_over_two_rms"],
        100 * p["fits"][names[0]]["96"]["hosts"]["sigma_delete_mode"],
    ]
    b.barh([2, 1, 0], v, height=0.45, color=["#889e9c", "#247a79", "#176279"])
    b.axvline(limit, color="#565f64", ls="--", lw=0.95, label="Required precision")
    for i, e in zip([2, 1, 0], v):
        b.text(e + 0.002, i, f"{e:.4f}%", va="center", fontsize=7.8)
    b.set(
        yticks=[2, 1, 0],
        yticklabels=["Split matter", "Split hosts", "Delete waves"],
        xlabel="Scale of variation in B (%)",
        xlim=(0, max(v) * 1.5),
        ylim=(-0.7, 2.65),
    )
    b.legend(loc="upper left", bbox_to_anchor=(0, -0.20), fontsize=7.1, frameon=False)
    b.set_title("B   Change the sampling", loc="left", size=10, weight="bold")
    finish(fig, "sahyadri-mixture.svg")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
