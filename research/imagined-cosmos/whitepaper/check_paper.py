#!/usr/bin/env python3
"""Checks every number of energy-of-empty-space.md: the simple ones are calculated here, the others are looked up in the recorded results.

    python3 whitepaper/check_paper.py            prints how many agree
    python3 whitepaper/check_paper.py --table    prints them as the table of the supplement

The numbers of the two computed universes are in simulation/facts.json, which simulation/facts.py writes. Uses nothing but Python. A number that has gone from the text, or that no longer agrees with its source, stops the check.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parent / "verification/results"
TEXT = " ".join((HERE / "energy-of-empty-space.md").read_text().split())
done, rows, source = 0, [], "calculated"


def load(name):
    """A recorded result. What is said after this comes from it."""
    global source
    source = f"`{name}`"
    return json.load(open(R / name))


def says(words, value, shown, unit=1.0):
    """The text holds these words, and the value rounds to what they say."""
    global done
    assert words in TEXT, f"not in the text: {words}"
    digits = len(shown.split(".")[1]) if "." in shown else 0
    assert abs(value * unit - float(shown)) <= 0.5 * 10 ** -digits + 1e-12, (words, value * unit, shown)
    done += 1
    rows.append((words, shown, source))


# ---- constants of nature and Planck's values of 2018 ----
G, c, hbar, eV, mp, me = 6.67430e-11, 299792458.0, 1.054571817e-34, 1.602176634e-19, 1.67262192e-27, 9.1093837e-31
Mpc, year = 3.0856775814913673e22, 365.25 * 86400
H0, OL, OM = 67.36e3 / Mpc, 0.6847, 0.3153
rho = 3 * H0**2 * OL / (8 * math.pi * G)
says("5.84 · 10⁻²⁷ kg/m³", rho * 1e27, "5.84")
says("three and a half atoms of hydrogen", rho / (mp + me), "3.5")
says("Its fourth root is 2.24 meV", (rho * c**2 / eV * (hbar * c / eV) ** 3) ** 0.25 * 1e3, "2.24")
says("larger by 10^122.95^", math.log10(c**5 / (hbar * G**2) / rho), "122.95")
says("one millimetre and six tenths", (math.cosh(math.sqrt(8 * math.pi * G * rho / 3) * 1e9 * year) - 1) * 1e3, "1.6")
turn = (2 * OL / OM) ** (1 / 3)
says("at a redshift of 0.63", turn - 1, "0.63")
age = lambda a: 2 / (3 * H0 * math.sqrt(OL)) * math.asinh(math.sqrt(OL / OM) * a**1.5)
says("about six billion years back", (age(1) - age(1 / turn)) / year / 1e9, "6")

# ---- the theory: the two worlds, with numbers chosen at random ----
E2, cc, Z, v, p, Q, Rate, R0 = 0.7, 0.31, 1.9, 0.6, 1.3, 0.2, 2.5, 1.1
first = lambda k: Rate**2 - E2 * R0**2 - k / Z * R0**6 + Q**2 / R0**2
speed2 = lambda k, r: E2 * r**2 + k / Z * r**6 + first(k) - Q**2 / r**2
hubble2 = lambda k, r: 4 / 9 * (p / (v * r * r)) ** 2 * speed2(k, r) / r**2
assert abs(hubble2(cc, R0) - hubble2(2 * cc, R0)) < 1e-12 and abs(first(cc) - first(2 * cc) - cc / Z * R0**6) < 1e-12
says("exactly twice that of the first", hubble2(2 * cc, 1e4) / hubble2(cc, 1e4), "2.000000")
says(r"\Lambda=\frac{4p^2}{3v^2Z}\,c", 3 * hubble2(cc, 1e4) / (4 * p**2 / (3 * v**2 * Z) * cc), "1.000000")

# ---- a vacuum that has come to rest: a field held by U = V0 + A^4 T, moved a little ----
V0, A = lambda f: 2.0 + 0.8 * (f - 0.1) ** 2 + 0.05 * f**4, lambda f: math.exp(0.3 * f + 0.1 * f * f)
def rest(T):
    f, h = 0.0, 1e-4
    U = lambda x: V0(x) + A(x) ** 4 * T
    for _ in range(60):
        f -= (U(f + h) - U(f - h)) / (2 * h) / ((U(f + h) - 2 * U(f) + U(f - h)) / h**2)
    return f, U(f) / A(f) ** 2, (U(f + h) - 2 * U(f) + U(f - h)) / h**2, U(f)
T, d = 0.4, 1e-4
f0, _, _, _ = rest(T); a0 = A(f0)
(fa, ha, _, _), (fb, hb, _, _), (_, _, stiff, U0) = rest(T - d), rest(T + d), rest(T)
s, dT = (fb - fa) / (2 * d * a0**4), 2 * d * a0**4                              # an energy in the units in which A = 1
assert stiff > 0 and abs((hb - ha) * a0**2 / dT - (1 + U0 / 2 * stiff * s * s)) < 1e-5 and (hb - ha) * a0**2 / dT > 1
assert r"1+\frac{U}{2}\,U''s^2" in TEXT; done += 1

# ---- the forty-eight ideas ----
ideas = json.load(open(HERE.parent / "simulation/ideas.json"))
count = {g: sum(i["group"] == g for i in ideas) for g in ("sorted", "by hand", "fails", "typical")}
assert count == {"sorted": 14, "by hand": 24, "fails": 9, "typical": 1} and "For fourteen of them" in TEXT and "Twenty-four we examined" in TEXT and "Nine fail" in TEXT; done += 1
names = {i["number"]: i["name"] for i in ideas}
assert "the ideas 41, 43, 29 and 36" in TEXT and "Lombriser" in names[41] and "Stenflo" in names[43] and "ghost" in names[29] and "Pre-geometric" in names[36]; done += 1
bde = json.dumps(load("bde-background.json"))
import re
near = lambda x: min((abs(float(m) - x), float(m)) for m in re.findall(r"-?\d+\.\d+(?:[eE][-+]?\d+)?", bde))[1]
says("1.68 thousandths of an electron volt", near(1.676), "1.68")
says("from 1.09 to 2.58", near(1.0892), "1.09"); says("from 1.09 to 2.58", near(2.585), "2.58")

# ---- the ideas that fail ----
beck = load("electron-formula.json"); planck = beck["calibrations"]["planck_2018"]
says("gives 4.10 where", beck["density_gev_per_m3"], "4.10"); says("gives 3.27, with", planck["density"], "3.27"); says("an error of 0.09.", planck["sigma"], "0.09")
says("by nine times the error", planck["z"], "9"); says("Of 6358 formulas", beck["language_size"], "6358"); says("thirty come nearer", planck["chance_count"]["closer_than_beck"], "30")
says("misses by 2.1 errors", next(v["z"] for k, v in beck["calibrations"].items() if k != "planck_2018"), "2.1")
curve = load("causal-variation-curvature.json"); at = curve["item1_item2"]["by_zeta"]
says("by −0.0064 in", at["0.50"]["omega_k"], "-0.0064")
says("is 3.7 errors away", (0.0007 - at["0.50"]["omega_k"]) / 0.0019, "3.7")
seq = load("sequester-slope-supernova.json")
says("We computed 62,558 universes", seq["grid"]["integrated"], "62558"); says("1048 exploding stars", seq["references"]["supernovae"], "1048")
says("sum of squares is 485", seq["references"]["einstein_de_sitter"]["chi2"] - seq["references"]["flat_constant_vacuum"]["chi2"], "485")
says("bent by 42 hundredths more", load("nonlocal-lensing.json")["today"]["Sigma"] - 1, "42", 100)
says("1549 times too much", load("diffusion-estimate.json")["steps"][5]["lambda_over_alpha_lambda_obs"], "1549")
says("40 of 100 would see", load("causal-entropic.json")["distributions"]["MD14"]["q_planck2018"], "40", 100)

typical = load("causal-entropic.json")["distributions"]["MD14"]; seen = rho * c**2 / (c**7 / (hbar * G**2))
assert "five times smaller or thirteen times larger" in TEXT and typical["lo"] < seen / 5 and seen * 13 < typical["hi"]; done += 1
source = "calculated"
says("about once in forty thousand cases", 1 / math.erfc(4.2 / math.sqrt(2)) / 1e4, "4")

# ---- distances and growth ----
fold = load("survey-prediction.json")
says("a constant energy gives 17.47", fold["constant"][2]["mean"][0], "17.47"); says("up to a half gives 17.48", fold["variants"]["0.5"]["folds"][2]["mean"][0], "17.48")
says("measurement gives 17.35, with an error of 0.18", fold["observations"][3]["value"], "17.35"); says("with an error of 0.18", fold["observations"][3]["sigma"], "0.18")
assert abs(fold["constant"][2]["mean"][0] - fold["variants"]["0.5"]["folds"][2]["mean"][0]) < 0.1 * fold["observations"][3]["sigma"]; done += 1
bench, mimic = load("gravity-bench.json"), load("same-note-growth.json")["models"]
says("against 0.750", bench["A"]["growth"]["2.0"]["mean"], "0.750"); says("gives 0.747 at this redshift", bench["models"]["0"]["scales"]["0.03"]["growth"]["2.0"]["mean"], "0.747")
says("gives 0.713 against", mimic["one"]["2.0"]["mean"], "0.713"); says("it gives 0.759", mimic["two"]["2.0"]["mean"], "0.759")
pair = load("public-growth-precision.json")
for words, key, shown in (("to 16 hundredths", "zero_correlation", "16"), ("completely it is 4 hundredths", "correlation_plus_one", "4"), ("opposed 22", "correlation_minus_one", "22")): says(words, pair[f"approximate_log_ratio_sd_at_{key}"], shown, 100)

# ---- the two computed universes ----
n, source = json.load(open(HERE.parent / "simulation/facts.json")), "`simulation/facts.json`"
says("16,777,216 points", n["points"]["number"], "16777216"); says("a hundred billion suns", n["points"]["suns"] / 1e11, "1"); says("1100 million light-years", n["points"]["box_mly"] / 100, "11")
assert len(n["points"]["tests"]) == 9 and all(t["ok"] for t in n["points"]["tests"]) and "passed all nine" in TEXT; done += 1
stars = load("rising-energy-distances.json"); less = stars["less_clumped_today_equal_start"]; joint = stars["galaxies_stars"]; light = {k: v for k, v in stars["with_oldest_light"].items() if k != "no stars"}
says("by 1 hundredth in the measure", less["0.1"], "1", 100); says("by 1 hundredth in the measure", 1 - n["clumping_today"], "1", 100); says("it would have been 5 hundredths", less["0.5"], "5", 100)
for name, shown in (("pantheonplus", "29.9"), ("desy5", "5.7"), ("desdovekie", "23.7")): says("grows by 29.9, 5.7 and 23.7", joint[name]["0.5"], shown)
says("makes 6.1 of it", -joint["desdovekie"]["0.1"], "6.1")
says("falls by 5.0 with the fourth", -joint["union3"]["0.5"], "5.0"); says("it is 9.1", stars["galaxies"]["0.1"], "9.1")
for words, sums, pick, beta, shown in (("by 8 to 52", light, min, "0.5", "8"), ("by 8 to 52", light, max, "0.5", "52"), ("by 4.5 to 9.4", joint, max, "0.1", "-4.5"), ("by 4.5 to 9.4", joint, min, "0.1", "-9.4"), ("by 2.9 to 9.4", light, max, "0.1", "-2.9"), ("by 2.9 to 9.4", light, min, "0.1", "-9.4")): says(words, pick(v[beta] for v in sums.values()), shown)
gap = stars["growth_gap"]
for words, pick, beta, shown in (("of 4 to 7 thousandths", min, "0.1", "4"), ("of 4 to 7 thousandths", max, "0.1", "7"), ("21 to 30 thousandths", min, "0.5", "21"), ("21 to 30 thousandths", max, "0.5", "30")): says(words, pick(v[beta] for v in gap.values()), shown, 1000)
says("sum of squares of 10.3", n["ruler_fit"]["constant"][2], "10.3"); says("it is 8.8", stars["galaxies"]["0.5"], "8.8"); says("it is 9.1", n["ruler_fit"]["rising"][2], "9.1")
if sys.argv[1:] == ["--table"]:
    print("| In the paper | Value | From |\n|---|---:|---|")
    for words, shown, where in rows:
        print("|", words if "\\" not in words else "the constant of § 3, against the formula", "|", shown, "|", where, "|")
else:
    print(done, "numbers agree with their sources")
