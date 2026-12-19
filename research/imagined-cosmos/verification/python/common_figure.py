"""Publication figures for observed cross-covariance and velocity calibration."""

import json, sys
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE = "#15546c"
WARM = "#a54c36"
GRAY = "#64747c"
TEAL = "#268078"


def run(root):
    folder = root / "verification/results"

    def get(k):
        return json.loads((folder / ("common-" + k + ".json")).read_text())

    cov = get("covariance")
    design = get("design")
    cal = get("calibration")["result"]
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.5,
            "svg.fonttype": "none",
            "svg.hashsalt": "CosmosCommonMode",
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.edgecolor": "#a2aeb4",
            "text.color": "#172a34",
            "axes.labelcolor": "#172a34",
            "xtick.color": "#263c45",
            "ytick.color": "#263c45",
        }
    )

    def save(fig, name):
        p = root / "whitepaper/figures" / ("common-" + name + ".svg")
        fig.savefig(p, metadata={"Date": None})
        plt.close(fig)
        p.write_text("\n".join(s.rstrip() for s in p.read_text().splitlines()) + "\n")

    fig, (a, b) = plt.subplots(1, 2, figsize=(8.15, 3.05), layout="constrained")
    for label, mark, c in [("fiducial", "s", WARM), ("conservative", "o", BLUE)]:
        mode = cov[label]["canonical"]
        a.plot(
            np.arange(1, len(mode) + 1),
            mode,
            marker=mark,
            lw=1.3,
            ms=3.6,
            color=c,
            label=label.title(),
        )
    a.set(
        xlabel="Ranked pair of observed combinations",
        ylabel="Canonical correlation",
        ylim=(0, 0.207),
        xticks=[1, 4, 8, 12, 16],
    )
    a.legend(frameon=False, fontsize=8)
    a.set_title(
        "A   How much do the probes share?", loc="left", fontsize=10, weight="bold"
    )
    x = np.arange(4)
    width = 0.31
    for dx, key, c, label in [
        (-width / 2, "released_foreground", BLUE, "Released lens bins"),
        (width / 2, "slice_dz_0.02", TEAL, "Narrow slice, Δz = 0.02"),
    ]:
        val = [
            design["orientation"][l][key]["0.1"]["relative_RSD_mu4"]
            for l in ("2dfloz", "2dfhiz", "cmass", "lowz")
        ]
        b.bar(x + dx, val, width, color=c, label=label)
    b.set_yscale("log")
    b.set_ylim(1e-4, 2)
    b.axhline(1, ls=":", lw=1, color=GRAY)
    b.set_xticks(x, ["2dFLOZ", "2dFHIZ", "CMASS", "LOWZ"], fontsize=7.6)
    b.set(
        ylabel=r"Radial response $5\langle\mu^4\rangle$",
        xlabel=r"Foreground selection at $k=0.10\,h\,\mathrm{Mpc}^{-1}$",
    )
    b.legend(frameon=True, framealpha=0.96, edgecolor="none", fontsize=7.0, loc="lower right")
    b.set_title("B   Which directions overlap?", loc="left", fontsize=10, weight="bold")
    for ax in (a, b):
        ax.grid(axis="y", lw=0.4, alpha=0.22)
        ax.set_axisbelow(True)
    save(fig, "volume")
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.15, 3.1), layout="constrained")
    z = np.array(cal["z"])
    u = np.array(cal["u"])
    a.axhline(0, color=GRAY, lw=0.8)
    a.plot(z, u, color=BLUE, lw=2.1)
    a.fill_between(z, 0, u, where=u <= 0, color=BLUE, alpha=0.16, interpolate=True)
    a.fill_between(z, 0, u, where=u >= 0, color=WARM, alpha=0.20, interpolate=True)
    a.set(xlabel="Redshift", ylabel=r"Calibration weight $u(z)$", xlim=(0, 2.3))
    a.set_title(
        "A   Which tracers need calibration?", loc="left", fontsize=10, weight="bold"
    )
    xx = np.geomspace(0.006, 8, 260)
    r = cal["rms_signal_equivalent_c2_Mpc_h_squared"]
    internal = cal["proxy_internal_sigma_c2"]
    lim = cal["external_sigma_required_3sigma"]
    floor = cal["unconstrained_D"]
    yy = np.sqrt(floor**2 + r * r / (internal**2 + xx**2))
    b.plot(xx, yy, color=BLUE, lw=2.2)
    b.axhline(3, color=GRAY, ls=":", lw=1)
    b.plot([lim, lim], [0.16, 3], color=WARM, ls="--", lw=1)
    b.scatter([lim], [3], color=WARM, s=26, zorder=4)
    b.annotate(
        f"{lim:.3f}",
        (lim, 3),
        xytext=(9, 4),
        textcoords="offset points",
        color=WARM,
        fontsize=8,
    )
    b.axhline(floor, color=TEAL, ls="--", lw=1)
    b.text(0.008, 0.39, "Uncalibrated limit", color=TEAL, fontsize=7)
    b.set_xscale("log")
    b.set(
        xlabel=r"External error on $C_\parallel$ [(Mpc/$h$)$^2$]",
        ylabel=r"Forecast separation $D$",
        ylim=(0.15, 4),
    )
    b.set_title(
        "B   What precision changes the test?", loc="left", fontsize=10, weight="bold"
    )
    for ax in (a, b):
        ax.grid(axis="y", lw=0.4, alpha=0.22)
        ax.set_axisbelow(True)
    save(fig, "calibration")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
