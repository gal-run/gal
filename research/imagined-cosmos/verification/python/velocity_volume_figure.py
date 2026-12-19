"""Plot the component of Weyl growth left after removing primordial shape and epoch amplitudes."""

import json, sys
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm


def plot(root):
    d = json.loads((root / "verification/results/velocity-volume.json").read_text())
    full = d["whole_shape"]
    f = full["projected_field"]
    k, z = np.array(f["k"]), np.array(f["z"])
    g = 100 * np.array(f["log_amplitude"]).T
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8,
            "svg.fonttype": "none",
            "svg.hashsalt": "CosmosVelocity",
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.edgecolor": "#84949c",
            "text.color": "#192f3f",
            "axes.labelcolor": "#192f3f",
            "xtick.color": "#344955",
            "ytick.color": "#344955",
        }
    )
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(8.1, 3.1), gridspec_kw={"width_ratios": [1.24, 1.0]}
    )
    cmap = LinearSegmentedColormap.from_list("weyl", ["#935139", "#ede7da", "#315d72"])
    im = a.pcolormesh(
        k,
        z,
        g,
        shading="nearest",
        cmap=cmap,
        norm=TwoSlopeNorm(vmin=g.min(), vcenter=0, vmax=g.max()),
        rasterized=True,
    )
    a.contour(k, z, g, levels=[0], colors=["#514e46"], linewidths=0.6)
    cb = fig.colorbar(im, ax=a, pad=0.025)
    cb.set_label("Residual log amplitude (%)")
    a.set(xlabel=r"Wavenumber $k$ ($h$ Mpc$^{-1}$)", ylabel="Redshift", title="")
    a.set_title("A   Residual Weyl shape", loc="left", weight="bold", fontsize=10)
    vals = [
        d["fixed"]["D"],
        d["best_two_bands"]["D"],
        full["D_shape"],
        full["D_shape_k2"],
    ]
    labels = [
        "Nearby reference",
        "Best pair of shells",
        "All scales and epochs",
        r"With free $k^2$ per epoch",
    ]
    pos = np.arange(4)[::-1]
    b.barh(pos, vals, color=["#a35e49", "#587b87", "#244d62", "#81738b"], height=0.48)
    for x, y in zip(vals, pos):
        b.text(x + 0.045, y, f"{x:.2f}", va="center", fontsize=8)
    b.set_yticks(pos, labels, fontsize=7.5)
    b.set_xlim(0, 3.23)
    b.set_ylim(-0.7, 3.65)
    b.axvline(3, color="#565c62", ls="--", lw=1)
    b.set_xticks([0, 1, 2, 3])
    b.set_xlabel(r"Expected separation $D$ (noise units)")
    b.set_title("B   Ideal full sky", loc="left", weight="bold", fontsize=10)
    b.grid(axis="x", color="#d1d9db", lw=0.4)
    b.set_axisbelow(True)
    fig.subplots_adjust(left=0.08, bottom=0.2, right=0.99, top=0.87, wspace=0.69)
    dest = root / "whitepaper/figures/velocity-volume.png"
    fig.savefig(dest, metadata={"Date": None})
    plt.close(fig)
    dest.write_text("\n".join(s.rstrip() for s in dest.read_text().splitlines()) + "\n")


if __name__ == "__main__":
    plot(Path(sys.argv[1]))
