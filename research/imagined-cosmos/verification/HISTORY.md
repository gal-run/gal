# Accounting for the earlier PR stack (#2384–#2391, issue #2392) and the open drafts (#2518, #2519)

Requested by the Codex human seat (COSMOS-TOOLCHAIN-READBACK-20261121): account for the historical PRs 2384–2391 via issue 2392.
Read 21 Nov 2026 from GitHub (state, head SHA, changed files). Nothing here changes any of those PRs.

## What each is

* **private record enterprise#2392** (open): the issue for "running-vacuum research continuation: fp64/BAO+CMB+growth+SNe stack (PRs #2384–#2391)". Its
  acceptance is *all eight stacked PRs merged in order #2384 → #2391, each scored ≥ 85 by GAL Review at its exact merged head with green
  exact-head CI*. **Unmet: none of the eight is merged.** This PR neither advances nor closes it.
* **#2384–#2391**: eight stacked, non-draft, open PRs (each based on the previous; #2384 on main). A TypeScript-only reproduction line
  (fp64 numerics, BAO, CMB priors, growth, exchange RVM, recombination, Union3, whitepaper). They contain no Lean, no Boltzmann-code replay
  and no full-Planck test.
* **#2518** (open, draft, base main): DESI DR2 update, the same χ² fit of ν. **#2519** (open, draft, base #2518's branch, merge state
  `CONFLICTING` with its base at the time of reading): exact RVM background, full Planck PR4 test, scorecards, Euclid pre-registration. **This
  PR is stacked on #2519's head `fc9a40d331`** (which contains #2518's `273d0f7c01`), because main (`fc6b6e2460e1`) has none of the exact RVM,
  the Planck profile, the scorecards or the Euclid stamp.

## Relationship

| PR | head | topic | files | files it shares with #2518/#2519 |
|---|---|---|---|---|
| #2384 | `fd7f2b0e20` | fp64 numerics layer + linear growth kernel | 7 | `README.md`, `eval/eval.mjs`, `tests/physics-regression.test.cjs` |
| #2385 | `a6ea0440d3` | DESI DR2 BAO likelihood + exact-background degeneracy (TypeScript) | 16 | `README.md`, `package.json`, `tests/physics-regression.test.cjs` |
| #2386 | `c5bccef7b4` | Planck distance priors + joint BAO+CMB likelihood | 7 | `README.md`, `tests/physics-regression.test.cjs` |
| #2387 | `a9f6df1f9c` | f sigma8 growth block | 7 | `README.md`, `tests/physics-regression.test.cjs` |
| #2388 | `e27d67613e` | matter-exchange RVM variant | 12 | `README.md`, `eval/eval.mjs`, `tests/physics-regression.test.cjs` |
| #2389 | `d143909961` | recombination-consistent early sector for the exchange RVM | 11 | `README.md`, `tests/physics-regression.test.cjs` |
| #2390 | `b363bebdfb` | Union3 supernova block (also touches .github/workflows) | 18 | `README.md`, `package.json`, `tests/physics-regression.test.cjs` |
| #2391 | `9bc46033bd` | reproduction whitepaper + guard tests | 7 | `README.md`, `tests/physics-regression.test.cjs` |

* **This PR adds only new files under `research/imagined-cosmos/verification/`.** It edits none of
  the files above, so it neither conflicts with the older stack nor supersedes it. Both stacks do edit `README.md`, `eval/eval.mjs`,
  `tests/physics-regression.test.cjs` and `package.json`: **merging #2384–#2391 and #2518/#2519 will conflict textually** in those four files. That is an
  existing property of the two lines, reported here, not resolved here.
* **Overlap of content, not of code.** #2385's "exact background degeneracy" is the TypeScript statement of what `P-RVM-EQ-LCDM` and `P-DISTANCE-DEGENERACY`
  now prove in Lean; #2386/#2389 are the TypeScript CMB-prior and early-sector line that #2519's exact background and the CLASS/HyRec cross-check replace
  with a Boltzmann-code test. None of the older numbers was re-run here; the claims manifest covers #2519's evals and data, not #2384–#2391's.
* **Two of the older PRs touch `.github/workflows`** (#2385, #2390). This PR touches no workflow file.

## What this means for the founder's acceptance on #2392

Nothing about #2392's merge criteria changes. If those eight PRs are to be merged or closed, that is a separate decision on their own
heads: a clean rebase over the main of 21 Nov (which already carries the DR1 harness at 12/12) and a choice between the two research lines
for the four shared files.
