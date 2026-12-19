# Can regularity determine the vacuum energy?

The cumulative paper derives and tests the condition for a second smooth light cone inside a hypothetical compact neutrino universe. This directory supplies the assumptions, independent computations and formal proof. The four-dimensional cosmological constant remains a free parameter in the effective action.

## What the test established

* For the benchmark spectrum, a stationary parent with inverse circumference at most one eV requires $|\rho|< 15.353$ eV⁴. At the MeV minimum, interval arithmetic gives $4.47< \omega< 4.52$ even for additive sources up to $10^{20}$ eV⁴ in absolute value. A nonzero linear perturbation cannot be regular at both cones. The conclusion applies to the declared branch, matter content, phase and one-loop dynamics.
* Elsewhere a nondegenerate zero of $DF$ yields infinitely many distinct linear resonances. The interval certificate covers every integer $n\ge128$. For $n=4,5$ direct evolution from both centres reproduces the nonlinear shifts in density predicted by perturbation theory. At fixed density, cubic and quadratic terms obstruct a continuous family through the respective linear solutions. Other isolated nonlinear trajectories remain possible.
* Choosing a Dirac mass of 0.52209404 keV produces a fifth mode at zero density. The actual Euclidean boundary condition yields a central displacement about $-4.30\times10^{-25}$ on two meshes. The conditional nonlinear density is $1.04\times10^{-3}$ eV⁴, about $4.16\times10^7$ times the cosmic reference. The estimate assumes an exact underlying resonance. Its shift is a perturbative coefficient, smaller than the resolution of direct double-precision source subtraction.
* With $D=\partial_{\log h}$, $(\omega^2-25)DF=(D-4)(D-6)F+24\rho$. Terms of fourth and sixth power cancel identically. A single eighth-power term gives $\rho=-C_8h^8/3$ at the linear resonance. The low-temperature electron–photon coefficient gives only $3.36\times10^{-35}$ eV⁴ at the inherited parent radius. Matching the cosmic reference with that term alone would require $h=184.95$ eV. Other terms and the nonlinear constraint matter.
* The positive-lapse gravity control reproduces the Airy propagator and its first two source derivatives to better than $5\times10^{-43}$. The integration cycle for the actual compact saddle remains open. Under the stipulated weak couplings the 446.2-day solar exposure gives fewer than $2.80\times10^{-4}$ expected visible in-vessel decays even at unit acceptance and high solar flux. Our single-state controls undershoot Borexino's published response by factors 2.69–5.97, precluding a reconstructed experimental likelihood.

## Reproduction

Start in the repository's research/imagined-cosmos/verification directory. The parent commit supplies earlier weak, phase and holonomy programs and inputs. The replay program enumerates them explicitly. It uses the Python interpreter and the NumPy, SciPy, mpmath and python-flint versions recorded in results/solar-replay.json. Source retrieval additionally uses pypdf and figure production uses Matplotlib.

    python python/solar_primary.py
    python python/solar_replay.py
    python python/solar_verify.py
    (cd lean && lake env lean SolarBoundary.lean)

The first command extracts and hashes the three author files. The released input enables the numerical replay with no network dependencies. The second command creates a new directory, runs twelve scientific programs and compares each numerical record byte for byte. Source metadata are obtained by running python/solar_sources.py. Run python/solar_figures.py with the desired output directory to regenerate the seven figures.

The Lean integer-mode theorem assumes continuity and endpoint inequalities. Arb checks the numerical inequalities using Bessel monotonicity and a uniform series-tail bound. The analytic properties of the microscopic series and the numerical library lie outside the Lean formalization. The exact scaling identity uses only the stated stationary and frequency equations. A controlled calculation of a microscopic sixth-power coefficient and a physical reason for imposing smoothness are still needed.

[Compact Standard Model](https://doi.org/10.1088/1126-6708/2007/06/078) · [Borexino](https://doi.org/10.1103/PhysRevD.88.072010) · [SNO](https://doi.org/10.1103/PhysRevC.88.025501) · [Solar spectrum](https://doi.org/10.1103/PhysRevC.73.025503) · [Lapse integral](https://doi.org/10.1103/PhysRevD.95.103508) · [Barton photon gas](https://doi.org/10.1016/0003-4916%2891%2990237-3)
