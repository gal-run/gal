# Redactions

This file lists every difference between this copy of Imagined Cosmos and the original in GAL Runtime's private
repository at commit `1daf85e61ef1c34433f69c32fd243276eb43eb2e`. It was computed by comparing the two trees byte for byte. Files that are elsewhere are listed in
[`OPENING.tsv`](OPENING.tsv), with the place, the owner and the SHA-256 of each; the README says why.

## Changed files

305 published files differ from their originals. [`REDACTIONS.tsv`](REDACTIONS.tsv) gives, for each, the reasons
and the SHA-256 of the original and of the published bytes. The reasons:

| Reason | What changed |
|---|---|
| `comment` | Comments in Markdown were removed. They do not render, and this repository publishes no text a reader cannot see. |
| `links` | Links into the private repository became plain-text references that keep their identifiers, such as `private record monorepo#5390 comment 7324874938` or `private file PATH at monorepo REF`. |
| `hosts` | Internal host names, an account name, internal routes and home-directory paths became neutral words, such as "a research worker" or "a GAL Runtime workstation". |
| `math` | A space after `<` in mathematics and inequalities, so that no renderer reads `<z` as the start of an HTML tag. |
| `figure` | References to `figures/NAME.svg` point to `figures/NAME.png` (see below). |
| `heldback` | Links to files that are not in this repository became their text, with the place where the file is, or with "(not in this repository; see README)". |
| `tests` | The two tests of the interactive pages skip, with that reason, when the page is not present. |
| `canonical` | One line of `verification/claims/CANONICAL.sha256` (see below). |
| `readme`, `license`, `gitignore` | Rewritten for this repository: what it holds, how to check it, the open licences, and the downloaded files kept out of git. |

None of these changes alters a number, a result or an argument.

### Recorded digests

45 of the changed files are recorded by SHA-256 in a record of this tree (`verification/PINS.json`, a
`*-provenance.json` under `verification/results/`, or a dated note), and those records keep the digests of the originals.
Checking such a file here against its record fails, by design: the record states what was registered, and this ledger
states what changed since. GAL Runtime keeps the original bytes.

`verification/claims/CANONICAL.sha256` is the exception. `claims.mjs validate` checks the 283 canonical files against
it, so the one canonical file changed here, `verification/python/requirements.lock` (a home-directory path in its
generated header comment), has its line updated to the published digest, and `validate` passes. The original line held
`7135be800a50387584331aa520097db84f43227f6c1e24101e18914a60cbcbf0`. The canonical file's own original digest is
`2f782547d10776f55e2488821a034ab8d88c184465400c17b2641dbeb94a101e`.

The recorded files:

- `verification/CLOCK-BOUND-PROTOCOL.md`
- `verification/CLOCK-FIFTH-PROTOCOL.md`
- `verification/CLOCK-VACUUM-PROTOCOL.md`
- `verification/CONSTRAINED-GROWTH-PROTOCOL.md`
- `verification/CONSTRAINED-GROWTH.md`
- `verification/CONSTRAINED-RINGING-PROTOCOL.md`
- `verification/CURVED-DES-PRIMARY-PROTOCOL.md`
- `verification/CURVED-DES-WEIGHTED-PROTOCOL.md`
- `verification/CURVED-GEOMETRY-PROTOCOL.md`
- `verification/CURVED-OPTICS.md`
- `verification/DIFFUSION-ESTIMATE-PROTOCOL.md`
- `verification/ELECTRON-FORMULA-PROTOCOL.md`
- `verification/GFT-BOUNCE-NORMALIZATION.md`
- `verification/GFT-CLOCK-CONCENTRATION.md`
- `verification/GFT-CLOCK-CONDITIONING.md`
- `verification/GFT-COUPLED-DYNAMICS.md`
- `verification/GFT-HIGH-SPIN-VOLUME.md`
- `verification/GFT-KINETIC-CLOCK.md`
- `verification/GFT-QUANTUM-REALTIME.md`
- `verification/GFT-STABILIZED-DISTANCES.md`
- `verification/GFT-STATE-CALIBRATION.md`
- `verification/HORIZON-CLOSURE-PROTOCOL.md`
- `verification/PLANCK-MASS-VARIATION-PROTOCOL.md`
- `verification/PLANCK-SHEAR-CPL.md`
- `verification/PRESENT-DATA-CONDENSATE.md`
- `verification/SEQUESTER-LEFTOVER-PROTOCOL.md`
- `verification/SEQUESTER-SLOPE-PROTOCOL.md`
- `verification/TIDAL-DERIVATIVE-PROTOCOL.md`
- `verification/VACUUM-SHIFT-PROTOCOL.md`
- `verification/ZERO-ACTION-BOUNDARY-PROTOCOL.md`
- `verification/python/causal_variation_curvature.py`
- `verification/python/curved_figures.py`
- `verification/python/nonlocal_growth.py`
- `verification/python/nonlocal_growth_identities.py`
- `verification/python/nonlocal_lensing.py`
- `verification/python/nonlocal_lensing_checks.py`
- `verification/python/nonlocal_lensing_identities.py`
- `verification/python/nonlocal_screening.py`
- `verification/python/nonlocal_screening_checks.py`
- `verification/python/nonlocal_screening_identities.py`
- `verification/python/observer_boundary.py`
- `verification/python/optical_figures.py`
- `verification/python/requirements.lock`
- `whitepaper/mono-whitepaper.md`
- `whitepaper/render-pdf.py`

## Figures rendered to PNG

The 190 SVG figures in `whitepaper/figures/` were rendered to PNG at twice their size on a white background, and
each PNG sits where its SVG was. The repository's hidden-text check admits only a strict subset of SVG, and a raster image
cannot carry hidden text. The SVG files are in an archive: `python3 -I scripts/fetch_data.py figures`.

## Other files left out

| File | Bytes | SHA-256 |
|---|---:|---|
| **The private repository's issue templates and CI workflow. This repository has its own.** | | |
| `.github/ISSUE_TEMPLATE/bug_report.md` | 1516 | `cb6d7f12081776367ad61c8f9d4c9f699c3e7176f0916b85e6feea362c29c3fd` |
| `.github/ISSUE_TEMPLATE/feature_request.md` | 1408 | `baf6d2e032cf02e998e684d1764d7e74b9bf83d111a4486aac681a8616fe6866` |
| `.github/PULL_REQUEST_TEMPLATE.md` | 1728 | `a5a377d11471dd98eaf0a2b72b86200363c220dbb58e83a117f2d942a4e67f90` |
| `.github/workflows/ci.yml` | 812 | `20c2dbe889ce41c5c3ce3d2f3c6930c0c49605363471a3c0635dc46b806b4205` |
| **Project instructions written for the private repository. The repository's root `AGENTS.md` applies here.** | | |
| `AGENTS.md` | 344 | `5d59a1e0e85534782fb6ccfd72671987a95cb5270e815c6d7b7e2c426035f75a` |
| **Binary OpenTimestamps proofs, stored here as base64 text at the same path plus `.base64`. `base64 -d` restores the exact bytes, and `check.sh` does so.** | | |
| `verification/results/euclid/prereg-euclid-dr1-v0-20261117.md.ots.upgraded` | 4984 | `e2158d3fca8306c4a6bd496d9b554ac10f9f174d037faeb1f632dcc982acdeb9` |
| `whitepaper/prereg-euclid-dr1-v0-20261117.md.ots` | 770 | `92b1fa2fe705f562be9660f7c9aafd08765f6f2c9f28d4fba13f065ae9f9caa1` |
| **An older rendered PDF. `whitepaper/energy-of-empty-space.pdf` replaces it.** | | |
| `whitepaper/mono-whitepaper.pdf` | 7773438 | `564634a287102fae5eb3d5e6ed0511b6c8da868dea1145370e22f41d7481e0d0` |

## Files added

Besides the 190 PNG figures and the 2 `.base64` proofs: `LICENSE-TEXT`, `THIRD-PARTY.json`, `OPENING.tsv`, `DATA.json`, `check.sh`, `scripts/fetch_third_party.py`, `scripts/fetch_data.py`, the folder `simulation/`, `whitepaper/energy-of-empty-space*`, `whitepaper/book.py`, `whitepaper/check_paper.py`, and this file with `REDACTIONS.tsv`.

## A correction

Until version 0.1.0 a formula in `verification/OCTIC-FLUID.md` was damaged here. The program that made the public copy took `[h(1/s-1)/2](X-X_0)` for a link. It is now as in the original.
