"""Lensing potential of Deser and Woodard's 2019 nonlocal model, from the order-k^2 equations of the previous unit.

Registered in private record monorepo#5518 comment 7566377757 .
Usage: nonlocal_lensing_identities.py <nonlocal-growth-identities.json> <nonlocal-lensing-identities.json>

The previous unit recorded, at order k^2, the time-time equation (equal to the source `src`), the trace-free
space-space equation (equal to zero), dY = 0 and dU = 4 V (Psi - 2 Phi). In general relativity (F = 1, dU = 0, dY = 0)
both potentials equal -src a_s^2 / 2.
"""
import json
import sys

import sympy


def main(previous_path, out_path):
    prev = json.load(open(previous_path))
    F, V, Phi, Psi, src, a_s, f_Y, dU, dY = sympy.symbols("F V Phi Psi src a_s f_Y dU dY")
    loc = dict(F=F, V=V, Phi=Phi, Psi=Psi, a_s=a_s, f_Y=f_Y, dU=dU, dY=dY)
    time_time = sympy.sympify(prev["metric_k2"]["time_time"], locals=loc)
    trace_free = sympy.sympify(prev["metric_k2"]["trace_free"], locals=loc)
    pert = {k: sympy.sympify(v, locals=loc) for k, v in prev["perturbations"].items()}
    gr = -src * a_s ** 2 / 2
    checks = []

    def record(name, expr, expected=True):
        holds = bool(sympy.simplify(expr) == 0)
        checks.append(dict(name=name, holds=holds, expected=expected))
        return holds

    # The sum of the potentials from the two metric equations alone, with dU and dY left free.
    free = sympy.solve([time_time - src, trace_free], [Phi, Psi], dict=True)[0]
    sum_free = sympy.simplify(free[Phi] + free[Psi])
    record("Phi + Psi from the two metric equations with dU and dY free: -src a_s^2 / F", sum_free - (-src * a_s ** 2 / F))
    # The full solution with the recorded perturbations.
    eqs = [(time_time - src).subs({dU: pert["dU"], dY: pert["dY"]}), trace_free.subs({dU: pert["dU"], dY: pert["dY"]})]
    full = sympy.solve(eqs, [Phi, Psi], dict=True)[0]
    mu_psi = sympy.simplify(full[Psi] / gr)
    mu_phi = sympy.simplify(full[Phi] / gr)
    sigma = sympy.simplify((full[Phi] + full[Psi]) / (2 * gr))
    record("mu_psi equals the previous unit's (F + 8V)/(F(F + 6V))", mu_psi - sympy.sympify(prev["mu_psi"], locals=loc))
    record("mu_phi equals the previous unit's (F + 4V)/(F(F + 6V))", mu_phi - sympy.sympify(prev["mu_phi"], locals=loc))
    record("Sigma = (Phi + Psi)/(Phi + Psi)_GR = 1/F", sigma - 1 / F)
    record("Sigma independent of V", sympy.diff(sigma, V))
    record("general relativity limit F = 1, V = 0: Sigma = 1", sigma.subs({F: 1, V: 0}) - 1)
    record("control: Sigma is not 1/F^2", sigma - 1 / F ** 2, expected=False)
    record("control: Sigma is not mu_psi", sigma - mu_psi, expected=False)
    ok = all(c["holds"] == c["expected"] for c in checks)
    out = dict(sympy=sympy.__version__, established=ok, sigma=str(sigma), mu_psi=str(mu_psi), mu_phi=str(mu_phi),
               sum_with_dU_free=str(sum_free), checks=checks, required=len(checks),
               holding_as_expected=sum(c["holds"] == c["expected"] for c in checks))
    json.dump(out, open(out_path, "w"), indent=1)
    print("sigma:", sigma, "| established:", ok, "| checks as expected:", out["holding_as_expected"], "of", len(checks))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
