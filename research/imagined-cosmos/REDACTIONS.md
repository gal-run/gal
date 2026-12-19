# Redactions

This file lists every difference between this copy of Imagined Cosmos and the original in GAL Runtime's private
repository at commit `1daf85e61ef1c34433f69c32fd243276eb43eb2e`. It was computed by comparing the two trees byte for byte. Files left out whole are listed in
[`MANIFEST-HELD.tsv`](MANIFEST-HELD.tsv) (inputs, assets, films and pages) and [`THIRD-PARTY.json`](THIRD-PARTY.json)
(third-party files the tests download); the README says why.

## Changed files

308 published files differ from their originals. [`REDACTIONS.tsv`](REDACTIONS.tsv) gives, for each, the reasons
and the SHA-256 of the original and of the published bytes. The reasons:

| Reason | What changed |
|---|---|
| `comment` | Comments in Markdown were removed. They do not render, and this repository publishes no text a reader cannot see. |
| `links` | Links into the private repository became plain-text references that keep their identifiers, such as `private record monorepo#5390 comment 7324874938` or `private file PATH at monorepo REF`. |
| `hosts` | Internal host names, an account name, internal routes and home-directory paths became neutral words, such as "a research worker" or "a GAL Runtime workstation". |
| `math` | A space after `<` in mathematics and inequalities, so that no renderer reads `<z` as the start of an HTML tag. |
| `figure` | References to `figures/NAME.svg` point to `figures/NAME.png` (see below). |
| `heldback` | Links to files that are not in this repository became their text with "(not in this repository; see README)"; images became their alt text. |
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
cannot carry hidden text. The SVG files stay in the private repository; the scripts that draw them are here.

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
| **Checks of the films and interactive pages, which are not published (they read files in `public/`).** | | |
| `verification/tests/check_survey_flight.py` | 3551 | `af31176bd220e1feaa110739d67791417c072fee29b623a21dba44276ffb27d0` |
| `verification/tests/review_same_note.py` | 3359 | `918993a67a67b8fdb22a0d22513bc25451422ab0181254718bcd7e8d7850a127` |
| `verification/tests/test_gravity_screen.py` | 11082 | `b4326bb45746c3f2d61a88f7139b031a90b9ef894ad34221467bb64f739ccabd` |
| `verification/tests/test_same_note_browser.py` | 3842 | `4ffb7da0cd978f8b0a113350cc1dab6fde012e1ad85014f632c371638be8b057` |
| `verification/tests/verify_same_note.py` | 5513 | `b3cde822245339f3f47da0054ba02b4fc29cdae858480f1ce0cce36398f126a0` |
| `verification/tests/verify_unstruck.py` | 11584 | `01e06daf58b9426be1efb7c5d42bba13320d38260cbfdd5c22834687abf38a6b` |
| **A third-party photograph (JWST/MIRI image of M74; ESA/Webb, NASA & CSA) and its credit note, used by the film.** | | |
| `whitepaper/figures/M74-CREDIT.md` | 853 | `65a27b1637ede4a24ab1210301fadeae9717e467a0d7d10d4520ce689442cd63` |
| `whitepaper/figures/m74-webb.webp` | 391828 | `1bb9e3350256b290c3f91120e3b279df69eeaa791f8ac3153f39e7411504cf85` |
| **Sources of the interactive pages: templates, page scripts and the three.js build script.** | | |
| `whitepaper/figures/build-three-0.180.0.sh` | 1782 | `0b92a634b15590ae92ef1e9742734f6bef68f0a49b68da222c8a72c063e55893` |
| `whitepaper/figures/condensate-expansion-3d-shell.html` | 1960 | `9b0cf22ce1fc8fa5117b0ef92dd3bf1ff8a009f72e9d822971386fd4e502c8d8` |
| `whitepaper/figures/condensate-expansion-3d.template.html` | 16523 | `b06a45497f5aac5c026bbf6d848f6e4b4f8a6ea2ba8c0cfdc40a719ecb3fee4b` |
| `whitepaper/figures/cosmic-flight.template.html` | 25696 | `e8114cc8aff5e535f4fbbcc7ecac405b3a95023dd4cc4c2651f9ddad4a39468f` |
| `whitepaper/figures/cosmos-sound.js` | 3475 | `27e4a97621d538212e96b856e5f2f6e12f847cb9376afad292a513086dc0f49d` |
| `whitepaper/figures/growth-instrument.template.html` | 8088 | `92d926fc0000f950342365aca060a2842cb2ed78abecc2ed1da9e45735c80cf8` |
| `whitepaper/figures/observational-atlas-scene.js` | 20911 | `28bf9c3f9ab3d7a38fc87b541cba9f601311be0d590a45339381ebdb9c0d318c` |
| `whitepaper/figures/observational-atlas-viewer.js` | 13608 | `1f34a242c5f685431b6e9cb0baee917c186f2e81b57b55ea84c32c5cbd7b280b` |
| `whitepaper/figures/observational-atlas.template.html` | 10459 | `c404e78592c429eae925278ded3c63e572a84b54ff62f57a50df964b24675028` |
| `whitepaper/figures/same-note-player.html` | 42569 | `c2193d8d74bdcdf4bb38f0c5765f512a403a4cc6019fcad02f5c65a78efadeb2` |
| `whitepaper/figures/survey-atlas.js` | 18485 | `70bb47931d6f9488c1acb0c7cba962ceeda1e4a6d3391ee3e0374ef8cfdda361` |
| `whitepaper/figures/unstruck.js` | 8475 | `34e271871891b9ccee1bce28a2c3b630cf874cf73f24ed90a3df9f1e2f149081` |
| `whitepaper/figures/unstruck.template.html` | 12620 | `9322c68cf2dd0a49ca120e23526b30fba0125873a5074c9663c44d5ae0e29665` |
| **A bundled build of three.js and its licence, used only by the interactive pages.** | | |
| `whitepaper/figures/vendor/THREE-LICENSE.txt` | 1081 | `bfe119ea4fd413f5f7ca3fcd63adb0c4a073ed39daa2fe7d3e6b769e21272601` |
| `whitepaper/figures/vendor/three-cosmos.min.js` | 487494 | `cdf2ebbe1ae5e3ebfac09c931f5dc43e64a6f863a876a0277806c133f0cbe1cb` |
| **The rendered PDF. `whitepaper/mono-whitepaper.md` is its source and `whitepaper/render-pdf.py` renders it.** | | |
| `whitepaper/mono-whitepaper.pdf` | 7773438 | `564634a287102fae5eb3d5e6ed0511b6c8da868dea1145370e22f41d7481e0d0` |

## Files added

Besides the 190 PNG figures and the 2 `.base64` proofs: `LICENSE-TEXT`, `MANIFEST-HELD.tsv`, `THIRD-PARTY.json`, `check.sh`, `scripts/fetch_third_party.py`, and this file with `REDACTIONS.tsv`.
