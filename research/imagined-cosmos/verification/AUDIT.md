# Third-party audit (before any install or run)

Founder rule, 2026-11-19: audit third-party tools and data before they are installed or run, and write the result into the PR.
This file is that record. It says what was verified, against what, and what was **not** verified. Exact pins are in
[`PINS.json`](./PINS.json); this file explains them.

**Scope of "audit" here.** For each item: provenance (the publisher's repository and release), licence, the pinned version, and
a published checksum or identity where the publisher gives one. Source code was **not** read line by line for large projects
(Lean, Mathlib, CAMB, CLASS, NumPy, SciPy); for the one tool that talks to the network on its own (the OpenTimestamps client)
the network targets are named. Where a publisher gives no checksum this file says so and the pin is trust-on-first-use with an
independent second download. A pin is a statement of what was run, not a certificate that the upstream is benign.

**Who staged what.** The seat held a stage of packages written 16:56–16:59 UTC on 21 Nov by the Codex human seat (H; its own
receipts are in the QUEUE lines COSMOS-TOOLCHAIN-READBACK and COSMOS-CAMB-AND-CI). Nothing from that stage was used on trust:
each file below was re-hashed here and compared with the publisher's value, and H's smoke-test outputs were not taken as
evidence of anything. H's receipts are cited only where they add an independent observation (the pre-existing DESI digests).

## Proof toolchain (runs on the GAL Cloud development VM, never on the seat)

| Item | Role | Source | Licence | Pinned | Verified against | Notes |
|---|---|---|---|---|---|---|
| Elan | toolchain manager | github.com/leanprover/elan | Apache-2.0 | v4.4.0, `elan-x86_64-unknown-linux-gnu.tar.gz`, sha256 `0e8250aa…32e2` | GitHub release asset digest (published 2026-11-18) | Not used to download Lean: the Lean toolchain is unpacked from the digest-checked archive and registered with `elan toolchain link`. |
| Lean 4 | prover, kernel | github.com/leanprover/lean4 | Apache-2.0 | v4.36.0, commit `611c117b…`, `lean-4.36.0-linux.tar.zst` sha256 `2b7ab1ed…a6eb` | GitHub release asset digest (published 2026-11-16) equals the sha256 recomputed from the bytes on the seat; tag ref equals the commit | 3.0 GiB unpacked (measured from the archive listing). |
| Lake | build tool, **`lake comparator`** | bundled with Lean 4.36.0 | Apache-2.0 | 5.0.0 | covered by the Lean digest | `leanprover/comparator` (Apache-2.0) is archived (last push 2026-10-14); its function is built into this Lake. Documented behaviour read from `src/lake/Lake/CLI/Help.lean` at the pinned tag: sandboxed in `bwrap`, `.olean` files of the project are never loaded into Lake's own process, exit 0 accepted / 1 rejected / 2 could not start. |
| Independent kernels | replay of the exported solution | bundled with Lean 4.36.0: `nanoda_bin`, `leanchecker-paranoid`, `lean4lean`, `con-leche`, `con-ron` | per upstream | the binaries in the digest-checked archive | covered by the Lean digest | Upstream source of each was **not** audited here. `lake comparator --paranoid` runs all of them besides Lean's own kernel; the config also names `nanoda`. |
| Mathlib | mathematics library | github.com/leanprover-community/mathlib4 | Apache-2.0 | tag v4.36.0 = commit `fc4f59e5…8cd842` | GitHub tag ref and the commit id GitHub embeds in the release archive (pax `comment=`) both equal this commit | The build cache (`lake exe cache get`) is an untrusted download: its `.olean` files are not compared with a publisher checksum; correctness does not rest on them because the kernels replay the full dependency closure of each judged theorem from the export. Method reference: see "MIT reference" below. |
| Mathlib dependencies | libraries | plausible, LeanSearchClient, import-graph, ProofWidgets4, aesop, quote4, batteries, lean4-cli | Apache-2.0 (lean4-cli: MIT) | the eight commits in `PINS.json`, read from Mathlib's `lake-manifest.json` at the pinned commit | manifest at the pinned commit | ProofWidgets4's lakefile runs `npm` when built from source (`npm clean-install`, `npm run build`); what the VM build actually fetched is recorded in the run evidence below. |
| Physlib | unit and tensor definitions | github.com/leanprover-community/physlib | Apache-2.0 | tag v4.36.0 (`7d983883c5`), pins Mathlib `fc4f59e577fe` = the same commit, Lean v4.36.0 | tag list, its `lean-toolchain`, its `lake-manifest.json` | **Evaluated, compatible, not added.** The stated theorems are dimensionless scalar identities; nothing in them is a Physlib definition. Adding it would put its whole build into the trusted base for no used definition. A later tensor-level statement can add it without moving Mathlib. |
| SciLean | numerics in Lean | github.com/lecopivo/SciLean | Apache-2.0 | latest tag v4.20.1; default branch `lean-toolchain` v4.28.0-rc1 | tag list, `lean-toolchain` | **Evaluated, not added.** No numerical requirement in the proof layer (every theorem is exact algebra or an exact derivative), and the newest toolchain it declares is eight minor versions behind the pinned Lean, so it cannot build against the pinned Mathlib. Numerics stay in NumPy/SciPy/CAMB/CLASS. |
| bubblewrap (`bwrap`) | the Comparator sandbox | Ubuntu 24.04 archive package `bubblewrap` | LGPL-2.0-or-later | the distro version installed on the VM (recorded in the run evidence) | apt's archive signature | Needs unprivileged user namespaces. On Ubuntu 24.04 that is restricted by AppArmor by default: the VM must permit it for the sandbox user (VM provisioning requirement, stated in the request to gal-cloud-finish). `--inadvisably-no-sandbox` is **never** used for a verdict. |

## Observation toolchain

| Item | Role | Source | Licence | Pinned | Verified against |
|---|---|---|---|---|---|
| Python environment | locked | PyPI | per package | 42 wheels, `python/requirements.lock` sha256 `7135be80…cbf0` (a `uv pip compile --generate-hashes` lock) | every wheel re-hashed and compared with **both** the lock's hashes and the digest PyPI publishes for that filename: 42 of 42 match |
| NumPy 2.5.5, SciPy 1.18.1 | numerics | PyPI | BSD-3-Clause (+ bundled permissive) | as locked | as above |
| CAMB 2.0.5 | Boltzmann code (second implementation) | PyPI wheel; github.com/cmbant/CAMB | LGPL-3.0 (PyPI: `LicenseRef-LGPLv3-arxiv`) | wheel sha256 `17ae2f94…85fe` | as above; GitHub reports no SPDX id (custom LGPL text) |
| Cobaya 3.6.2 | likelihood framework | PyPI | LGPL-3.0-or-later AND GFDL-1.3-or-later (docs) | as locked | as above |
| Py-BOBYQA 1.5.0 | derivative-free minimiser | PyPI | **GPL-3.0-or-later** | as locked | as above. Run as a separate tool; nothing of it is redistributed or linked into code committed here. |
| opentimestamps-client 0.8.0, opentimestamps 0.5.0, python-bitcoinlib 0.12.2 | OTS verification | PyPI | LGPL-3.0-or-later (python-bitcoinlib: PyPI licence field blank; upstream LGPL-3.0) | as locked | as above. It contacts only the calendar URLs recorded inside the proof (four, listed in `PINS.json`) and only to *upgrade a copy*; the committed proof file is never rewritten by the adapter. |
| CLASS v3.4.3 | Boltzmann code (patched) | github.com/lesgourg/class_public | **no licence file in the tree**; the README grants free use provided the CLASS papers are cited (GitHub reports no SPDX id) | tag v3.4.3 = commit `1542f2c9bf5b…`; patch sha256 `bfd81674…4bd8` | GitHub tag ref and the commit id embedded in the archive both equal the commit the repository already pinned (`1542f2c9bf5b`); the patch is byte-identical to `scripts/class-g-scale.patch` of PR #2519 | Built from source on the VM; nothing of CLASS is redistributed here (only the 40-line patch that #2519 already carries). |
| HyRec-2 (HyRec2020) | recombination | inside the CLASS tree, `external/HyRec2020` | not stated in the tree (README: Ali-Haimoud and Hirata, 2010–17, contributions by Lee, 2020) | as CLASS | as CLASS |
| Node 24 / TypeScript 5.9.3 | the existing TypeScript evals | node.js; npm | Apache-2.0 | `package-lock.json` integrity for typescript 5.9.3 and @types/node 20.19.37 | npm verifies the lockfile integrity on `npm ci` |

## Data

| Data | Source | Identity | Verified against |
|---|---|---|---|
| DESI DR2 BAO (13 numbers + covariance) | CobayaSampler/bao_data @ `bb0c1c9009dc…` | `bao/mean` `9ac154ab…0585`, `bao/cov` `252a1432…e509` | the digests the existing `prepare-dr2-exact-data.py` already pinned, **re-computed on the staged bytes** here; equal to H's receipt |
| Supernovae: Pantheon+, DES-SN5YR, DES-Dovekie, Union3 | CobayaSampler/sn_data @ `61d96434cafc…` (Dovekie: upstream release) | eight files, digests in `PINS.json` | same method |
| DESI DR2 chains / best fits | Zenodo doi:10.5281/zenodo.16644577 (CC BY 4.0) | recorded in `data/dr2-exact/desi-bestfits.json` | read as already committed by #2519 |
| Planck native likelihood data v1 | github.com/CobayaSampler/planck_native_data, release `v1` (tag object `abcbf96a…`), published 2021-05-21 | `CamSpec_NPIPE.zip` `1978dd0c…3e15` (85,421,478 B), `planck_2018_lowT.zip` `ca6310b7…9e6d` (5,523,441 B), `planck_sroll2_lowE.zip` `e1b1ea4d…8854` (841,272 B) | **No checksum is published by the release (the digest field of every asset is null).** Sizes match the release listing; the sha256 values are trust-on-first-use, recomputed on the staged bytes and re-computed on the VM from an independent download. A mismatch between the two is a rejection. The repository states no licence; the data are Planck Collaboration products. |
| Planck PR3 native lensing | Cobaya: `CobayaSampler/planck_supp_data_and_covmats`, release id resolved by Cobaya's own `last_version_supp_data_and_covmats` | recorded by the VM run | no published checksum expected; same two-download rule |
| Euclid pre-registration | this repository | note sha256 `b7445c3a…8523`; signed tag `prereg/euclid-dr1-v0` (object `d5c4eb07…`, target `fe1f59a99c95…`); signer `SHA256:LtojX+Jt3nvCeVrTEn0GUw3lRcwUDQMAcSu5fSwovkQ` | verified by the adapter against `prereg/allowed_signers`; **the signer's key is the research agent's; the founder has not confirmed the fingerprint (stated in the stamp itself)** |

## Method reference

<https://math.mit.edu/~drew/grh/> (Sutherland, MIT) documents a verification of a published Lean development: an axiom audit
(`#print axioms`), Mathlib `.olean` files compared byte for byte with the official cache, a pinned challenge export, several
independent kernels (nanoda, con-leche, lean4lean, `leanchecker`), and `lake comparator` plus an independent statement matcher.
This work reuses the **method** (axiom allow-list in every config; pinned challenge file; independent kernels; negative controls)
at the scale of eleven small theorems. The page's own mathematical claim was **not** evaluated here and nothing in this PR relies on it.
Two of its practical notes were taken: the kernels bundled with Lean can decline an export that uses a feature they lack (an
`error`, not a rejection: the adapter keeps those apart), and a bundled checker is only usable on modules built with the same Lean.

## Limits stated plainly

* Source-level review of Lean, Mathlib, CAMB, CLASS, Cobaya, NumPy and SciPy was not done; they are pinned and checksummed.
* The Planck native data have no publisher checksum.
* CLASS and HyRec carry no licence text in the pinned tree; they are used, not redistributed.
* The Mathlib build cache is trusted for speed and defended by replay, not verified byte for byte (the MIT page did the byte-for-byte comparison; it was not repeated here).
* The OpenTimestamps proof of the Euclid note had only pending calendar attestations when staged.
