"""Build and verify the three-dimensional replay of Figure 1 in the mono-whitepaper."""
import argparse
from hashlib import sha256
import json
import base64
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad, solve_ivp


ROOT = Path(__file__).resolve().parents[2]
FIGURES = ROOT / "whitepaper" / "figures"
sys.path.insert(0, str(FIGURES))
from neutral_sextic_matching import CURVATURES, hubble_ratio
from flight_field import field

MARKER = "__PAPER_TRAJECTORIES__"
PAGE = ROOT / "public" / "condensate-expansion-3d.html"
TEMPLATE = FIGURES / "condensate-expansion-3d.template.html"


def trajectories():
    times = np.linspace(0, 2, 201)
    branches = []
    max_error = 0.0
    for curvature in CURVATURES:
        def rate(log_scale):
            return np.sqrt(hubble_ratio(np.exp(3*log_scale), curvature))

        path = solve_ivp(lambda t, x: rate(x), (0, times[-1]), [0.0],
                         t_eval=times, rtol=2e-12, atol=1e-14, method="DOP853")
        if not path.success or len(path.t) != len(times):
            raise ArithmeticError("Incomplete expansion trajectory")
        log_scale = path.y[0]
        # Independent clock inversion on the same Figure 1 background.
        for i in range(0, len(times), 10):
            inverse, _ = quad(lambda x: 1/rate(x), 0, log_scale[i], epsabs=2e-12)
            max_error = max(max_error, abs(inverse-times[i]))
        scale = np.exp(log_scale)
        rates = rate(log_scale)
        if scale[0] != 1 or rates[0] != 1 or not np.all(np.diff(scale) > 0):
            raise ArithmeticError("The initial conditions or expanding branch changed")
        branches.append({"curvature": curvature,
                         "scale": np.round(scale, 9).tolist(),
                         "rate": np.round(rates, 9).tolist()})
    if max_error > 2e-10 or not all(b > a for a,b in zip(branches[0]["scale"][1:], branches[1]["scale"][1:])):
        raise ArithmeticError("Mismatch between the proper-time expansion and Figure 1")
    return {"clock_step": float(times[1]), "branches": branches}, max_error


def render():
    data, error = trajectories()
    template = TEMPLATE.read_text()
    if template.count(MARKER) != 1:
        raise ValueError("The interactive template needs exactly one trajectory slot")
    data["figure_sha256"] = sha256((FIGURES / "neutral_sextic_matching.py").read_bytes()).hexdigest()
    data["template_sha256"] = sha256(TEMPLATE.read_bytes()).hexdigest()
    data["engine_sha256"] = sha256((FIGURES / "vendor" / "three-cosmos.min.js").read_bytes()).hexdigest()
    fragment = template.replace(MARKER, json.dumps(data, separators=(",", ":"), allow_nan=False))
    score = (FIGURES / "cosmos-sound.js").read_text()
    fragment = fragment.replace("__SCORE__", score)
    engine = (FIGURES / "vendor" / "three-cosmos.min.js").read_bytes()
    license_text = (FIGURES / "vendor" / "THREE-LICENSE.txt").read_text()
    if sha256(engine).hexdigest() != "cdf2ebbe1ae5e3ebfac09c931f5dc43e64a6f863a876a0277806c133f0cbe1cb":
        raise ValueError("The graphics engine differs from the pinned Three.js build")
    if fragment.count("__PINNED_THREE_ENGINE__") != 1:
        raise ValueError("The simulation must contain one copy of the graphics engine")
    fragment = fragment.replace("__PINNED_THREE_ENGINE__", "/* Three.js r180"+chr(10)+license_text+"*/"+chr(10)+engine.decode())
    wrapper = (FIGURES / "condensate-expansion-3d-shell.html").read_text()
    if wrapper.count("<!-- simulation -->") != 1:
        raise ValueError("The standalone page needs exactly one simulation slot")
    return fragment, wrapper.replace("<!-- simulation -->", fragment), error, data


def survey_companions():
    """Use the survey releases the paper actually compares, retaining their distinct roles."""
    root = Path(__file__).resolve().parents[2]
    read = lambda name: json.loads((root / name).read_text())
    data = read("verification/results/gft-stabilized-growth.json")["consensus"]
    growth = []
    for tracer, sample in data.items():
        for i, (z, kind, value) in enumerate(zip(sample["z"], sample["kinds"], sample["observed"])):
            if kind == "f_sigma8":
                growth.append(dict(tracer=tracer, z=z, value=value, sigma=sample["covariance"][i][i]**.5))
    cmb = read("data/dr2-exact/cmb-prior.json")
    cmb_names = ["θ* · acoustic angle", "ω_b · physical baryon density", "ω_bc · baryons plus cold dark matter"]
    cmb_rows = [dict(name=name, value=v, sigma=cmb["cov"][i][i]**.5)
                for i,(name,v) in enumerate(zip(cmb_names,cmb["mean"]))]
    sn = []
    for key, name in [("pantheonplus","Pantheon+"),("desy5","DES-SN5YR"),("desdovekie","DES-Dovekie"),("union3","Union3")]:
        d = read("data/dr2-exact/sn-"+key+".json")
        sn.append(dict(name=name, count=d["n_supernovae"], knots=d["knots"], binned=key=="union3"))
    return dict(forecast=read("verification/results/survey-growth-forecast.json"), response=read("verification/results/growth-response.json"), growth=growth, cmb=cmb_rows, sn=sn)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", action="store_true", help="Update the standalone browser demo.")
    modes.add_argument("--check", action="store_true", help="Verify the committed demo, the default.")
    parser.add_argument("--fragment", type=Path, help="Also export the same interactive view for an embedded host.")
    args = parser.parse_args()
    fragment, standalone, error, data = render()
    flight = (FIGURES / "cosmic-flight.template.html").read_text()
    for token, value in (("__PAPER_TRAJECTORIES__", json.dumps(data, separators=(",", ":"))),
                         ("__FLIGHT_FIELD__", json.dumps(field(), separators=(",", ":"))),
                         ("__M74_PHOTO__", base64.b64encode((FIGURES / "m74-webb.webp").read_bytes()).decode("ascii")),
                         ("__SURVEY_COMPANIONS__", json.dumps(survey_companions(), separators=(",", ":"))),
                         ("__SURVEY_ATLAS__", (FIGURES / "survey-atlas.js").read_text()),
                         ("__SURVEY_DATA__", json.dumps(json.loads((Path(__file__).resolve().parents[1] /
                             "results/survey-prediction.json").read_text()), separators=(",", ":"))),
                         ("__SCORE__", (FIGURES / "cosmos-sound.js").read_text())):
        if flight.count(token) != 1:
            raise ValueError(f"Invalid number of {token} slots in flight template")
        flight = flight.replace(token, value)
    flight_path = PAGE.with_name("cosmic-flight.html")
    if args.write:
        PAGE.write_text(standalone)
        flight_path.write_text(flight)
    elif PAGE.read_text() != standalone or flight_path.read_text() != flight:
        parser.exit(1, "The simulation differs from the paper. Rebuild with --write.\n")
    if args.fragment:
        args.fragment.write_text(fragment)
    print(f"Figure 1 replay: {len(data['branches'][0]['scale'])} shared times, max inverse-clock error {error:.3e}.")
    for branch in data["branches"]:
        print(f"curvature={branch['curvature']:.2f}  a/a_i={branch['scale'][-1]:.8f}  H/H_i={branch['rate'][-1]:.8f}")


if __name__ == "__main__":
    main()
