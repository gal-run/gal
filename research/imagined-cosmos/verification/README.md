# Imagined Cosmos verification toolchain

A claim-manifest CLI, a Lean 4 / Mathlib proof layer judged by `lake comparator` with independent kernel replay, and empirical
replay adapters around the existing DESI/Planck scripts and established Boltzmann and likelihood tools. It **verifies the existing
research; it adds no physics result.** The scorecards, confidence levels and the Euclid pre-registration of #2518/#2519 are
read, never edited.

Founder-priority item of 21 Nov 2026 (routed from the Codex human seat; worker `imagined-cosmos`). It serves the North Star of
17 Nov: solve dark energy. Pinned contract: `entry.txt` and `toolchain.txt` of
`imagined-cosmos-comparator-20261121` (quoted in the PR description).

| Read this | For |
|---|---|
| `results/VERDICTS.md` (not in this repository; see README) | the per-claim proof and data verdicts, the requirement statuses, and everything that is not a plain pass |
| [`AUDIT.md`](./AUDIT.md) | every third-party tool and data set: source, licence, pinned version, published checksum, what was **not** verified |
| [`PINS.json`](./PINS.json) | the exact versions and data identifiers |
| [`HISTORY.md`](./HISTORY.md) | accounting for PRs #2384–#2391 (issue #2392) and for #2518/#2519 |
| [`claims/claims.json`](./claims/claims.json) | the canonical claims; `claims/tolerances.json` the tolerances (each cites the existing check it equals) |

## How to read a verdict

The [research glossary](../data/research-terminology.json) distinguishes theories
and frameworks, model families, models, hypotheses, theorems, and evidence.
Run `node verification/bin/claims.mjs terminology` for the same definitions in
machine-readable form. In the manifest, `proof`, `data`, and `control` name
the verification method. A proof verdict applies to its named theorem under
its assumptions. A data verdict applies to the specified inputs and procedure.

## What is fixed independently of candidate code

`claims/CANONICAL.sha256` hashes the claims, tolerances, pins, the Lean **challenge** files (`lean/Challenge.lean`,
`lean/ChallengeCC.lean`, the paired challenges), every Comparator config, the lakefile and toolchain pin, the Python lock, the
existing evals (`eval/eval.mjs`, `eval/eval-exact.mjs`), the CLASS patch, the fixture manifest, and the Euclid note, stamp and signer
file. It is committed **before** any candidate proof or adapter (see `git log`: the canonical commit precedes the commits that add
`lean/Solution*.lean`, `lean/Negative/*.lean` (candidates), `adapters/` and `bin/`). `claims.mjs run` refuses to start unless
`claims.mjs validate` passes, and control `N-CHANGED-CLAIM` shows a flipped sign in a claim, in the challenge, a loosened
tolerance or a weakened expectation is rejected.

## Layout

```
bin/claims.mjs        the one claim-manifest CLI (zero dependencies, Node >= 20)
claims/               claims.json, tolerances.json, CANONICAL.sha256
lean/                 Lake project pinned to Lean 4.36.0 and Mathlib v4.36.0 (commit fc4f59e5…)
  Challenge.lean      trusted background statements          Solution.lean    candidate proofs
  ChallengeCC.lean    cosmological-constant statements       SolutionCC.lean  candidate proofs
  comparator*.json    Comparator configs (axiom allow-list is exactly propext, Quot.sound, Classical.choice)
  controls/*.json     configs of the negative controls       Negative/*.lean  the controls and their paired challenges
adapters/             one small Python adapter per kind of evidence (`lean_comparator`, `node_eval`, `inputs_pinned`,
                      `fixtures_regen`, `independent_replay`, `class_hyrec`, `planck_profile`, `euclid_stamp`,
                      `scorecard_six`, `cc_numeric`, `canonical_tamper`)
python/               requirements.in + the hash lock (42 wheels)
results/              verdicts.json, VERDICTS.md, one file per claim, logs, retained negative results
```


## Design an experiment and replay the 3D paper simulation

The design command ranks conditional measurements for two specified expansion histories across five public calibrations. It also measures how much a proposed fluctuation observable resolves among the paper's microscopic controls. The source and interpretation are in [Choosing experiments](EXPERIMENT-DESIGN.md). The standalone 3D simulation (`public/condensate-expansion-3d.html`; `scripts/fetch_data.py films`) runs offline when opened in a browser and is available at /condensate-expansion-3d.html in the app.

From the Imagined Cosmos root with NumPy and SciPy available, run

~~~bash
python verification/python/experiment_design.py /tmp/experiment-design.json
python verification/python/experiment_design.py /tmp/alternative-design.json --prior-octic 0.2 --noise-scale 0.5 --cost LRG/joint=4
python verification/python/condensate_expansion_3d.py --check
python verification/tests/test_research_design.py
~~~

After changing the paper's Figure 1 background or scene, use the simulator's --write option and replay the checks. The default npm test checks the committed demo without installing Python. The isolated browser check uses Playwright with Chromium and takes a standalone page path and an output directory. Both primary WebGL2 and software rendering are exercised. The locally bundled Three.js r180 engine and its MIT license live beside the figure. Run bash whitepaper/figures/build-three-0.180.0.sh to reproduce its pinned bytes. The rendering and scientific replay use no hosted inference service.

## Run

```bash
node verification/bin/claims.mjs validate                       # canonical files match their hashes
node verification/bin/claims.mjs show                           # the 44 claims
IC_PYTHON=<locked venv python> IC_DATA_ROOT=<folder with desi-dr2-raw/> IC_LAKE=<pinned lake> \
IC_PLANCK_PACKAGES=<cobaya packages dir> IC_CLASS_TARBALL=<class v3.4.3 archive> \
  node verification/bin/claims.mjs run [--claim ID]... [--group G] [--kind K] --continue
node verification/bin/claims.mjs report
```

Provision a development VM with `python3 verification/provision.py check` (verifies every artifact against `PINS.json`, installs nothing:
exercised with an accept control and a one-character-wrong-digest rejection) then `provision.py install` (Elan from its digest-checked tarball,
the digest-checked Lean archive, `bubblewrap` with unprivileged user namespaces, the hash-locked Python environment, the CLASS source, the Planck native
data); it refuses to run when `/` has less than 40 GiB free: heavy artifacts (Mathlib cache, Planck data, CLASS build) belong on the VM, not on the orchestration seat.

## Two verdicts per claim

* **proof**: `accepted` / `rejected` / `error` from `lake comparator`: the named theorem has exactly the challenge's type over the
  challenge's definitions, uses only the three standard axioms, and the exported declarations replay through Lean's kernel and the
  independent kernels (`--paranoid`: `leanchecker-paranoid`, `lean4lean`, `nanoda`, `con-leche`, `con-ron`). Exit code 2 (could not start)
  is `error`, never a rejection.
* **data**: `reproduced` / `unreproduced` / `pending` / `rejected-input` / `error` / `not-run` for the replay on real published inputs.
  A run that does not finish inside its time cap is `unreproduced`. Anything that is not a plain pass stays in `VERDICTS.md`.

## Coverage map: what the Lean theorems do and do not cover

* `lean/Challenge.lean` formalizes the **late-time, matter-only** conserved-matter H²-line model of `theory.ts` and `eval/eval.mjs`:
  E²(z) = [Ωm(1+z)³ + Ω_Λ0 − ν]/(1 − ν). The exact slope closed form and its domain `0 < ν < 1 − Ωm` are those of the derivative
  of that matter-only background.
* The background used for the CMB in `exact-background.ts`, and the CLASS model of PR #2519, **also contain radiation and neutrino
  terms**; that changes the physical interpretation (the 1/(1−ν) rescaling is then a rescaling of *every* conserved density, i.e.
  G_eff = G/(1−ν)). `P-GENERAL-SPECIES-TWIN` proves that algebraic structure for an arbitrary conserved-species profile.
  Not formalized: the early-sector formulas (z\*, z_drag, r_d, θ\*) and the Boltzmann perturbations; those are covered numerically
  (`D-CLASS-HYREC`, `D-PLANCK-*`, the existing evals) and by nothing else.
* The slope sign is the **original independent sign check**: w_eff is *derived from E²(z)* by differentiation (as `eval/eval.mjs`
  does numerically), not from the closed form that once carried the wrong sign. The historical `w_a = −3να` is rejected (`N-HISTORICAL-WA`).
* `P-NU-UNIDENTIFIED` concerns the **late-time** comoving distance only (with a physical Ωm₂ ∈ (0,1) and ν < 1); absolute BAO scales also involve
  the sound horizon r_d, which is ν-dependent in the early-gravity form and is not covered by any Lean statement.
* The exact degeneracy (`P-RVM-EQ-LCDM`, `P-DISTANCE-DEGENERACY`, `P-NU-UNIDENTIFIED`) is **kept distinct** from the approximate
  likelihood fits (`D-SECOND-IMPL`, `D-PLANCK-PROFILE`) and from the radiative-stability challenge (`CC-*`).

## Why a rejection means what it says

H asked that each rejection be attributable to the sign or the statement, not to a missing tool or an unrelated build error.
Every negative control is a module that **builds** and is internally sound, and the judge, not the compiler, rejects it:

| Control | What differs from the accepted solution | Expected cause | Attribution control |
|---|---|---|---|
| `N-SIGN-FLIP-EFF` | the whole model with ν ↦ −ν (definition and statement) | statement | `N-SIGN-FLIP-EFF-CONTROL`: the same module is **accepted** against its own flipped challenge |
| `N-HISTORICAL-WA` | slope defined as −3να and claimed negative | statement | `N-HISTORICAL-WA-CONTROL`: accepted against its own challenge |
| `N-SORRY` | one proof replaced by `sorry` | axiom (`sorryAx`) | the unmodified `Solution` is accepted in `P-ALL-PARANOID` |
| `N-AXIOM` | one proof closed by `axiom cheat : ∀ P, P` | axiom | same |
| `N-DEFINITION-SWAP` | theorem text identical to the challenge's, but `rvmE2` is *defined* as the claimed answer (proof `rfl`) | statement (definition) | the text is the same, so only the definition differs |

`N-HISTORICAL-WA` redefines the slope as well as flipping the claim, so it does not isolate the sign from the redefinition by itself;
`N-SIGN-FLIP-EFF` (a pure ν ↦ −ν of the whole model) is the isolating control.

Why `definition_names` is empty in every config: in Lake 4.36.0's comparator (`src/lake/Lake/Check/Compare.lean`) a name listed
there is a *hole* whose definition the solver supplies, compared by type only; **every other constant reachable from a theorem's type
must be identical between challenge and solution** (`challengeConst != solutionConst` is an error). Listing `rvmE2` and friends there
would let a solver swap them, so they are deliberately not listed; `N-DEFINITION-SWAP` is the control, and its real output is in the
results.

The adapter classifies the cause from Comparator's exact messages (`theorem statement do not match`, `Const does not match between
challenge and target`, `Axiom '…' is not permitted`, `<kernel> kernel rejected the solution`; `Child exited with N` is a failed
build, not a rejection); the manifest counts a rejection as a pass **only if that cause equals the expected one**. A rejection with cause `tool` or `build` is a `fail` of the control. The same discipline applies to data:
a missing or one-byte-changed input is `rejected-input` (`N-MISSING-INPUT`, `N-CHANGED-INPUT`).

## Cosmological-constant challenge (distinct from the expansion-history fit)

`lean/ChallengeCC.lean` states, in the smallest physics definitions the theorems need (dimensionless FRW scalars, κ = 8πG): the
vacuum stress T = −ρ g as a p = −ρ fluid and, moved to the geometric side of the Einstein equation, a cosmological constant
Λ_eff = Λ_bare + κρ_vac. **The 00 and ii component equations of the flat-FRW Einstein equation are taken as definitions** (the standard
forms; deriving them from G_μν is not formalized). It also proves the sensitivity of Λ_eff to a quantum correction (exactly κΔ) and the
triangle inequality that two corrected values both compatible with `|Λ_eff| ≤ τ` force `|κΔ| ≤ 2τ` (that a larger correction forces
re-tuning is the interpretation). For the candidate **as formalized** (conserved-matter running vacuum) the present vacuum density is
unconstrained by the candidate's own equations: the family realises every target. (Observationally flatness ties κρ_Λ0/3 to the
*measured* H₀ and Ωm, which the model does not predict.) That is evidence that the candidate offers no mechanism for the small value;
it is not a proof that no mechanism can exist. The requirements are tracked in `claims.json` and reported in `VERDICTS.md`:

| Requirement | Status | Basis |
|---|---|---|
| explicit mechanism for the small effective Λ | **failed** | `CC-RVM-NO-MECHANISM` (proved: unconstrained in the formalized candidate) |
| survives quantum corrections | **failed** | `CC-RADIATIVE-INSTABILITY` (proved) with the one-loop sizes of `D-CC-SENSITIVITY` |
| Einstein-equation relation derived from the metric (not postulated) | **untested** | component equations are definitions (`R-CC-EINSTEIN`) |
| ν itself radiatively stable | **untested** | not formalized, not tested |
| assumption A1 (renormalized vacuum energies add to the bare term) | **untested** | a premise, scheme dependence not examined |
| discriminating observable | **partial** | S8 shift of the full-CMB fit (`D-CC-OBSERVABLE`); late-time distances are exactly ΛCDM's; current S8 uncertainty is not pinned, so "discriminating today" is *not decided* |

No Physlib or SciLean is used; see `AUDIT.md` for the evaluation and why.

[Retrospective DESI distance prediction and an independent growth forecast](SURVEY-PREDICTION.md) uses all 13 released distance ratios and the Gaussian covariance.
