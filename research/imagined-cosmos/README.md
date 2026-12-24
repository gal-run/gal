<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/logo-dark.svg">
  <img src="logo/logo.svg" alt="Imagined Cosmos logo: a tuning fork whose two prongs enclose a fitted sine curve" width="260">
</picture>

# Imagined Cosmos

**Reproduces a running-vacuum cosmology calculation and compares it with public DESI summary statistics.**

[Status](#status) · [Layout](#layout) · [Contributing](#contributing)

</div>

## The paper

Does any known theory say how much energy empty space has? [On the Energy of Empty Space](whitepaper/energy-of-empty-space.md)
puts this question to forty-eight ideas, our own among them. None gives the measured amount without being told it.
[The whole paper as a PDF](whitepaper/energy-of-empty-space.pdf) also contains the supplement and all 108 studies.
A [film](simulation/README.md) shows it in three and a half minutes, with two computed universes of 16,777,216 points each.

`python3 whitepaper/check_paper.py` compares every number of the paper with its source.

## What is Imagined Cosmos?

Reproduces a running-vacuum cosmology calculation and compares it with public DESI summary statistics. The project lives in `research/imagined-cosmos`.

**A dependency-free TypeScript reference implementation of a Running Vacuum
Model (RVM) background, confronted with public DESI summary statistics.**

> **This is a reproduction, not a discovery.** The cosmology implemented here —
> a "running" cosmological constant whose value evolves with the Hubble rate —
> belongs to an **established, peer-reviewed research program** developed over
> more than a decade by Basilakos, Polarski, Solà Peracaula, and collaborators.
> The exact conserved-matter background and CVC interpretation packaged here are
> phenomenological choices, not a uniquely identified literature variant or
> established solution. This repository contributes **no new measurement.** It
> re-derives an RVM-inspired effective background in self-contained TypeScript
> with **zero numerical dependencies**, and fits the running coefficient by a
> transparent χ² against published observational constraints. It exists as an
> educational, auditable reference —
> a way to *run the equations yourself* — and is framed accordingly throughout.
>
> In the code and UI the model is labelled **"CVC"** (a self-contained
> packaging of the running-vacuum equations of state). CVC is **not** a separate
> literature result; it is this project's educational implementation and
> horizon-motivated interpretation. The citations identify which ingredients are
> published and the limitations identify what remains a project assumption.

### What this is

- A small Next.js site that walks through the cosmological-constant problem and
  the running-vacuum response, with interactive, in-browser simulations.
- A pure-functions physics engine (`src/lib/physics/`) with **no external math
  libraries** — Friedmann integration, the RVM equation-of-state mapping, a
  correlated-Gaussian χ² likelihood, and a damped-Newton + analytic optimizer.
- A closed-loop "solver" that fits the single running coefficient **ν** to the
  DESI DR1 (w₀, wₐ) constraint and reports whether it falls within a teaching
  threshold, needs revision, or is strongly disfavoured in that approximation.
- An eval harness (`eval/`) that verifies the implementation against itself
  and against the literature (see **Reproducibility / eval harness** below).

## Contents

- [The paper](#the-paper)
- [What is Imagined Cosmos?](#what-is-imagined-cosmos)
- [Status](#status)
- [Reproduce](#reproduce)
- [Usage](#usage)
- [Architecture](#architecture)
- [Layout](#layout)
- [Development](#development)
- [Related](#related)
- [Maintainers](#maintainers)
- [Contributing](#contributing)
- [License](#license)

## Status

This work reproduces a published model and reports the scope of the comparison described below.

### What this repository holds

Imagined Cosmos moved here from GAL Runtime's private repository on 19 December 2026. Since version 0.1.0 of the paper
everything that is ours is public:

- **In this folder:** the paper, the 108 studies, the programs, the proofs, the results, the film's source and the small
  data files.
- **In three archives,** because they are large, or because this repository's check for hidden text admits no web pages:
  90 data files (434 MB), the earlier films and pages (67 MB) and the figures as SVG (8 MB).
  `python3 -I scripts/fetch_data.py` downloads the data, with `films` or `figures` the others.
- **With their owners:** 55 files of other people. [`THIRD-PARTY.json`](THIRD-PARTY.json) has the address and the SHA-256
  of each. `python3 -I scripts/fetch_third_party.py` downloads the ones the tests need, with `--inputs` also those of the
  studies.

Two kinds of file can't be here. 17 data sets of others that our programs rearranged: the program that makes each of them
from the original is named. And 30 files stay out. 22 belong to earlier films and a page that show the sky of Planck,
which ESA licenses for non-commercial use only. Three are pages cut from articles, and five are unused icons of a website
template. The [new film](simulation/README.md) takes the place of the earlier ones.

[`OPENING.tsv`](OPENING.tsv) says for each of these files where it is, whose it is, and its SHA-256.
[`REDACTIONS.md`](REDACTIONS.md) lists every published file that differs from its original, and why: links into the
private repository became plain text, and internal host names were removed.

### What this is NOT

- It is **not** a claim of new physics or a "solution" to the cosmological
  constant problem.
- It is **not** a substitute for a Boltzmann code (CLASS/CAMB) or a real MCMC
  cosmology pipeline. The χ² fit uses **compressed, published summary statistics**
  (rounded DESI w₀–wₐ marginals plus an approximately reconstructed correlation),
  not the DESI likelihood. Planck and SH0ES H₀ values are displayed for context;
  this background-only implementation does not predict an H₀ shift.
- The optional CVC-2.0/ν₂ UI path is a CPL-only teaching control. A stable,
  physically justified H⁴ background evolution is not implemented.
- It contains **no model weights, no training data, and no machine-learning
  components.** "Generative AI" in the UI refers only to the optional, offline
  generation of decorative SVG/raster hero art (see `docs/`).

## Reproduce

### Getting started

```bash
npm ci
npm run dev          # http://localhost:3000
```

```bash
npm run build        # production build (Next.js standalone)
npm run lint         # eslint
npm run eval         # run the reproduction eval harness (see below)
```

The physics engine is decoupled from React and can be imported directly:

```ts
import { computePredictions } from "./src/lib/physics/theory";
import { bestFit } from "./src/lib/physics/optimizer";
import { CONSTRAINTS } from "./src/lib/physics/data";

const fit = bestFit(CONSTRAINTS);   // best-fit ν vs DESI DR1
const pred = computePredictions({ nu: fit.nu });
console.log(pred.Ez(1.0));          // E(z=1) = H(z)/H0
```

### Reproducibility / eval harness

`npm run eval` runs `eval/eval.mjs`. Prerequisite: `npm ci` first —
Test 6 compiles the production TypeScript kernels with the repo
TypeScript (exactly like the regression suite) and exercises them
directly; without installed devDependencies it stops with that
message. The harness asserts:

1. **Friedmann constraint** — the closed-form E(z) solves its own running-vacuum
   Friedmann equation `E² = Ω_m0(1+z)³ + Ω_Λ0 + ν(E²−1)` to machine precision.
2. **CPL sign self-consistency** — `wₐ`, obtained by numerically differentiating
   the effective equation of state derived from E(z), is **positive** for ν > 0
   and agrees at leading order with `wₐ = +3ν·α + O(ν²)` (so a regression to `−3ν·α`
   fails this test).
3. **DESI confrontation (sign only reproduces)** — in the stated illustrative
   Gaussian, the χ² minimum sits at **ν* ≈ 0.045** (close to ΛCDM) with
   **χ²_min ≈ 15.23** and √χ² ≈ 3.90 as a Mahalanobis radius: the H²-line is
   **disfavoured** by this approximation, not a
   fit. DESI prefers wₐ < 0, while the model gives wₐ > 0 for ν > 0; only the
   literature-supported *sign* (ν > 0) carries over. This is not a standalone
   Gaussian Nσ statement. (The earlier "ν ≈ 0.5, within ~2σ" result was an
   artifact of a now-corrected CPL sign error; see the
   whitepaper §6.)
4. **ΛCDM limit** — ν = 0 reproduces standard ΛCDM (w₀ = −1, wₐ = 0, E(z) the
   flat-ΛCDM form) exactly.
5. **DESI DR2 (added beside DR1, which is unchanged)** — the same fit against the DR2
   (w₀, wₐ) posteriors for DESI+CMB and DESI+CMB+{Pantheon+, Union3, DES-SN5YR}. The harness
   asserts the chain moments reproduce the published marginals, the fit matches its own
   scan, the compressed Gaussian tracks the published ΛCDM preference, and that DR2
   leaves the DR1 verdict ("needs revision", not "strongly disfavoured") in place with
   χ²_min of the DR1 combination rising from 15.23 to 18.12. A reproduction; nothing new is
   claimed. See the dated note above.

`./check.sh` re-runs everything this release can check on its own: it downloads and verifies the third-party files,
restores the OpenTimestamps proofs, runs the offline DESI and Union3 fixture verifiers, checks the canonical claim files
(`claims.mjs validate`), then runs `npm test`, `npm run eval`, lint and the build. On 19 December 2026 every step passed.

## Usage

### Physics API contracts

Public entry points and their failure semantics (full detail in
`CHANGELOG.md`):

- `computePredictions(params)` — validates once at construction
  (finite params, `H0 > 0`, `nu < 1` for the CVC-1.0 background);
  matter-only `omega_lambda0 = 0` is accepted for distances,
  with the CPL `w0`/`wa` outputs NaN (undefined map).
- `Ez(z)` throws `RangeError` where `E^2(z) < 0` (no clamp);
  `comovingDistance(z)` instead returns the signed ±Infinity
  sentinel for non-expanding backgrounds and throws
  `QuadratureExhaustionError` when quadrature cannot certify.
- `solveGrowth(params)` — fixed-grid RK4 growth; `steps` in
  [100, 1e6], `aStart` in [1e-8, 1e-2], `nu < 1`; three
  Float64Array grids retained per solution.
- `adaptiveSimpson(f, a, b, tol, maxDepth, maxEvals)` throws
  `NonFiniteSampleError` / `QuadratureExhaustionError` rather
  than returning out-of-tolerance values.

### Research terminology

The census tracks theories, frameworks, model families, and particular models.
A **hypothesis** is a claim we can test. A **theorem** is a claim proved from
explicit assumptions. Simulations and observational fits supply numerical or
empirical evidence within their stated scope.

The [research glossary](data/research-terminology.json) defines the terms used
by the Models page and verification reports. The [theory census](verification/THEORY-CENSUS.md)
gives the scope and status of the approaches we track.

## Architecture

### The physics, in one paragraph

The Running Vacuum Model treats the vacuum energy density as a function of the
Hubble rate, ρ_Λ(H) = ρ_Λ₀ + (3ν/8π) M_P² (H² − H₀²) (plus an optional H⁴
term). A single dimensionless coefficient **ν** controls the running; ν = 0
recovers ΛCDM. Linearising near today maps ν onto the Chevallier–Polarski–Linder
(CPL) parameters to first order via w₀ = −1 + ν·α + O(ν²) and
wₐ = +3ν·α + O(ν²), with α = Ω_m0/Ω_Λ0 (so wₐ > 0 for ν > 0 near ΛCDM).
The UI restricts this linearised teaching map to |ν| ≤ 0.1; that range is a
project guardrail, not a confidence interval or literature bound. The
modified Friedmann equation has the closed analytic form
E²(z) = [Ω_m0(1+z)³ + Ω_Λ0 − ν] / (1 − ν) in the H²-only case, which this
project reproduces and cross-checks numerically.

## Layout

| Path | Contents |
|---|---|
| [`src`](src) | Reference implementation and application |
| [`data`](data) | Data used by the reproducibility materials |
| [`eval`](eval) | Evaluation fixtures |
| [`verification`](verification) | Independent calculation and verification records |
| [`whitepaper`](whitepaper) | Written research |

### Repository layout

```
src/lib/physics/   pure physics engine (no deps): theory, data, likelihood, optimizer
src/components/     interactive canvas simulations + solver UI
src/app/            Next.js routes: chapters + /solve solver + /papers bibliography
eval/               reproduction eval harness (`npm run eval`)
data/               derived summary of the public DESI DR2 chains (moments, hashes)
scripts/            fetch-dr2-chains.py + derive-dr2-posteriors.mjs (re-derive data/ from Zenodo)
whitepaper/         reproduction note and the DR2 update (re-derivation, cited)
docs/               asset/visual generation workflow
tests/              regression suite and the independent Python oracles (tests/prototypes/)
verification/       claims, Lean proofs, Python replays, computed results and their provenance records
prereg/             pre-registration stamps
```

## Development

### Testing

Run `python3 -I scripts/fetch_third_party.py` once, then `npm test`. The suite runs the regression, exact-fit,
terminology and paper-simulation tests in `tests/`. It needs Node >= 22 (see `engines` in package.json) and
**python3 >= 3.10**: it executes the independent Python oracles in `tests/prototypes/` and fails if python3 is missing
or too old (the only opt-out is `IC_ALLOW_NO_PYTHON=1`, refused when `CI` is set; `IC_PYTHON` may pin an interpreter).

The cross-implementation oracles and the twin-degeneracy grid scans run in the default suite by design: they are the
cross-implementation evidence, and a fast lane that skipped them would let the drifts they exist to catch pass
unseen. On 19 December 2026 the full `npm test` (162 tests, 2 skipped) took 175 s under Node v24.19.0. The physics
entry points are compiled once by `scripts/build-physics.cjs` into `IC_PHYSICS_BUILD_DIR` and shared, stamp-checked, by
the verifiers and the suite. The two tests of the interactive pages in `public/` skip here, with that reason, because the
pages are not in this repository.

`npm run verify:desi` and `npm run verify:union3` check the fixtures against their pinned upstream digests offline;
their `--online` mode re-downloads and compares (last runs 2026-11-10, exit 0; records in `tests/fixtures/`).

## Related

### Primary citations (the physics this reproduces)

- **Basilakos, S., Polarski, D., Solà, J. (2012)** — *"Generalizing the running
  vacuum energy model and comparing with the entropic-force models."*
  Phys. Rev. D 86, 043010 / arXiv:1204.4806. The running-vacuum equation-of-state
  mapping and dynamical-DE phenomenology reproduced here.
- **Solà Peracaula, J., Gómez-Valent, A., de Cruz Pérez, J., Moreno-Pulido, C.
  (2023)** — *"Running Vacuum in the Universe: Phenomenological Status in Light of
  the Latest Observations, and Its Impact on the σ₈ and H₀ Tensions."* Universe
  9(6), 262 / arXiv:2304.11157. The RVM phenomenology baseline; the literature
  supports the *sign* (ν > 0) used as the reproduction reference.

Observational inputs (all public):

- **Planck Collaboration (2020)** — Planck 2018 results VI, arXiv:1807.06209.
- **Riess et al. / SH0ES (2022)** — arXiv:2112.04510.
- **DESI Collaboration (2024)** — DESI 2024 VI, arXiv:2404.03002.
- **DESI Collaboration (2025)** — DESI DR2 Results II, arXiv:2503.14738 (v3, PRD 112, 083515);
  chains: Zenodo doi:10.5281/zenodo.16644577 (CC BY 4.0). See
  [`whitepaper/dr2-update-20261117.md`](./whitepaper/dr2-update-20261117.md).
- **Brout et al. (2022)** — Pantheon+, arXiv:2202.04077. **DES Collaboration (2024)** — DES-SN5YR, arXiv:2401.02929.
  **Rubin et al. (2023)** — Union3, arXiv:2311.12098. Read from CobayaSampler/sn_data at a pinned commit; the
  supernova fixtures in `data/dr2-exact/` are sufficient statistics computed from them by
  `scripts/prepare-dr2-exact-data.py`.
- **Alam et al. (2021)** — eBOSS DR16 cosmology, arXiv:2007.08991; BAO-plus likelihood files from the SDSS DR16 release.

The in-app `/papers` page carries the full annotated bibliography.

## Maintainers

GAL Runtime research, in [gal-run/gal](https://github.com/gal-run/gal).

## Contributing

Read the [repository instructions](../../AGENTS.md). Changes go through pull requests against `gal-run/gal`.

Issues and pull requests are welcome. Because this is a *reproduction*, contributions that sharpen agreement with the
published literature, add citations, or improve the numerical cross-checks are especially valued. Please keep claims
faithful to the cited papers.

## License

Text, figures and data under [CC BY 4.0](LICENSE-TEXT); code under [Apache-2.0](LICENSE). Third-party files keep their
own terms and are not stored here (see [`THIRD-PARTY.json`](THIRD-PARTY.json)).
