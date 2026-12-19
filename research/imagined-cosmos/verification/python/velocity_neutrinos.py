"""Boltzmann controls for the cold-plus-baryon velocity double ratio."""

import json
import sys
from pathlib import Path
import numpy as np
import camb
from classy import Class
from scipy.interpolate import PchipInterpolator
from velocity_theory import FINE, CHECK, curvature

H = 0.676
MATTER = 0.31
OBH = 0.0224
AS = 2.1e-9
NS = 0.965
EPOCHS = (0.096, 0.10, 1.52, 2.0)
K = np.unique(np.r_[FINE, CHECK])
MASSES = (0.0, 0.06, 0.12, 0.30)


def interpolate(k, y, points=K):
    return np.exp(
        PchipInterpolator(np.log(k), np.log(y), extrapolate=False)(np.log(points))
    )


def camb_velocity(mass, beta=0.0, accuracy=1.4, with_weyl=False):
    dt = 0.002
    zs = sorted(
        set(
            [
                round((1 + z) * np.exp(j * dt) - 1, 11)
                for z in EPOCHS
                for j in (-1, 0, 1)
            ]
        ),
        reverse=True,
    )
    p = camb.CAMBparams()
    p.WantCls = False
    p.Want_CMB = False
    p.WantTransfer = True
    p.set_cosmology(
        H0=100 * H,
        ombh2=OBH,
        omch2=MATTER * H**2 - OBH,
        mnu=mass,
        num_massive_neutrinos=int(mass > 0),
        neutrino_hierarchy="degenerate",
        nnu=3.044,
        TCMB=2.7255,
        tau=0.054,
    )
    p.omch2 -= p.omnuh2
    p.InitPower.set_params(As=AS, ns=NS, pivot_scalar=0.05)
    if beta:
        a = np.geomspace(1e-5, 1.0, 500)
        w = -1 + beta * a**3 / (1 + beta * (1 - a**3))
        p.set_dark_energy_w_a(a, w, dark_energy_model="ppf")
    p.set_accuracy(
        AccuracyBoost=accuracy, lAccuracyBoost=accuracy, lSampleBoost=accuracy
    )
    p.set_matter_power(
        redshifts=zs, kmax=0.6, k_per_logint=45, nonlinear=False, silent=True
    )
    p.Transfer.accurate_massive_neutrinos = True
    res = camb.get_results(p)

    def transfer(i, j):
        k, z, pow = res.get_linear_matter_power_spectrum(
            var1=i, var2=j, hubble_units=True, k_hunit=True
        )
        assert np.all(np.isfinite(pow[:, k >= 0.0004])) and np.all(
            pow[:, k >= 0.0004] > 0
        )
        # Very large scales can have sign-changing cross spectra outside this experiment.
        good = k >= 0.00025
        return z, np.stack([interpolate(k[good], row[good]) for row in pow])

    c, b = "v_newtonian_cdm", "v_newtonian_baryon"
    z, cc = transfer(c, c)
    _, bb = transfer(b, b)
    _, cb = transfer(c, b)
    _, dens = transfer("delta_nonu", "delta_nonu")
    assert np.max(abs(cb / np.sqrt(cc * bb) - 1)) < 1e-5
    fb = OBH / (OBH + p.omch2)
    v = np.sqrt((1 - fb) ** 2 * cc + 2 * fb * (1 - fb) * cb + fb**2 * bb)
    weyl = transfer("Weyl", "Weyl")[1] if with_weyl else None

    def ind(val):
        idx = np.argmin(abs(z - val))
        assert abs(z[idx] - val) < 1e-8
        return idx

    results = {}
    for epoch in EPOCHS:
        j = ind(epoch)
        fd = (
            np.sqrt(dens[ind((1 + epoch) * np.exp(-dt) - 1)])
            - np.sqrt(dens[ind((1 + epoch) * np.exp(dt) - 1)])
        ) / (2 * dt)
        results[str(epoch)] = dict(v=v[j], d=np.sqrt(dens[j]), fd=fd)
        if weyl is not None:
            results[str(epoch)]["weyl"] = np.sqrt(weyl[j])
    assert abs((p.omch2 + OBH + p.omnuh2) / H**2 - MATTER) < 2e-12
    return results, p.omch2


def class_velocity(mass, oc):
    model = Class()
    # In Newtonian gauge CLASS t_cdm and t_b are the velocity divergences.
    par = {
        "h": H,
        "omega_b": OBH,
        "omega_cdm": oc,
        "T_cmb": 2.7255,
        "A_s": AS,
        "n_s": NS,
        "tau_reio": 0.054,
        "gauge": "newtonian",
        "output": "mPk,mTk,vTk",
        "z_max_pk": 2.1,
        "P_k_max_h/Mpc": 0.8,
        "k_per_decade_for_pk": 90,
        "N_ur": 3.044 if mass == 0 else 2.0308,
    }
    if mass:
        par.update(N_ncdm=1, m_ncdm=mass, T_ncdm=0.71611)
    model.set(par)
    try:
        model.compute()
        vals = {}
        for z in EPOCHS:
            tr = model.get_transfer(z=z)
            k = tr["k (h/Mpc)"]
            fb = OBH / (OBH + oc)
            theta = (
                np.abs((1 - fb) * tr["t_cdm"] + fb * tr["t_b"])
                * (1 + z)
                / model.Hubble(z)
            )
            vals[str(z)] = {"v": interpolate(k, theta)}
        return vals
    finally:
        model.struct_cleanup()
        model.empty()


def contrast(rows, key):
    out = {}
    for name, low, high in [("paper", 0.10, 2.0), ("survey", 0.096, 1.52)]:
        y = np.log(rows[str(high)][key] / rows[str(low)][key])
        lo, mid, hi = np.interp(CHECK, K, y)
        out[name] = dict(
            log_T=float(hi - lo), T=float(np.exp(hi - lo)), I3=curvature(K, y)
        )
    return out


def run(root):
    dest = root / "verification/results"
    th = json.loads((dest / "velocity-theory.json").read_text())
    results = {}
    checks = []
    baseline = None
    for tag, beta in (
        ("constant_density", 0.0),
        ("representative_octic", th["beta_A"]),
    ):
        out = {}
        for mass in MASSES:
            curves, oc = camb_velocity(mass, beta)
            v = contrast(curves, "v")
            d = contrast(curves, "fd")
            row = {"CAMB": v, "density_difference": d, "omega_cdm_h2": oc}
            if tag == "constant_density":
                independent = contrast(class_velocity(mass, oc), "v")
                row["CLASS"] = independent
                checks.extend(
                    abs(independent[case][x] - v[case][x])
                    for x in ("I3", "log_T")
                    for case in v
                )
                if mass == 0:
                    baseline = curves
            if mass in (0.0, 0.30):
                refined = contrast(camb_velocity(mass, beta, accuracy=2.0)[0], "v")
                row["high_accuracy"] = refined
            out[str(mass)] = row
        for row in out.values():
            row["mass_increment"] = {
                case: {
                    v: row["CAMB"][case][v] - out["0.0"]["CAMB"][case][v]
                    for v in ("I3", "log_T")
                }
                for case in ("paper", "survey")
            }
        results[tag] = out
    # Power templates in (Mpc/h)^3, sampled on the release's 0.001 h/Mpc midpoint grid.
    assert baseline is not None
    template = {
        z: {
            "P_density": np.interp(FINE, K, r["d"] ** 2).tolist(),
            "P_velocity": np.interp(FINE, K, r["v"] ** 2).tolist(),
        }
        for z, r in baseline.items()
    }
    answer = dict(
        camb=camb.__version__,
        CLASS=__import__("classy").__version__,
        reference=dict(h=H, omega_m=MATTER, omega_b_h2=OBH, A_s=AS, n_s=NS),
        octic_beta=th["beta_A"],
        cases=results,
        independent_max_abs_log_contrast=max(checks),
        grid=FINE.tolist(),
        reference_templates=template,
    )
    high = max(
        abs(row["CAMB"][case][key] - row["high_accuracy"][case][key])
        for model in results.values()
        for row in model.values()
        if "high_accuracy" in row
        for case in ("survey", "paper")
        for key in ("I3", "log_T")
    )
    answer["CAMB_convergence"] = high
    (dest / "velocity-neutrinos.json").write_text(
        json.dumps(answer, indent=2, allow_nan=False) + "\n"
    )
    print("INDEPENDENT", max(checks), "CONVERGENCE", high)
    for tag, model in results.items():
        for m, row in model.items():
            print(tag, m, row["CAMB"]["paper"], row["mass_increment"]["survey"])
    if max(checks) > 5e-4 or high > 3e-4:
        raise ArithmeticError("Boltzmann comparison out of tolerance")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
