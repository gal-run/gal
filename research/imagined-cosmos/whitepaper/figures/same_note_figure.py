"""Generate the article's vector figure from the frozen experiment and measured pair distributions."""

from pathlib import Path
import json, sys
import numpy as np
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import MaxNLocator


def draw(root):
    get = lambda name: json.loads((root / "verification/results" / name).read_text())
    w = get("same-note-windows.json")["tracers"]
    r = get("same-note-growth.json")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "svg.fonttype": "path",
            "svg.hashsalt": "same-note-1",
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    fig, (a, b) = plt.subplots(2, 1, figsize=(6.2, 5.2), layout="constrained")
    for label, key, color in [
        ("Luminous red galaxies", "LRGpCMASS", "#91421d"),
        ("Quasars", "QSO", "#23647a"),
    ]:
        z = np.array(w[key]["z"])
        v = np.array(w[key]["weight"]) / 0.01
        a.fill_between(z, 0, v, color=color, alpha=0.12)
        a.plot(z, v, label=label, color=color, lw=1.7)
    a.set(
        xlabel="Pair-midpoint redshift",
        ylabel="Normalized pair density",
        xlim=(0.55, 2.25),
        ylim=(0, None),
    )
    a.legend(frameon=False)
    a.set_title(
        "(a)  Measured pair-redshift weights",
        loc="left",
        fontweight="bold",
        fontsize=10,
    )
    labels = ["R(2)", "Galaxy window", "Quasar window"]
    x = np.arange(3)
    for j, (model, label, col, marker) in enumerate(
        [
            ("one", "One response coefficient", "#23647a", "o"),
            ("two", "Two response coefficients", "#91421d", "D"),
        ]
    ):
        v = [100 * r["gaps"][k][model] for k in ["2.0", "LRGpCMASS", "QSO"]]
        b.vlines(x + (j - 0.5) * 0.115, 0, v, color=col, linewidth=1.6)
        b.scatter(
            x + (j - 0.5) * 0.115, v, s=32, marker=marker, c=col, label=label, zorder=3
        )
    b.axhline(0, color="#454545", lw=0.65)
    b.axhspan(-1, 1, color="#627767", alpha=0.09)
    b.set(
        xlim=(-0.55, 2.55),
        xticks=x,
        xticklabels=labels,
        ylabel="100 ln (mean A / mean B)",
        ylim=(-1.8, 6.8),
    )
    b.yaxis.set_major_locator(MaxNLocator(6))
    b.legend(frameon=False, loc="upper right", fontsize=8)
    b.set_title(
        "(b)  The forecast depends on the allowed gravity response",
        loc="left",
        fontweight="bold",
        fontsize=10,
    )
    fig.savefig(root / "whitepaper/figures/same-note.png", metadata={"Date": None})

    output = root / "whitepaper/figures/same-note.png"
    output.write_text(
        "\n".join(line.rstrip() for line in output.read_text().splitlines()) + "\n"
    )


if __name__ == "__main__":
    draw(Path(sys.argv[1]))
