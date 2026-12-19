"""The complete sequestering universe: a field on a linear slope in a closed universe with dust. Nothing is copied from the Lean module.

Units: lengths and times in the matter length A (rho_m/3M^2 = A/R^3), a = R/A, x = phi/M, slope sig = m^3 A^2/(3M).
    h^2 = cm/a^3 + r/a^4 + y^2/6 + sig x - ck/a^2,   y = x',   y' = -3 h y - 3 sig.
Three stretches. Expansion: N = ln a is the clock and h comes from the constraint itself, so the constraint cannot drift.
Around the turn: proper time, with h a state. Collapse: N again, down to where the field's kinetic energy is all that is left.
The running integrals are carried as ratios to a^3 (lifetime t, v = Vol, k = Kin, b = Field, w = int a, q = int 1/a, each over a^3
except t), which stay finite at any size. In the last stretch Kin grows by |P|/(3 sqrt 6) per unit of ln(density), so each universe
satisfies the global constraint at exactly one cutoff density, returned as ln_rho_star.
"""
import hashlib
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
RTOL, ATOL = 1e-11, 1e-14
A_START, REST_END, NEAR_TURN = 1e-10, 1e-13, 0.2
S6 = math.sqrt(6.0)
LOG_SIGMA = [round(-6 + 0.1*i, 1) for i in range(101)]
X_START = [round(-5 + 0.25*i, 2) for i in range(141)]
BORDER_LOG_SIGMA = sorted({round(-5 + 0.5*i, 2) for i in range(12)} | {round(-2.7 + 0.05*i, 2) for i in range(25)})
BORDER_TARGETS = [1.6, 2.0, 3.0, 5.0, 10.0, 30.0, 100.0]
ESCAPE = [math.log(3.0)]                                  # ln of the scale factor past which a classified universe counts as escaped
THRESHOLDS = [0.01, 0.1, 0.5]
MERGED_LEFTOVER = 0.48400509
SECOND_ROUTE = [(1e-5, 20.0), (1e-4, 10.0), (1e-3, 25.0), (1e-3, -2.0), (1e-2, 5.0), (1e-2, 12.0), (0.1, 0.5), (0.1, 1.2), (1.0, 0.1),
                (1.0, -1.0), (3.0, 0.03), (10.0, 0.0)]


def cutoffs():
    """ln(rho_cut/rho_crit) for the four registered cutoffs, H0 = 70 km/s/Mpc, CODATA 2022."""
    hbar, mpc = 6.582119569e-25, 3.0856775814913673e22      # GeV s, m
    planck = 1.220890e19                                     # GeV
    reduced = planck/math.sqrt(8*math.pi)
    critical = 3*(hbar*70e3/mpc)**2*reduced**2               # GeV^4
    named = {"MeV": 1e-3**4, "electroweak": 100.0**4, "reduced Planck": reduced**4, "Planck": planck**4}
    return {name: math.log(rho/critical) for name, rho in named.items()}


def accel(N, x, y, sig, r, cm):
    return -0.5*cm*math.exp(-3*N) - r*math.exp(-4*N) - y*y/3 + sig*x


def density(N, x, y, sig, r, cm):
    return cm*math.exp(-3*N) + r*math.exp(-4*N) + y*y/6 + sig*x


def gross(N, x, y, sig, r, cm, ck):
    return cm*math.exp(-3*N) + r*math.exp(-4*N) + y*y/6 + abs(sig*x) + ck*math.exp(-2*N)


def rate2(N, x, y, sig, r, cm, ck):
    return density(N, x, y, sig, r, cm) - ck*math.exp(-2*N)


# Expansion and collapse, clock N. State: t, x, y, v, k, b, w, q.
def rhs_fold(N, u, sig, r, cm, ck, sign):
    t, x, y, v, k, b, w, q = u
    h = sign*math.sqrt(max(rate2(N, x, y, sig, r, cm, ck), 1e-30*gross(N, x, y, sig, r, cm, ck)))
    return [1/h, y/h, -3*y - 3*sig/h, 1/h - 3*v, y*y/(3*h) - 3*k, x/h - 3*b, math.exp(-2*N)/h - 3*w, math.exp(-4*N)/h - 3*q]


def fold_acc(N, u, sig, r, cm, ck, sign):
    return accel(N, u[1], u[2], sig, r, cm)


def fold_near_turn(N, u, sig, r, cm, ck, sign):
    return rate2(N, u[1], u[2], sig, r, cm, ck) - NEAR_TURN*gross(N, u[1], u[2], sig, r, cm, ck)


def fold_escape(N, u, sig, r, cm, ck, sign):
    return N - ESCAPE[0]


def fold_end(N, u, sig, r, cm, ck, sign):
    x, y = u[1], u[2]
    return (cm*math.exp(-3*N) + r*math.exp(-4*N) + abs(sig*x) + ck*math.exp(-2*N))/(y*y/6) - REST_END


# Around the turn, clock t. State: N, h, x, y, v, k, b, w, q.
def rhs(t, s, sig, r, cm, ck):
    N, h, x, y, v, k, b, w, q = s
    return [h, accel(N, x, y, sig, r, cm) - h*h, y, -3*h*y - 3*sig, 1 - 3*h*v, y*y/3 - 3*h*k, x - 3*h*b,
            math.exp(-2*N) - 3*h*w, math.exp(-4*N) - 3*h*q]


def ev_acc(t, s, sig, r, cm, ck):
    return accel(s[0], s[2], s[3], sig, r, cm)


def ev_turn(t, s, sig, r, cm, ck):
    return s[1]


def ev_collapse(t, s, sig, r, cm, ck):
    N, h, x, y = s[:4]
    return (h*h if h < 0 else -h*h) - NEAR_TURN*gross(N, x, y, sig, r, cm, ck)


def ev_escape(t, s, sig, r, cm, ck):
    return s[0] - ESCAPE[0]


fold_near_turn.terminal, fold_near_turn.direction = True, -1
fold_escape.terminal, fold_escape.direction = True, 1
fold_end.terminal = True
ev_turn.direction = -1
ev_collapse.terminal, ev_collapse.direction = True, 1
ev_escape.terminal, ev_escape.direction = True, 1


def start(sig, xi, r):
    """Regular start deep in the first era: dust (r = 0) or radiation. Relative corrections are of order a."""
    if r == 0:
        a = A_START
        t = 2*a**1.5/3
        u = [t, xi - sig*t*t/2, -sig*t, t/3, sig*sig*t**3/15, xi*t/3 - sig*t**3/10, 0.4*a**-0.5, 2*a**-2.5]
    else:
        a = min(A_START, 1e-6*r)
        t = a*a/(2*math.sqrt(r))
        u = [t, xi - 0.6*sig*t*t, -1.2*sig*t, 0.4*t, 8*sig*sig*t**3/75, 0.4*xi*t - 2*sig*t**3/15, 1/(3*math.sqrt(r)), a**-2/math.sqrt(r)]
    return math.log(a), u


def start_late(sig, x0=12.0):
    """Slow-roll attractor of the limit without matter or curvature; earlier history is suppressed by a^-3."""
    y = 0.0
    for _ in range(60):
        h = math.sqrt(sig*x0 + y*y/6)
        y = -sig/h
    return 0.0, [0.0, x0, y, 1/(3*h), y*y/(9*h), h/(3*sig), 0.0, 0.0]


def universe(sig, xi, r=0.0, late=False, dense=False, classify=None):
    """Integrate one universe from the bang into the kinetic stretch of the collapse.

    With classify = A, stop as soon as the scale factor passes A: the universe counts as escaped."""
    cm, ck = (0.0, 0.0) if late else (1.0, 1.0)
    if classify:
        ESCAPE[0] = math.log(classify)
    args = (sig, r, cm, ck)
    n0, u0 = start_late(sig) if late else start(sig, xi, r)
    grow = solve_ivp(rhs_fold, (n0, n0 + 1e4), u0, method="DOP853", rtol=RTOL, atol=ATOL, args=args + (1.0,), dense_output=dense,
                     events=[fold_acc, fold_near_turn] + ([fold_escape] if classify else []))
    if classify and len(grow.t_events[2]):
        return dict(sig=sig, xi=xi, r=r, ok=True, escaped=True)
    if grow.status != 1:
        return dict(sig=sig, xi=xi, r=r, ok=False, why="expansion did not approach a turn")
    n1, u1 = grow.t[-1], grow.y[:, -1]
    turn = solve_ivp(rhs, (u1[0], u1[0] + 1e9), [n1, math.sqrt(rate2(n1, u1[1], u1[2], *args)), *u1[1:]], method="DOP853", rtol=RTOL,
                     atol=ATOL, args=args, dense_output=dense, events=[ev_acc, ev_turn, ev_collapse] + ([ev_escape] if classify else []))
    if classify and len(turn.t_events[3]):
        return dict(sig=sig, xi=xi, r=r, ok=True, escaped=True)
    if turn.status != 1 or not len(turn.t_events[1]):
        return dict(sig=sig, xi=xi, r=r, ok=False, why="no collapse before the time limit")
    s = turn.y[:, -1]
    drift = abs(rate2(s[0], s[2], s[3], *args) - s[1]**2)/s[1]**2
    fall = solve_ivp(rhs_fold, (s[0], s[0] - 400.0), [turn.t[-1], *s[2:]], method="DOP853", rtol=RTOL, atol=ATOL, args=args + (-1.0,),
                     events=[fold_end])
    if fall.status != 1:
        return dict(sig=sig, xi=xi, r=r, ok=False, why="kinetic stretch not reached")
    N, (t, x, y, v, k, b, w, q) = fall.t[-1], fall.y[:, -1]
    h = -math.sqrt(rate2(N, x, y, *args))
    ln_rho_e = math.log(density(N, x, y, sig, r, cm))
    matter = cm*t*math.exp(-3*N)
    ln_rho_star = ln_rho_e - 3*S6*(k - 4*sig*b - matter)/abs(y)                              # from the definition of the constraint
    curved = ln_rho_e - 4 - 3*S6*(k + matter + 4*r*q/3 - 8*ck*w/3)/abs(y)                    # with the potential eliminated
    apex = turn.y_events[1][0]
    crossings = [(float(n), density(n, uu[1], uu[2], sig, r, cm)) for n, uu in zip(grow.t_events[0], grow.y_events[0])]
    crossings += [(float(ss[0]), density(ss[0], ss[2], ss[3], sig, r, cm))
                  for tt, ss in zip(turn.t_events[0], turn.y_events[0]) if tt < turn.t_events[1][0]]
    rising = accel(n0, u0[1], u0[2], sig, r, cm) < 0          # the first crossing starts an accelerated stretch
    n_acc, begin, rho_end = 0.0, (None if rising else n0), None
    for n, rho in crossings:
        if rising:
            begin = n
        else:
            n_acc += n - begin
            rho_end = rho
        rising = not rising
    out = dict(sig=sig, xi=xi, r=r, ok=True, ln_rho_star=float(ln_rho_star), lifetime=float(t), ln_vol=float(math.log(v) + 3*N),
               ln_momentum=float(3*N + math.log(abs(y))), mean_field=float(b/v), n_turn=float(apex[0]), x_turn=float(apex[2]),
               n_acc=float(n_acc), ln_rho_end=(math.log(rho_end) if rho_end else None),
               lam=(float(ln_rho_star) - math.log(rho_end) if rho_end else None), constraint_drift=float(drift),
               momentum_identity=float(abs(abs(y)/(3*sig*v) - 1)),
               rate_identity=float(abs(1.5*matter + r*q + 3*sig*b - 2*ck*w - h)/(abs(h) + 1.5*matter + r*q + 3*sig*abs(b) + 2*ck*w)),
               two_forms=float(abs(curved - ln_rho_star)/max(1.0, abs(ln_rho_star))))
    if dense:
        out.update(grow=grow, turn=turn)
    return out


def grid_point(job):
    return universe(*job)


def conformal(sig, xi):
    """Second route: conformal time, second-order equation for a, a different integrator, plain running integrals."""
    def f(eta, s):
        a, da, x, dx = s[:4]
        return [da, 0.5 - a - a*dx*dx/6 + 2*sig*x*a**3, dx, -2*da/a*dx - 3*sig*a*a, a, a**4, a*a*dx*dx/3, a**4*x]

    def end(eta, s):
        a, da, x, dx = s[:4]
        return ((1/a**3 + abs(sig*x) + 1/a**2)/((dx/a)**2/6) - 1e-9) if da < 0 else 1.0

    end.terminal = True
    e = 1e-3
    a0, x0, dx0 = e*e/4, xi - sig*e**6/288, -sig*e**5/48
    s0 = [a0, math.sqrt(a0 + a0*a0*dx0*dx0/6 + sig*x0*a0**4 - a0*a0), x0, dx0, e**3/12, e**9/2304, sig*sig*e**15/1658880, xi*e**9/2304]
    sol = solve_ivp(f, (e, 1e6), s0, method="LSODA", rtol=1e-12, atol=1e-18, events=[end])
    a, da, x, dx, t, vol, kin, field = sol.y[:, -1]
    p = abs(a*a*dx)
    return math.log((da/a**2)**2 + 1/a**2) - 3*S6*(kin - 4*sig*field - t)/p, abs(p/(3*sig*vol) - 1)


def tuned(sig, target, lo=0.0):
    """Largest starting field whose universe stays below the scale factor `target`, by bisection, and the universes met below it."""
    hi, inside = max(30.0, 1/sig), [universe(sig, lo, classify=target)]
    assert "escaped" not in inside[0] and "escaped" in universe(sig, hi, classify=target)
    for _ in range(64):
        mid = 0.5*(lo + hi)
        if mid in (lo, hi):
            break
        u = universe(sig, mid, classify=target)
        if not u["ok"]:
            raise RuntimeError(f"universe {sig!r}, {mid!r}: {u['why']}")
        if "escaped" in u:
            hi = mid
        else:
            lo = mid
            inside.append(u)
    return lo, inside


def border(log_sigma):
    """The border between universes turned by curvature and universes that escape, for a ladder of largest scale factors."""
    sig = 10.0**log_sigma
    lo, ladder, registered = 0.0, [], None
    for target in BORDER_TARGETS:
        try:
            lo, inside = tuned(sig, target, lo)
        except (RuntimeError, AssertionError) as error:
            return dict(log_sigma=log_sigma, failed=repr(error), ladder=ladder)
        u = inside[-1]
        ladder.append(dict(target=target, x_start=lo, a_max=math.exp(u["n_turn"]), resolved=bool(math.exp(u["n_turn"]) > 0.9*target),
                           n_acc=u["n_acc"], lam=u["lam"], ln_rho_star=u["ln_rho_star"], x_turn=u["x_turn"], mean_field=u["mean_field"], lifetime=u["lifetime"]))
        if target == 3.0:
            most = max(inside, key=lambda w: w["n_acc"])
            registered = dict(border_x=lo, border_potential=sig*lo, recollapsing_checked=len(inside), largest_n_acc=most["n_acc"],
                              lam_there=most["lam"], a_max_there=math.exp(most["n_turn"]))
    return dict(log_sigma=log_sigma, registered_at_a_max_3=registered, ladder=ladder,
                width_in_x_start=ladder[-1]["x_start"] - ladder[0]["x_start"],
                relative_width=(ladder[-1]["x_start"] - ladder[0]["x_start"])/ladder[0]["x_start"])


def leftover_limit():
    """At a vanishing slope the solving vacuum must be the merged leftover: beta = -U a_max^3."""
    sig = 1e-12
    target = cutoffs()["Planck"]
    root = brentq(lambda u: universe(sig, u/sig)["ln_rho_star"] - target, -10.0, -0.5, xtol=1e-13, rtol=1e-13)
    u = universe(sig, root/sig)
    beta = -root*math.exp(3*u["n_turn"])
    return dict(slope=sig, vacuum=root, a_max=math.exp(u["n_turn"]), beta=beta, merged=MERGED_LEFTOVER, difference=abs(beta - MERGED_LEFTOVER))


def summarize(rows, cut):
    done = [u for u in rows if u["ok"]]
    out = dict(universes=len(rows), integrated=len(done), failed=len(rows) - len(done))
    for key in ("momentum_identity", "rate_identity", "two_forms", "constraint_drift"):
        out["worst_" + key] = max(u[key] for u in done)
    out.update(accelerating_at_all=sum(u["n_acc"] > 0 for u in done), largest_n_acc=max(u["n_acc"] for u in done),
               turned_with_positive_potential=sum(u["x_turn"] > 0 for u in done),
               of_which_accelerating=sum(u["x_turn"] > 0 and u["n_acc"] > 0 for u in done), largest_lam={})
    for n in THRESHOLDS:
        chosen = [u for u in done if u["n_acc"] >= n]
        best = max(chosen, key=lambda u: u["lam"])
        out["largest_lam"][str(n)] = dict(universes=len(chosen), lam=best["lam"], smallest_lam=min(u["lam"] for u in chosen),
                                          log_sigma=math.log10(best["sig"]), xi=best["xi"], n_acc=best["n_acc"],
                                          a_max=math.exp(min(best["n_turn"], 700)), x_turn=best["x_turn"])
    out["per_cutoff"] = {}
    top = out["largest_lam"]["0.1"]["lam"]
    for name, level in cut.items():
        near = [u for u in done if u["lam"] is not None and u["lam"] >= level - 10]
        out["per_cutoff"][name] = dict(level=level, largest_lam_with_n_acc_0_1=top, margin=level - top,
                                       verdict="no accelerating solution" if top < level - 10 else "undecided",
                                       accelerating_universes_within_10=len(near),
                                       largest_n_acc_within_10=max((u["n_acc"] for u in near), default=0.0))
    return out


def run(workers=15):
    cut = cutoffs()
    with Pool(workers) as pool:
        rows = pool.map(grid_point, [(10.0**ls, xi) for ls in LOG_SIGMA for xi in X_START], chunksize=8)
        coarse = {str(r): pool.map(grid_point, [(10.0**ls, xi, r) for ls in LOG_SIGMA[::5] for xi in X_START[::4]], chunksize=8)
                  for r in (1e-4, 1e-2)}
        borders = pool.map(border, BORDER_LOG_SIGMA)
    main = summarize(rows, cut)
    failures = [dict(sig=u["sig"], xi=u["xi"], r=u["r"], why=u["why"]) for part in [rows, *coarse.values()] for u in part if not u["ok"]]
    failures += [dict(log_sigma=b["log_sigma"], why=b["failed"]) for b in borders if "failed" in b]
    done = [u for u in rows if u["ok"]]
    ladder = list({(b["log_sigma"], step["x_start"]): dict(step, log_sigma=b["log_sigma"]) for b in borders for step in b["ladder"]}.values())
    every = dict(note="C2 applied to every universe computed: the grid and the border ladders",
                 border_universes=len(ladder), per_threshold={})
    for n in THRESHOLDS:
        sliver = [s for s in ladder if s["n_acc"] >= n]
        top = max([main["largest_lam"][str(n)]["lam"]] + [s["lam"] for s in sliver])
        every["per_threshold"][str(n)] = dict(border_universes=len(sliver), largest_lam=top, per_cutoff={})
        for name, level in cut.items():
            reach = [s for s in sliver if s["lam"] >= level - 10]
            every["per_threshold"][str(n)]["per_cutoff"][name] = dict(
                level=level, verdict="no accelerating solution" if top < level - 10 else "accelerating solutions exist",
                border_universes_within_10_or_above=len(reach), largest_n_acc_among_them=max((s["n_acc"] for s in reach), default=0.0),
                largest_slope_among_them=max((10.0**s["log_sigma"] for s in reach), default=None))
    widths = [dict(log_sigma=b["log_sigma"], relative_width=b["relative_width"],
                   largest_size_resolved=max((s["target"] for s in b["ladder"] if s["resolved"]), default=None))
              for b in borders if "relative_width" in b]

    late = universe(1.0, 0.0, late=True)
    many = [u for u in done if u["x_turn"] < 0 and u["n_turn"] >= 5 and u["lam"] is not None]
    limit = dict(lam=late["lam"], ln_rho_star=late["ln_rho_star"], ln_rho_end=late["ln_rho_end"], x_turn=late["x_turn"],
                 mean_field=late["mean_field"], minus_one_over_root_six=-1/S6, rate_identity=late["rate_identity"],
                 two_forms=late["two_forms"], largest_expansion_in_e_folds=max(u["n_turn"] for u in many),
                 against_grid={str(n): dict(universes=sum(u["n_turn"] >= n for u in many),
                                            worst_difference=max(abs(u["lam"] - late["lam"]) for u in many if u["n_turn"] >= n))
                               for n in (5, 10, 20, 50, 200)})

    same = [rows[i*len(X_START) + j] for i in range(0, len(LOG_SIGMA), 5) for j in range(0, len(X_START), 4)]
    base = summarize(same, cut)
    radiation = {}
    for r, part in coarse.items():
        s = summarize(part, cut)
        radiation[r] = dict(universes=s["universes"], failed=s["failed"], worst_rate_identity=s["worst_rate_identity"],
                            worst_two_forms=s["worst_two_forms"],
                            largest_lam={n: s["largest_lam"][n]["lam"] for n in s["largest_lam"]},
                            change_from_no_radiation={n: s["largest_lam"][n]["lam"] - base["largest_lam"][n]["lam"] for n in s["largest_lam"]},
                            largest_relative_shift_of_ln_rho_star=max(abs(u["ln_rho_star"] - w["ln_rho_star"])/max(1.0, abs(w["ln_rho_star"]))
                                                                      for u, w in zip(part, same) if u["ok"] and w["ok"]))

    second = []
    for sig, xi in SECOND_ROUTE:
        u = universe(sig, xi)
        value, identity = conformal(sig, xi)
        second.append(dict(sig=sig, xi=xi, ln_rho_star=u["ln_rho_star"], conformal=value, difference=abs(value - u["ln_rho_star"]),
                           relative=abs(value - u["ln_rho_star"])/max(1.0, abs(u["ln_rho_star"])),
                           conformal_momentum_identity=identity, a_max=math.exp(u["n_turn"])))

    index = {(u["sig"], u["xi"]): u for u in done}
    steps = []
    for u in done:
        w = index.get((u["sig"], round(u["xi"] + 0.25, 2)))
        if w is not None and u["sig"] <= 1e-3 and u["x_turn"] > 0 and w["x_turn"] > 0:
            steps.append((w["ln_rho_star"] - u["ln_rho_star"])/0.25)
    slope_law = dict(note="d ln_rho_star / d x_start at fixed slope up to 1e-3, between neighbouring starting fields; the vacuum term "
                          "alone gives 4 sqrt 6, the change of the matter average adds to it", four_root_six=4*S6, pairs=len(steps),
                     smallest=min(steps), largest=max(steps), median=float(np.median(steps)))

    table = np.array([[u["sig"], u["xi"]] + [np.nan if u.get(key) is None else u[key]
                                             for key in ("ln_rho_star", "n_acc", "n_turn", "x_turn", "mean_field", "lam")] for u in rows])
    np.save(ROOT/"results/sequester-slope-grid.npy", table)
    result = dict(cutoffs=cut, grid=dict(log_sigma=[LOG_SIGMA[0], LOG_SIGMA[-1], 0.1], x_start=[X_START[0], X_START[-1], 0.25],
                                         columns="sig, x_start, ln_rho_star, n_acc, ln a_max, x at turn, mean field, lam",
                                         sha256_of_table=hashlib.sha256(table.tobytes()).hexdigest()),
                  failures=failures, main=main, every_universe=every, sliver_widths=widths, late_time_limit=limit, borders=borders, radiation=radiation, leftover_limit=leftover_limit(),
                  second_route=second, slope_law=slope_law,
                  tolerances=dict(rtol=RTOL, atol=ATOL, start_a=A_START, end_rest=REST_END, near_turn=NEAR_TURN),
                  scope="Closed universe, dust, field on a linear slope, homogeneous collapse up to the cutoff. Global sequestering only.")
    (ROOT/"results/sequester-slope.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: result[k] for k in ("cutoffs", "main", "every_universe", "sliver_widths", "late_time_limit", "leftover_limit", "slope_law", "radiation")}, indent=1))
    print("BORDERS", json.dumps(borders))
    print("SECOND", json.dumps(second))
    assert not failures, failures
    assert max(s["relative"] for s in second) < 1e-6, "second route"
    assert result["leftover_limit"]["difference"] < 1e-6, "leftover limit"


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 15)
