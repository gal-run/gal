#!/usr/bin/env python3
"""Every number the film shows, from the measurements and from the paper's own results.

  facts.py WORK          reads WORK/pantheonplus.dat, WORK/wmap_ilc.fits and WORK/full/{constant,octic}/run.json; writes WORK/numbers.json, WORK/facts.json and WORK/sky.npy

Nothing here is drawn or chosen by eye. Where the film shows a curve, this file computes it, and where it shows a dot, a telescope measured it.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize

import gravity

HERE, WORK = Path(__file__).resolve().parent, Path(sys.argv[1])
DATA = HERE.parent / "data/dr2-exact"
RESULTS = HERE.parent / "verification/results"
out = {}


def E(z, om, beta=0.0):
    a = 1 / (1 + np.asarray(z, float))
    r = om * 4.18e-5 / 0.1430                       # radiation against matter, as in the paper's distance study
    return np.sqrt(om * a**-3 + r * a**-4 + (1 - om - r) * (1 + beta * (1 - a**3)))


def path(z, om, beta=0.0, n=400):
    """The comoving distance in units of c/H0."""
    u = np.linspace(0, 1, n + 1)[:, None] * np.atleast_1d(z)
    f = 1 / E(u, om, beta)
    return (f[0] + f[-1] + 4 * f[1:-1:2].sum(0) + 2 * f[2:-1:2].sum(0)) * np.atleast_1d(z) / (3 * n)


# ---- exploding stars: Pantheon+ (1,701 light curves), its own standardised magnitudes ----
rows = [line.split() for line in open(WORK / "pantheonplus.dat")]
col = {name: i for i, name in enumerate(rows[0])}
stars = {}
for r in rows[1:]:                                  # one star can have several light curves: their weighted mean
    stars.setdefault(r[col["CID"]].lower(), []).append([float(r[col[k]]) for k in ("RA", "DEC", "zHD", "zHEL", "m_b_corr", "m_b_corr_err_DIAG")])
names, stars = list(stars), [np.array(v) for v in stars.values()]
weight = [1 / s[:, 5] ** 2 for s in stars]
mean = np.array([(s * w[:, None]).sum(0) / w.sum() for s, w in zip(stars, weight)])
error = np.array([w.sum() ** -0.5 for w in weight])
z, zhel, mag = mean[:, 2], mean[:, 3], mean[:, 4]


def magnitude(zcmb, zhel, om):
    return 5 * np.log10((1 + zhel) * path(zcmb, om))


near = (z > 0.02) & (z < 0.08)                      # the nearby stars fix the one free number, how bright such a star is
faint = lambda om: (lambda d: d - np.average(d[near], weights=error[near] ** -2))(mag - magnitude(z, zhel, om))
only_matter = faint(1.0)
ra, dec = np.radians(mean[:, 0]), np.radians(mean[:, 1])
at = np.stack([np.cos(dec) * np.cos(ra), np.sin(dec), np.cos(dec) * np.sin(ra)], 1)
out["stars"] = np.column_stack([at, z, path(z, 0.31), only_matter, error]).round(5).tolist()
grid = np.geomspace(0.01, 2.3, 80)
gap = lambda q: magnitude(q, q, 0.31) - magnitude(q, q, 1.0)
offset = np.average((magnitude(z, zhel, 0.31) - magnitude(z, zhel, 1.0))[near], weights=error[near] ** -2)
out["with_dark"] = np.column_stack([grid, gap(grid) - offset]).round(5).tolist()
edges = np.array([0.01, 0.02, 0.04, 0.08, 0.15, 0.25, 0.35, 0.5, 0.7, 1.0, 2.3])
bins = []
for a, b in zip(edges, edges[1:]):
    s = (z >= a) & (z < b)
    w = error[s] ** -2
    bins.append([float(np.exp(np.average(np.log(z[s]), weights=w))), float(np.average(only_matter[s], weights=w)), float(w.sum() ** -0.5), int(s.sum())])
out["star_bins"] = bins
far = (z > 0.5) & (z < 1.0)
out["star_counts"] = dict(curves=len(rows) - 1, stars=len(names), fainter_far=float((only_matter[far] > 0).mean()), far=int(far.sum()))

# ---- the ruler: DESI DR2, 13 distances and their covariance. Two theories, both fitted ----
bao = json.load(open(DATA / "bao.json"))
bz, value, cov, kind = np.array(bao["z"]), np.array(bao["value"]), np.array(bao["cov"]), bao["kind"]


def ratios(q, kinds, om, beta, s):
    dm, dh = s * path(q, om, beta), s / E(q, om, beta)
    return np.array([{"DM_over_rs": m, "DH_over_rs": h, "DV_over_rs": (x * h * m * m) ** (1 / 3)}[k] for m, h, x, k in zip(dm, dh, q, kinds)])


inverse = np.linalg.inv(cov)
chi2 = lambda p, beta: (lambda d: d @ inverse @ d)(value - ratios(bz, kind, p[0], beta if beta is not None else p[2], p[1]))
constant = minimize(chi2, [0.3, 29.7], args=(0.0,), method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-9, maxiter=4000))
rising = minimize(chi2, [0.3, 29.7], args=(0.5,), method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-9, maxiter=4000))
base = ratios(bz, kind, *constant.x[:1], 0.0, constant.x[1])
sigma = np.sqrt(np.diag(cov))
out["ruler"] = np.column_stack([bz, value / base, sigma / base, [{"DM_over_rs": 0, "DH_over_rs": 1, "DV_over_rs": 2}[k] for k in kind]]).round(6).tolist()
q = np.linspace(0.1, 2.5, 60)
curves = []
for i, k in enumerate(("DM_over_rs", "DH_over_rs")):
    curves.append(np.column_stack([q, ratios(q, [k] * 60, rising.x[0], 0.5, rising.x[1]) / ratios(q, [k] * 60, constant.x[0], 0.0, constant.x[1])]).round(6).tolist())
out["ruler_rising"] = curves
out["ruler_fit"] = dict(constant=[*constant.x, constant.fun], rising=[*rising.x, rising.fun], points=len(bz))

# ---- two stones: the expansion with a constant, from today on, and without it ----
om = gravity.OM
age = lambda a, dark: quad(lambda x: 1 / (x * np.sqrt(om * x**-3 + gravity.OR * x**-4 + dark * (1 - om - gravity.OR))), 0, a)[0]
gyr = 977.792 / gravity.H0
a = np.linspace(1, 6, 120)
now = age(1, 1)
out["stones"] = np.column_stack([[(age(x, 1) - now) * gyr for x in a], a]).round(5).tolist()
# The same speed today and the same matter, but no dark energy: energy conservation gives the rest as curvature.
t, x, v = 0.0, 1.0, 1.0
slow = [[0.0, 1.0]]
for _ in range(6000):
    v += -0.5 * om / x**2 * 5e-4
    x += v * 5e-4
    t += 5e-4
    slow.append([t * gyr, x])
out["stones_without"] = np.array(slow[::60]).round(5).tolist()

# ---- when each picture of the simulation was, and how the two universes differ ----
gravity_beta = gravity.BETA
clock = {}
for name, beta in gravity_beta.items():
    f = lambda y: 1 / (y * float(gravity.E(y, beta)))
    clock[name] = [[s, quad(f, 1e-8, 1 / (1 + s))[0] * gyr, float(gravity.growth(beta, 1 / (1 + s))[0][0])] for s in [49, *gravity.SHOTS]]
out["clock"] = clock
runs = {k: json.load(open(WORK / "full" / k / "run.json")) for k in gravity_beta}
k = np.array(runs["constant"]["k"])
c = np.array(runs["constant"]["modes"])
some = (k > 0.1) & (k < 1.0) & (c > 0)
out["clumping_today"] = float(np.average(np.array(runs["octic"]["power"])[some] / np.array(runs["constant"]["power"])[some], weights=c[some]))
sun = om * 2.77536627e11 * gravity.BOX**3 / runs["constant"]["n"] ** 3 / (gravity.H0 / 100)
out["points"] = dict(number=runs["constant"]["n"] ** 3, suns=float(sun), box_mly=float(gravity.BOX / (gravity.H0 / 100) * 3.26156), tests=json.load(open(WORK / "full/tests.json")))

# ---- the number itself, for the Planck 2018 values ----
G, hbar, c0, Mpc = 6.67430e-11, 1.054571817e-34, 299792458.0, 3.0856775814913673e22
H0, omega = 67.36e3 / Mpc, 0.6847
rho = omega * 3 * H0**2 / (8 * np.pi * G)
out["number"] = dict(kg_per_m3=rho, hydrogen_per_m3=rho / 1.6735328e-27, planck_ratio_log10=float(np.log10(c0**5 / (hbar * G**2) / rho)))

# ---- our own idea: the paper's example of two worlds with one start and strengths 1 and 2 (whitepaper/figures/neutral_sextic_matching.py) ----
sys.path.insert(0, str(HERE.parent / "whitepaper/figures"))
from neutral_sextic_matching import CURVATURES, hubble_ratio

size, worlds, dt = np.ones(2), [[0.0, 1.0, 1.0]], 1e-3
for step in range(1, 3001):
    speed = lambda x: x * np.sqrt([hubble_ratio(x[i] ** 3, c) for i, c in enumerate(CURVATURES)])
    size = size + dt * speed(size + dt / 2 * speed(size))
    if step % 50 == 0:
        worlds.append([step * dt, *size.tolist()])
out["worlds"] = np.array(worlds).round(6).tolist()

# ---- how fast structure grows, from the paper: f D at redshift 2 against redshift 0.1 ----
growth, forecast = json.load(open(RESULTS / "growth-response.json")), json.load(open(RESULTS / "survey-growth-forecast.json"))
half = growth["variants"]["0.5"]
from scipy.interpolate import CubicSpline

known = np.array([[0.1, 1.0, 1.0, 1.0]] + [[z, plain["constant_mean_ratio"], octic, other] for z, plain, octic, other in zip(growth["targets"], forecast["variants"]["0.5"], half["octic_GR"], half["reference_with_response"])])
fine = np.linspace(0.1, 2.0, 96)                    # percent above or below a constant with Einstein's gravity
out["growth"] = np.column_stack([fine, *(CubicSpline(known[:, 0], 100 * (known[:, i] / known[:, 1] - 1))(fine) for i in (2, 3))]).round(5).tolist()
out["growth_error_today"] = 100 * json.load(open(RESULTS / "public-growth-precision.json"))["approximate_log_ratio_sd_at_zero_correlation"]
json.dump(out, open(WORK / "numbers.json", "w"))
json.dump({k: out[k] for k in ("star_counts", "ruler_fit", "clumping_today", "points", "number", "growth_error_today")}, open(WORK / "facts.json", "w"), indent=1, ensure_ascii=False)  # what the paper quotes

# ---- the oldest light: NASA's WMAP nine-year map, in the directions of the film's points ----
from astropy.io import fits
from astropy_healpix import HEALPix

with fits.open(WORK / "wmap_ilc.fits") as f:
    table, order, nside = f[1].data, f[1].header["ORDERING"].strip().lower(), int(f[1].header["NSIDE"])
    heat = np.asarray(table.field(0), np.float32).ravel()
n = 700_000
i = np.arange(n) + 0.5
lat, lon = np.arcsin(1 - 2 * i / n), (i * np.pi * (3 - 5**0.5)) % (2 * np.pi)
import astropy.units as u
pix = HEALPix(nside=nside, order="nested" if order.startswith("nest") else "ring")
warm = pix.interpolate_bilinear_lonlat(lon * u.rad, lat * u.rad, heat)
np.save(WORK / "sky.npy", np.column_stack([np.cos(lat) * np.cos(lon), np.sin(lat), np.cos(lat) * np.sin(lon), warm]).astype(np.float32))
print(json.dumps({k: out[k] for k in ("growth", "star_counts", "star_bins", "ruler_fit", "clumping_today", "number")}, indent=1))
print("points", {k: v for k, v in out["points"].items() if k != "tests"}, "sky rms mK", float(warm.std()), "unit", nside, order)
print("clock today", {k: v[-1] for k, v in clock.items()}, "stones", out["stones"][-1], "without", out["stones_without"][-1])
