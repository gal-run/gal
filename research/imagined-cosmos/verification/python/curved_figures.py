"""An equal-tide example and the independently measured transverse distance requirements."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[1]


def draw():
    def read(name):
        return json.loads((ROOT / "results" / name).read_text())
    control = read("vacuum-shift.json")["two_tidal_observers"]
    geometry = read("curved-geometry-measurement.json")["rows"]
    x = np.linspace(0, .4, 121)
    profiles = []
    for b, radius, item in zip([-.5, -.125], [1, 2], control):
        def rhs(chi, state):
            a, v = state
            return v, .5 + 2*b*a**3-a/12+a/(chi+radius)**2
        sol = solve_ivp(rhs, (0, .4), [1., -.5], t_eval=x, method="Radau",
                        rtol=1e-12, atol=2e-14)
        assert sol.success and abs(sol.y[0,-1]-item["scale_at_chi_point_four"]) < 2e-12
        profiles.append(sol.y[0])
    plt.rcParams.update({"svg.hashsalt":"IC-curved-optics-20261129",
                         "font.size":8, "axes.labelcolor":"#253a42", "axes.edgecolor":"#66757c",
                         "xtick.color":"#40565f", "ytick.color":"#40565f"})
    fig, (left, right) = plt.subplots(1, 2, figsize=(6.35, 2.65), layout="constrained")
    blue, red = "#214d66", "#a34b32"
    line, = left.plot(x, 1e3*(profiles[1]-profiles[0]), color=blue, lw=1.9, label="Integrated histories")
    approx, = left.plot(x, 1e3*x**3/6, ls="--", color=red, lw=1.35, label=r"Leading term  $\chi^3/6$")
    left.set(xlim=(0,.4), ylim=(0,11), xlabel=r"Radial distance  $\chi$  (model units)",
             ylabel=r"Scale-factor difference  $\times\,10^3$")
    left.legend(handles=[line,approx], loc="upper left", frameon=False, fontsize=7)
    d = np.linspace(0, np.pi/2, 240)
    right.plot(d, np.sinc(d/np.pi), color=blue, lw=1.8)
    for row, color, dx, dy in zip(geometry,[blue,red], [8,-3], [-11,10]):
        u, v = row["closed_curvature_limit"], row["required_lower_distance_ratio"]
        right.scatter(u,v, s=18, color=color, zorder=3)
        name = "Pantheon" if row["survey"]=="Pantheon" else "DES weighted"
        right.annotate(name, (u,v), xytext=(dx,dy), textcoords="offset points",
                       fontsize=7, color=color, ha="left" if dx>0 else "right")
    right.set(xlim=(0,np.pi/2), ylim=(.61,1.03),
              xlabel=r"Radial distance / curvature radius  $\delta$", ylabel=r"Transverse / radial distance  $D_M/\chi$")
    for ax in (left,right):
        ax.spines[["top","right"]].set_visible(False)
        ax.tick_params(length=3, labelsize=7)
    out=ROOT.parent/"whitepaper/figures/curved-optics.png"
    fig.savefig(out,metadata={"Date":None})
    plt.close(fig)
    out.write_text("\n".join(line.rstrip() for line in out.read_text().splitlines())+"\n")


if __name__ == "__main__":
    draw()
