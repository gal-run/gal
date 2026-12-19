"""Transport the registered growth law to the survey epochs and test tracer velocity bias."""

import json
import sys
from pathlib import Path
import numpy as np
from gravity_bench import designer, shape
from same_note_growth import posterior, quantile, solution

FINE = (np.arange(400) + 0.5) * 0.001
CHECK = np.array([0.03, 0.06, 0.10])


def curvature(k, y):
    a, b, c = np.interp(CHECK, k, y)
    w = (CHECK[1] ** 2 - CHECK[0] ** 2) / (CHECK[2] ** 2 - CHECK[0] ** 2)
    return float(b - (1 - w) * a - w * c)


def summarize(k, y):
    """Project additive terms in log velocity; exact independent of normalization."""
    s, m, l = np.interp(CHECK, k, y)
    delta = l - s
    k2, k1 = CHECK[-1] ** 2, CHECK[0] ** 2
    # A single high-redshift response that cancels the physical short-to-long ratio.
    keep = np.linspace(0.03, 0.10, 141)
    t = np.interp(keep, k, y)
    x = (keep / 0.10) ** 2
    fits = {}
    for order in (0, 1, 2):
        design = np.polynomial.polynomial.polyvander(x, order)
        co = np.linalg.lstsq(design, t, rcond=None)[0]
        rem = t - design @ co
        fits[str(order)] = {
            "coefficients_in_scaled_k2": co.tolist(),
            "max_abs_log_residual": float(max(abs(rem))),
            "rms_log_residual": float(np.sqrt(np.mean(rem**2))),
            "residual_peak_to_peak": float(np.ptp(rem)),
        }
    cancel = -delta / (k2 - k1)
    inverse = np.exp(-delta)
    rational = (inverse - 1) / (k2 - inverse * k1)
    I = curvature(k, y)
    # A direct test on a contaminant added to the input, not just a fit residual.
    assert abs(curvature(k, np.asarray(y) + 0.7 + cancel * k**2) - I) < 3e-12
    assert abs(np.exp(delta) * (1 + rational * k2) / (1 + rational * k1) - 1) < 1e-12
    return dict(
        log_T=float(delta),
        T=float(np.exp(delta)),
        I3=I,
        exp_I3=float(np.exp(I)),
        retained_triplet_abs=float(abs(I / delta)) if abs(delta) > 1e-11 else None,
        cancel_log_velocity_c2_Mpc_h_squared=float(cancel),
        cancel_linear_velocity_c2_Mpc_h_squared=float(rational),
        log_velocity_c2_for_one_percent=float(np.log(1.01) / (k2 - k1)),
        fits=fits,
    )


def run(root):
    base = root / "verification/results"
    g = json.loads((base / "gravity-bench.json").read_text())
    amp = g["caps"]["0.0001"]["roots"][0]
    bao = json.loads((root / "data/dr2-exact/bao.json").read_text())
    survey = json.loads((base / "same-note-windows.json").read_text())["tracers"]["QSO"]
    ma, ba, wa = posterior(bao, 80, True)
    mb, _, wb = posterior(bao, 80, False)
    z = np.unique(np.r_[0.096, 0.10, 1.52, 2.0, survey["z"]])
    ix = lambda zz: np.searchsorted(z, zz)
    axes = {
        "paper": (0.10, 2.0),
        "survey": (0.096, 1.52),
        "quasar_radial": (0.096, None),
    }
    k = np.unique(np.r_[FINE, np.linspace(0.03, 0.10, 141), CHECK])
    _, v = np.split(solution(ma, ba)(-np.log1p(z)), 2)

    def ratio(velocity, zlo, zhi):
        norm = velocity[..., ix(zlo)]
        if zhi is not None:
            return velocity[..., ix(zhi)] / norm
        return (velocity[..., ix(survey["z"])] @ np.array(survey["weight"])) / norm

    A = {k: float(wa @ ratio(v, *ends)) for k, ends in axes.items()}
    runs = {name: [] for name in axes}
    profile = shape(mb)
    for start in range(0, len(k), 15):
        ks = k[start : start + 15]

        # The background depends on matter fraction but not mode, so reuse its regular solution.
        def tiled(x):
            return [np.tile(s, (len(ks),) + (1,) * (s.ndim - 1)) for s in profile(x)]

        samples = designer(np.tile(mb, len(ks)), [amp], np.repeat(ks, len(mb)), tiled)(
            z
        )[0]
        v = samples.reshape(len(ks), len(mb), len(z))
        for name, ends in axes.items():
            runs[name].append(ratio(v, *ends))
    result = {}
    for name, blocks in runs.items():
        sample = np.concatenate(blocks)
        b = sample @ wb
        yi = np.log(b)
        spec = summarize(k, yi)
        l, m, h = np.searchsorted(k, CHECK)
        paired_T = sample[h] / sample[l]
        w = (CHECK[1] ** 2 - CHECK[0] ** 2) / (CHECK[2] ** 2 - CHECK[0] ** 2)
        paired_I = (
            np.log(sample[m]) - (1 - w) * np.log(sample[l]) - w * np.log(sample[h])
        )
        spec.update(
            A_growth=A[name],
            B_growth=b.tolist(),
            T_paired=quantile(paired_T, wb),
            I3_paired=quantile(paired_I, wb),
        )
        result[name] = spec
        print(
            name,
            {
                q: spec[q]
                for q in (
                    "T",
                    "I3",
                    "retained_triplet_abs",
                    "cancel_log_velocity_c2_Mpc_h_squared",
                    "cancel_linear_velocity_c2_Mpc_h_squared",
                )
            },
            "max residuals",
            [s["max_abs_log_residual"] for s in spec["fits"].values()],
        )
    assert abs(result["paper"]["T_paired"]["mean"] - 0.9423328106345576) < 2e-7
    doc = dict(
        f_R0=-amp,
        k_h_Mpc=k.tolist(),
        omega_m_A=float(wa @ ma),
        beta_A=float(wa @ ba),
        omega_m_B=float(wb @ mb),
        epochs=result,
        velocity_bias="Log tracer response difference high minus low. The reported positive cancellation coefficient multiplies the rival to erase its split. The opposite sign in log response mimics the rival in Octic.",
    )
    (base / "velocity-theory.json").write_text(
        json.dumps(doc, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
