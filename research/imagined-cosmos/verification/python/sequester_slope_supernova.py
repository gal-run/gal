"""Supernova test of the complete sequestering universe against flat matter plus constant vacuum.

A universe (slope sig, starting field x_start) satisfies the global constraint with cutoff rho_cut and Hubble rate H0 only at the
epochs of its expansion where its expansion rate h (in units of the matter length) obeys ln h = (ln_rho_star - ln(rho_cut/rho_crit))/2.
Each such epoch is one member of the family. Distances need only the shape of (1+z) R |sin(chi)|: the magnitude offset is marginalized.
Two charts, starting fields and starting potentials at every slope, and the tuned universes at the border between universes turned
by curvature and universes that escape: a chart of sizes, each universe seen from its solving epochs (and from 200 epochs as a
diagnostic), and members searched for in the sliver by the expansion rate at their solving epoch.
Data: the original Pantheon catalogue, 1,048 supernovae, statistical plus systematic covariance. Euclid and DESI data are not used.
"""
import gzip
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar

from sequester_slope_checks import accel, cutoffs, tuned, universe

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT/"inputs/optical-catalog"
LOG_SIGMA = [-6 + 0.25*i for i in range(41)]
X_START = [round(-5 + 0.05*i, 2) for i in range(701)]
POTENTIAL = [round(-8 + 0.01*i, 2) for i in range(831)]
BORDER_SLOPES = [0.003, 0.004, 0.005, 0.006, 0.008, 0.010, 0.012]
BORDER_SIZES = [1.35, 1.4, 1.45, 1.5, 1.6, 1.8, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 20.0, 30.0, 50.0, 100.0, 300.0, 1000.0]
BORDER_EPOCHS, FIRST_EPOCH = 200, 0.05
EXACT_SLOPES = BORDER_SLOPES + [0.016, 0.02, 0.025, 0.03]
EXACT_RATES = [4.0, 2.0, 0.0, -1.0, -2.0, -3.0, -4.0, -5.0] + [-6 - 0.25*i for i in range(25)] + [-13.0, -14.0, -15.0, -20.0, -30.0]
EXACT_CLOSE, EXACT_FOUND, S_TOP = 0.02, 0.5, 40.0   # in ln_rho_star: where a search stops, and what counts as found; s at the top
PUBLISHED_OMEGA_M = 0.298
NODES = 4001
EPOCH_BINS = [0.0, 1e-3, 1e-2, 0.03, 0.1, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.5, 3.0, math.inf]
DATA = {}


def load():
    with gzip.open(CATALOG/"lcparam_full_long.txt.gz", "rt") as source:
        rows = [line.split() for line in source if not line.startswith("#")]
    z_cmb, z_hel, mb, dmb = (np.array([float(r[i]) for r in rows]) for i in (1, 2, 4, 5))
    with gzip.open(CATALOG/"sys_full_long.txt.gz", "rt") as source:
        values = np.array(source.read().split(), dtype=float)
    n = int(values[0])
    assert n == len(z_cmb) == 1048 and len(values) == n*n + 1
    return z_cmb, z_hel, mb, values[1:].reshape(n, n) + np.diag(dmb**2)


def prepare():
    z_cmb, z_hel, mb, cov = load()
    weight = np.linalg.inv(cov)
    weight = 0.5*(weight + weight.T)
    ones = weight @ np.ones(len(mb))
    DATA.update(z=z_cmb, zh=z_hel, mb=mb, weight=weight, ones=ones, norm=float(ones.sum()), zmax=float(z_cmb.max()), cut=cutoffs())


def chi2(distance):
    """distance: any positive multiple of the luminosity distance at the catalogue redshifts."""
    if distance is None or not (np.all(np.isfinite(distance)) and np.all(distance > 0)):
        return math.inf
    delta = DATA["mb"] - 5*np.log10(distance)
    return float(delta @ DATA["weight"] @ delta - (DATA["ones"] @ delta)**2/DATA["norm"])


def running(f, steps):
    return np.concatenate([[0.0], np.cumsum(0.5*(f[1:] + f[:-1])*steps)])


def constant_vacuum_distance(om, ol):
    """Matter plus constant vacuum with curvature 1 - om - ol, by direct quadrature, in units of c/H0."""
    ok = 1 - om - ol
    grid = np.linspace(0.0, DATA["zmax"]*1.0001, 20001)
    e2 = om*(1 + grid)**3 + ok*(1 + grid)**2 + ol
    if np.any(e2 <= 0):
        return None
    comoving = np.interp(DATA["z"], grid, running(1/np.sqrt(e2), np.diff(grid)))
    if ok < -1e-12:
        comoving = np.abs(np.sin(math.sqrt(-ok)*comoving))/math.sqrt(-ok)
    elif ok > 1e-12:
        comoving = np.sinh(math.sqrt(ok)*comoving)/math.sqrt(ok)
    return (1 + DATA["zh"])*comoving


def constant_vacuum(om, ol):
    return chi2(constant_vacuum_distance(om, ol))


def rate_fold(grow, n, sig):
    """Expansion rate on the first stretch, from the constraint itself (dust, closed)."""
    u = grow.sol(n)
    return np.sqrt(np.exp(-3*n) + u[2]**2/6 + sig*u[1] - np.exp(-2*n))


def epochs(grow, turn, sig, ln_h):
    """Where on the expanding branch ln(expansion rate) equals ln_h: ('early', None), ('grow', N) or ('turn', t)."""
    apex = turn.t_events[1][0]
    if ln_h > 700:
        return [("early", None)]
    target = math.exp(ln_h) if ln_h > -700 else 0.0
    if target == 0.0:
        return [("turn", float(apex))]
    n = grow.t
    h1 = np.sqrt(np.exp(-3*n) + grow.y[2]**2/6 + sig*grow.y[1] - np.exp(-2*n))
    found = [("early", None)] if h1[0] < target else []
    for i in np.nonzero((h1[:-1] - target)*(h1[1:] - target) < 0)[0]:
        found.append(("grow", brentq(lambda nn: float(rate_fold(grow, nn, sig)) - target, n[i], n[i + 1], xtol=1e-13, rtol=1e-13)))
    keep = turn.t < apex
    t, h2 = np.append(turn.t[keep], apex), np.append(turn.y[1][keep], 0.0)

    def gap(tt):
        return turn.sol(tt)[1] - target

    for i in np.nonzero((h2[:-1] - target)*(h2[1:] - target) < 0)[0]:
        # at the apex the stored rate is zero to the event tolerance only; a target below that tolerance is the apex itself
        found.append(("turn", brentq(gap, t[i], t[i + 1], xtol=1e-14, rtol=1e-13) if gap(t[i])*gap(t[i + 1]) < 0 else float(t[i + 1])))
    return found


def spaced(grow, turn):
    """BORDER_EPOCHS epochs equally spaced in ln a from FIRST_EPOCH to the largest scale factor, which is the last of them."""
    apex, top = turn.t_events[1][0], turn.y_events[1][0][0]
    found = []
    for n in np.linspace(math.log(FIRST_EPOCH), top, BORDER_EPOCHS)[:-1]:
        if n <= grow.t[-1]:
            found.append(("grow", float(n)))
        else:
            found.append(("turn", brentq(lambda tt: turn.sol(tt)[0] - n, turn.t[0], apex, xtol=1e-14, rtol=1e-13)))
    return found + [("turn", float(apex))]


def look(kind, where, grow, turn, sig):
    """Luminosity distance at the catalogue redshifts, in units of the matter length, and the observer's numbers.

    None if the history before the epoch is shorter than the catalogue needs. Light that has passed the antipode is kept."""
    reach = math.log(1 + DATA["zmax"]*1.0001)
    n1, t1 = grow.t[-1], turn.t[0]
    if kind == "grow":
        n_obs = where
        x, y = grow.sol(n_obs)[1:3]
        h = float(rate_fold(grow, n_obs, sig))
        stretch, path, n_from = np.ones(1), np.zeros(1), n_obs
    else:
        n_obs, h, x, y = turn.sol(where)[:4]
        inside = n_obs - reach > n1
        t_min = brentq(lambda tt: turn.sol(tt)[0] - (n_obs - reach), t1, where, xtol=1e-15, rtol=1e-14) if inside else t1
        t = np.linspace(where, t_min, NODES)
        stretch = np.exp(n_obs - turn.sol(t)[0])                    # 1 + z, rising from 1
        path = running(stretch, t[:-1] - t[1:])                    # a_obs times the conformal distance
        n_from = None if inside else n1
    if n_from is not None:
        if n_obs - reach < grow.t[0]:
            return None
        n = np.linspace(n_from, n_obs - reach, NODES)
        more = np.exp(n_obs - n)
        path = np.concatenate([path, path[-1] + running(more/rate_fold(grow, n, sig), n[:-1] - n[1:])[1:]])
        stretch = np.concatenate([stretch, more[1:]])
    path = np.interp(DATA["z"], stretch - 1, path)
    info = dict(ln_a=float(n_obs), h=float(h))
    if n_obs < 18:
        a = math.exp(n_obs)
        info["antipodes_passed"] = int(path.max()/(a*math.pi))
        path = a*np.abs(np.sin(path/a))
    if h > 1e-140:
        info.update(q=float(-accel(n_obs, x, y, sig, 0.0, 1.0)/h**2), omega_m=float(math.exp(-3*n_obs)/h**2),
                    omega_field=float((y*y/6 + sig*x)/h**2), omega_k=float(-math.exp(-2*n_obs)/h**2))
    return (1 + DATA["zh"])*path, info


def seen_from(kind, where, grow, turn, sig):
    seen = look(kind, where, grow, turn, sig)
    return None if seen is None else dict(seen[1], chi2=chi2(seen[0]))


def solving(u, sig, only=None):
    """For each cutoff, the universe seen from every epoch that satisfies the constraint there."""
    out = {}
    for name, level in DATA["cut"].items():
        if only not in (None, name):
            continue
        views, early = [], 0
        for kind, where in epochs(u["grow"], u["turn"], sig, 0.5*(u["ln_rho_star"] - level)):
            view = None if kind == "early" else seen_from(kind, where, u["grow"], u["turn"], sig)
            if view is None:
                early += 1
            else:
                views.append(view)
        out[name] = dict(early=early, views=views)
    return out


def member(job):
    sig, xi, added = job
    if added and xi > 30 and "escaped" in universe(sig, xi, classify=3.0):
        return dict(sig=sig, xi=xi, ok=True, skipped=True)
    u = universe(sig, xi, dense=True)
    if not u["ok"]:
        return dict(sig=sig, xi=xi, ok=False, why=u["why"])
    return dict(sig=sig, xi=xi, ok=True, skipped=False, ln_rho_star=u["ln_rho_star"], n_acc=u["n_acc"], x_turn=u["x_turn"],
                n_turn=u["n_turn"], seen=solving(u, sig))


def border_member(job):
    sig, size = job
    try:
        xi = tuned(sig, size)[0]
    except (RuntimeError, AssertionError) as error:
        return dict(sig=sig, size=size, ok=False, why=repr(error))
    u = universe(sig, xi, dense=True)
    if not u["ok"]:
        return dict(sig=sig, size=size, ok=False, why=u["why"])
    return dict(sig=sig, size=size, ok=True, xi=xi, a_max=math.exp(u["n_turn"]), n_acc=u["n_acc"], lam=u["lam"],
                ln_rho_star=u["ln_rho_star"], lifetime=u["lifetime"], x_turn=u["x_turn"],
                views=[seen_from(kind, where, u["grow"], u["turn"], sig) for kind, where in spaced(u["grow"], u["turn"])],
                seen=solving(u, sig))        # no epoch from a = 0.05 on lacks the history the catalogue needs


class Close(Exception):
    """Raised inside a root search once ln_rho_star is within EXACT_CLOSE of the aim."""


def sliver_top(sig):
    """The largest starting field whose universe stays below the largest size of the border chart, and that universe.

    Where double precision cannot separate the starting fields of the sliver, that universe is far smaller than the size asked for."""
    try:
        xi, inside = tuned(sig, BORDER_SIZES[-1])
        return dict(sig=sig, ok=True, xi=xi, a_max=math.exp(inside[-1]["n_turn"]), ln_rho_star=inside[-1]["ln_rho_star"],
                    n_acc=inside[-1]["n_acc"])
    except (RuntimeError, AssertionError) as error:
        return dict(sig=sig, ok=False, why=repr(error))


def exact_members(job):
    """Universes of the sliver that satisfy the constraint of one cutoff where ln h^2 takes each of the chosen values.

    The starting field is x = top (1 - e^-s), found by Brent's method in s. ln_rho_star falls as s grows, so the rates are taken
    from the highest down and every universe computed on the way narrows the bracket of the next root. A universe is a member at
    its own solving epochs whatever the miss; the miss only says how far the sampled epoch is from the chosen rate."""
    sig, name, top = job
    known, out = {}, []

    def start(s):
        return top*(1 - math.exp(-s))

    def value(s):
        if s not in known:
            u = universe(sig, start(s))
            if not u["ok"]:
                raise RuntimeError(u["why"])
            known[s] = u["ln_rho_star"]
        return known[s]

    for rate in EXACT_RATES:
        label = dict(sig=sig, cutoff=name, rate=rate)
        aim = DATA["cut"][name] + rate

        def gap(s):
            g = value(s) - aim
            if abs(g) < EXACT_CLOSE:
                raise Close
            return g

        try:
            if aim >= value(0.0):               # no universe of this slope with a starting field above zero reaches the aim
                out.append(dict(label, ok=True, bracketed=False, ln_rho_star_at_zero=value(0.0)))
                continue
            if aim <= value(S_TOP):             # the root lies between the top and the next starting field double precision has
                out.append(dict(label, ok=True, bracketed=True, miss=value(S_TOP) - aim, universes_computed=len(known)))
                continue
            below = max(s for s, v in known.items() if v > aim)
            above = min(s for s, v in known.items() if v < aim and s > below)
            try:
                brentq(gap, below, above, xtol=1e-13, rtol=1e-15, maxiter=2000)
            except Close:
                pass
            xi = start(min(known, key=lambda s: abs(known[s] - aim)))
            u = universe(sig, xi, dense=True)
            if not u["ok"]:
                raise RuntimeError(u["why"])
        except (RuntimeError, AssertionError, ValueError) as error:
            out.append(dict(label, ok=False, why=repr(error)))
            continue
        seen = solving(u, sig, name)[name]
        out.append(dict(label, ok=True, bracketed=True, xi=xi, miss=u["ln_rho_star"] - aim, a_max=math.exp(u["n_turn"]), n_acc=u["n_acc"],
                        lam=u["lam"], ln_rho_star=u["ln_rho_star"], lifetime=u["lifetime"], x_turn=u["x_turn"], early=seen["early"],
                        views=seen["views"], universes_computed=len(known)))
    return out


def references():
    flat = minimize_scalar(lambda om: constant_vacuum(om, 1 - om), bounds=(0.05, 0.9), method="bounded", options=dict(xatol=1e-10))
    assert abs(flat.x - PUBLISHED_OMEGA_M) < 0.01, flat.x
    curved = min((minimize(lambda p: constant_vacuum(*p), start, method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-10))
                  for start in ([0.3, 0.7], [0.4, 0.9], [0.2, 0.5])), key=lambda m: m.fun)
    return dict(flat_constant_vacuum=dict(chi2=float(flat.fun), omega_m=float(flat.x), published_omega_m=PUBLISHED_OMEGA_M),
                einstein_de_sitter=dict(chi2=constant_vacuum(1.0, 0.0)), empty=dict(chi2=constant_vacuum(1e-9, 0.0)),
                curved_constant_vacuum_context=dict(chi2=float(curved.fun), omega_m=float(curved.x[0]), omega_vacuum=float(curved.x[1])),
                supernovae=len(DATA["z"]))


def digest(views, base):
    """Summary of a list of views: the best, the best that accelerates when seen, and how many come close to the reference."""
    finite = sorted((v for v in views if math.isfinite(v["chi2"])), key=lambda v: v["chi2"])
    moving = [v for v in finite if v.get("q", 1.0) < 0]
    return dict(members=len(views), not_finite=len(views) - len(finite), minimum=(finite[0]["chi2"] if finite else None),
                minimum_delta=(finite[0]["chi2"] - base if finite else None), best_members=finite[:5],
                members_accelerating_when_seen=len(moving),
                best_accelerating_member=(dict(moving[0], delta_chi2=moving[0]["chi2"] - base) if moving else None),
                members_within_25=sum(v["chi2"] - base < 25 for v in finite), members_within_9=sum(v["chi2"] - base < 9 for v in finite),
                members_past_an_antipode=sum(v.get("antipodes_passed", 0) > 0 for v in views))


def run(workers=15, raw=None):
    """raw: optional scratch file. The computed universes are written to it before the summary, and read from it if it exists."""
    prepare()
    ref = references()
    base, limit = ref["flat_constant_vacuum"]["chi2"], ref["einstein_de_sitter"]["chi2"]
    jobs = [(10.0**ls, xi, False) for ls in LOG_SIGMA for xi in X_START]
    jobs += [(10.0**ls, u/10.0**ls, True) for ls in LOG_SIGMA for u in POTENTIAL]
    if raw and Path(raw).exists():
        edge, tops, tuned_rows, rows = json.loads(Path(raw).read_text())
    else:
        with Pool(workers, initializer=prepare) as pool:
            edge = pool.map(border_member, [(sig, size) for sig in BORDER_SLOPES for size in BORDER_SIZES], chunksize=1)
            tops = pool.map(sliver_top, EXACT_SLOPES, chunksize=1)
            tuned_rows = [r for group in pool.map(exact_members, [(top["sig"], name, top["xi"]) for top in tops if top["ok"]
                                                                  for name in DATA["cut"]], chunksize=1) for r in group]
            rows = pool.map(member, jobs, chunksize=16)
        if raw:
            try:
                Path(raw + ".part").write_text(json.dumps([edge, tops, tuned_rows, rows], default=float))
                Path(raw + ".part").replace(raw)
            except Exception as error:                  # the scratch copy must never stop a run
                print("raw results not written:", repr(error), file=sys.stderr)
    failures =[dict(sig=r["sig"], xi=r["xi"], why=r["why"]) for r in rows if not r["ok"]]
    failures += [dict(sig=r["sig"], size=r["size"], why=r["why"]) for r in edge if not r["ok"]]
    failures += [dict(sig=top["sig"], why=top["why"]) for top in tops if not top["ok"]]
    failures += [dict(sig=r["sig"], cutoff=r["cutoff"], rate=r["rate"], why=r["why"]) for r in tuned_rows if not r["ok"]]
    tuned_rows = [r for r in tuned_rows if r["ok"]]
    skipped = sum(r["ok"] and r["skipped"] for r in rows)
    rows = [r for r in rows if r["ok"] and not r["skipped"]]
    edge = [r for r in edge if r["ok"]]

    def tagged(r, v):
        return dict(v, sig=r["sig"], xi=r["xi"], n_acc=r["n_acc"], x_turn=r["x_turn"],
                    a_max=(r["a_max"] if "a_max" in r else math.exp(min(r["n_turn"], 700))))

    universes = []
    for r in edge:
        d = digest([tagged(r, v) for v in r["views"]], base)
        universes.append(dict(sig=r["sig"], size=r["size"], x_start=repr(r["xi"]), a_max=r["a_max"], resolved=bool(r["a_max"] > 0.9*r["size"]),
                              n_acc=r["n_acc"], lam=r["lam"], ln_rho_star=r["ln_rho_star"], lifetime=r["lifetime"], x_turn=r["x_turn"],
                              best_delta=d["minimum_delta"], best_ln_a=d["best_members"][0]["ln_a"], best_q=d["best_members"][0].get("q"),
                              epochs_accelerating=d["members_accelerating_when_seen"],
                              best_accelerating_delta=(d["best_accelerating_member"] or {}).get("delta_chi2"),
                              epochs_past_an_antipode=d["members_past_an_antipode"]))

    def least(key, value, field):
        return min((u[field] for u in universes if u[key] == value and u["resolved"] and u[field] is not None), default=None)

    every = digest([tagged(r, v) for r in edge if r["a_max"] > 0.9*r["size"] for v in r["views"]], base)
    border = dict(note="The 200-epoch views are a diagnostic: such an epoch is a member only if the universe satisfies the constraint there.",
                  slopes=BORDER_SLOPES, sizes=BORDER_SIZES, epochs=BORDER_EPOCHS, first_epoch=FIRST_EPOCH, universes=universes,
                  resolved=sum(u["resolved"] for u in universes),
                  by_slope=[dict(sig=s, best_delta=least("sig", s, "best_delta"),
                                 best_accelerating_delta=least("sig", s, "best_accelerating_delta")) for s in BORDER_SLOPES],
                  by_size=[dict(size=s, best_delta=least("size", s, "best_delta"),
                                best_accelerating_delta=least("size", s, "best_accelerating_delta")) for s in BORDER_SIZES],
                  every_epoch=every)
    result = dict(references=ref, failures=failures,
                  grid=dict(log_sigma=[LOG_SIGMA[0], LOG_SIGMA[-1], 0.25], x_start=[X_START[0], X_START[-1], 0.05],
                            added_potential=[POTENTIAL[0], POTENTIAL[-1], 0.01], universes=len(jobs),
                            escaping_beyond_x_30_not_integrated=skipped, integrated=len(rows), nodes=NODES),
                  border_chart=border, cutoffs={},
                  top_of_the_sliver=dict(note="At each slope of the exact search, the largest starting field whose universe stays below the "
                                              f"size {BORDER_SIZES[-1]:g}. Where a_max is far below that size, the next starting field that "
                                              "double precision has already escapes: the sliver above a_max is not resolved.",
                                         slopes=[dict(top, x_start=repr(top["xi"])) for top in tops if top["ok"]]))
    for name, level in DATA["cut"].items():
        views = [tagged(r, v) for r in rows for v in r["seen"][name]["views"]]
        charts = digest(views, base)
        exact = digest([tagged(r, v) for r in edge for v in r["seen"][name]["views"]], base)
        mine = [r for r in tuned_rows if r["cutoff"] == name]
        # A search whose aim lies beyond the top of the sliver carries no universe and is never found: ended_at_the_top lists those
        # within EXACT_FOUND. The top universe itself is a border universe (same starting field) and is counted there.
        found = [r for r in mine if "views" in r and abs(r["miss"]) < EXACT_FOUND]
        sliver = digest([dict(tagged(r, v), rate=r["rate"], lam=r["lam"]) for r in found for v in r["views"]], base)
        sliver.update(searched=len(mine), slopes=EXACT_SLOPES, rates=EXACT_RATES, largest_miss=max((abs(r["miss"]) for r in found), default=None),
                      universes_computed=sum(max((r["universes_computed"] for r in mine if r["bracketed"] and r["sig"] == sig), default=0)
                                             for sig in EXACT_SLOPES), outside_the_range_of_the_slope=sum(not r["bracketed"] for r in mine),
                      not_resolved_in_double_precision=sum(r["bracketed"] for r in mine) - len(found), found=len(found),
                      ended_at_the_top=[dict(sig=r["sig"], rate=r["rate"], miss=r["miss"]) for r in mine
                                        if r["bracketed"] and "views" not in r and abs(r["miss"]) < EXACT_FOUND],
                      universes=[dict(sig=r["sig"], rate=r["rate"], x_start=repr(r["xi"]), miss=r["miss"], a_max=r["a_max"], n_acc=r["n_acc"],
                                      lam=r["lam"], lifetime=r["lifetime"], epochs=len(r["views"]),
                                      accelerating_epochs=[dict(delta_chi2=v["chi2"] - base, q=v["q"], omega_m=v["omega_m"],
                                                                omega_field=v["omega_field"], omega_k=v["omega_k"], ln_a=v["ln_a"],
                                                                antipodes_passed=v.get("antipodes_passed"))
                                                           for v in r["views"] if v.get("q", 1.0) < 0]) for r in found])
        best = min([limit] + [d["minimum"] for d in (charts, exact, sliver) if d["minimum"] is not None])
        delta = best - base
        finite = [v for v in views if math.isfinite(v["chi2"])]
        table = []
        for lo, hi in zip(EPOCH_BINS[:-1], EPOCH_BINS[1:]):
            inside = [v["chi2"] for v in finite if lo <= math.exp(min(v["ln_a"], 700)) < hi]
            table.append(dict(a_from=lo, a_to=(hi if math.isfinite(hi) else None), members=len(inside),
                              best_delta=(min(inside) - base if inside else None)))
        check = []
        for v in charts["best_members"]:
            if "omega_m" in v:
                same = constant_vacuum(v["omega_m"], v["omega_field"])
                check.append(dict(chi2=v["chi2"], constant_vacuum_with_the_same_fractions=same, difference=abs(same - v["chi2"])))
        result["cutoffs"][name] = dict(
            level=level, early_observer_epochs=sum(r["seen"][name]["early"] for r in rows), early_observer_limit=limit,
            field_and_potential_charts=charts, border_universes_at_their_solving_epochs=exact, exact_members_in_the_sliver=sliver,
            diagnostic_border_universes_at_every_epoch_minimum_delta=every["minimum_delta"], best=best, delta_chi2=delta,
            verdict=("excluded by supernovae" if delta >= 25 else "disfavoured" if delta >= 9 else "not separated"),
            by_epoch=table, constant_vacuum_check=check)
    (ROOT/"results/sequester-slope-supernova.json").write_text(json.dumps(result, indent=1) + "\n")
    short = ("members", "minimum_delta", "members_accelerating_when_seen", "members_within_25", "members_past_an_antipode")
    brief = {name: dict(level=c["level"], best=c["best"], delta_chi2=c["delta_chi2"], verdict=c["verdict"],
                        charts={k: c["field_and_potential_charts"][k] for k in short},
                        border_solving={k: c["border_universes_at_their_solving_epochs"][k] for k in short},
                        sliver={k: c["exact_members_in_the_sliver"][k] for k in short + ("searched", "found", "outside_the_range_of_the_slope",
                                                                                         "not_resolved_in_double_precision")},
                        sliver_best_accelerating=c["exact_members_in_the_sliver"]["best_accelerating_member"],
                        early_observer_epochs=c["early_observer_epochs"]) for name, c in result["cutoffs"].items()}
    print(json.dumps(dict(references=ref, grid=result["grid"], failures=failures[:20], cutoffs=brief,
                          border=dict(resolved=border["resolved"], by_slope=border["by_slope"], by_size=border["by_size"],
                                      every_epoch={k: every[k] for k in short}, best=every["best_members"][:2],
                                      best_accelerating=every["best_accelerating_member"])), indent=1))
    assert not failures, len(failures)


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 15, sys.argv[2] if len(sys.argv) > 2 else None)
