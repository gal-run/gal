"""Show measured particle coverage and velocity shifts at identical particle count."""

from pathlib import Path
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D


def run(root):
    result = json.loads(
        (root / "verification/results/particle-sampling.json").read_text()
    )
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.4,
            "svg.fonttype": "none",
            "svg.hashsalt": "SamplingCosmos",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#96a6ac",
            "text.color": "#1c3440",
            "axes.labelcolor": "#1c3440",
        }
    )
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.5, 3.0), layout="constrained")
    cols = ("#16627b", "#ac5439")
    labels = ("Uniform particle indices", "Contiguous file blocks")
    rows = result["samples"]
    seeds = sorted({x["case"].split("-")[1] for x in rows})
    x = np.arange(len(seeds))
    for i, (color, key, label) in enumerate(zip(cols, ("uniform", "blocks"), labels)):
        q = [d for d in rows if d["case"].startswith(key)]
        p = x + (i - 0.5) * 0.28
        a.bar(p, [100 * d["empty_fraction"] for d in q], color=color, width=0.26)
        b.errorbar(
            p,
            [100 * d["delta_log_velocity_at_k_0p10"] for d in q],
            fmt="os"[i],
            color=color,
            yerr=[100 * d["internal_mode_error"] for d in q],
            capsize=2.5,
            label=label,
            ms=4,
            lw=1.1,
        )
    a.set(
        xticks=x,
        xticklabels=["First", "Second", "Third"],
        xlabel="Fixed random draws",
        ylabel="Empty cells before interpolation (%)",
    )
    a.set_title(
        "A   Same count, different coverage", loc="left", size=10, weight="bold"
    )
    b.axhline(0, linewidth=0.6, color="#57676d")
    b.set(
        xticks=x,
        xticklabels=["First", "Second", "Third"],
        xlabel="Fixed random draws",
        ylabel="Velocity shift at k = 0.10 h/Mpc (%)",
    )
    b.set_title(
        "B   Shift relative to the dense matter reference",
        loc="left",
        size=10,
        weight="bold",
    )
    b.legend(fontsize=7.2, frameon=False, loc="upper left")
    for ax in (a, b):
        ax.grid(axis="y", lw=0.45, alpha=0.2)
        ax.set_axisbelow(True)
    path = root / "whitepaper/figures/particle-sampling.png"
    fig.savefig(path, metadata={"Date": None}, bbox_inches="tight")
    plt.close(fig)
    path.write_text(
        "\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
