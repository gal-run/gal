"""Render exact expanding backgrounds with proportional late-time curvature."""
from pathlib import Path

import numpy as np


CURVATURES = (0.20, 0.40)


def hubble_ratio(volume, curvature):
    clock = 0.60
    charge = 0.05
    integration_constant = 1 - curvature - clock + charge
    return curvature + clock / volume**2 + integration_constant / volume**3 - charge / volume**4


def main():
    import matplotlib as mpl
    import matplotlib.pyplot as plt

    volume = np.geomspace(1, 100, 450)
    reference, doubled = CURVATURES
    assert np.isclose(hubble_ratio(1, reference), 1)
    assert np.isclose(hubble_ratio(1, doubled), 1)
    assert np.isclose(hubble_ratio(np.inf, doubled), 2 * hubble_ratio(np.inf, reference))
    assert np.all(hubble_ratio(volume, reference) > 0)
    assert np.all(hubble_ratio(volume, doubled) > 0)

    mpl.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "svg.hashsalt": "imagined-cosmos-neutral-sextic-matching",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": "#182732",
        "text.color": "#182732",
        "xtick.color": "#182732",
        "ytick.color": "#182732",
    })
    fig, ax = plt.subplots(figsize=(6.6, 3.45), layout="constrained")
    ax.set(xscale="log", xlim=(1, 100), ylim=(0.12, 1.06))
    ax.set_xlabel(r"Relative volume, $V/V_i$")
    ax.set_ylabel(r"Normalized squared Hubble rate, $H^2/H_i^2$")
    ax.set_xticks([1, 3, 10, 30, 100], labels=["1", "3", "10", "30", "100"])
    ax.grid(axis="y", color="#dfe6ea", linewidth=0.65)
    ax.set_axisbelow(True)
    for curvature, coefficient, color, linestyle in (
        (reference, r"$c_6$", "#164e70", "-"),
        (doubled, r"$2c_6$", "#9b411d", "--"),
    ):
        ax.plot(volume, hubble_ratio(volume, curvature), color=color, lw=2.35,
                linestyle=linestyle, label=coefficient)
        ax.text(20, curvature + 0.045, f"Asymptote {curvature:.2f}", color=color, size=9)
    ax.scatter([1], [1], color="#182732", s=23, clip_on=False, zorder=5)
    ax.annotate("Same initial rate", (1, 1), xytext=(1.55, 0.97),
                arrowprops={"arrowstyle": "-", "color": "#536573", "lw": 0.8},
                fontsize=9)
    ax.legend(loc="upper right", frameon=False, title="Finite coefficient")
    output = Path(__file__).with_name("neutral-sextic-matching.svg")
    fig.savefig(output, metadata={"Date": None})
    svg = output.read_text()
    output.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n")


if __name__ == "__main__":
    main()
