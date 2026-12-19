# Verification record — Imagined Cosmos (modelled on the Alpöge GRH verification page)

Head: successor branch `cosmos-refreeze-cc-20261124` (draft private record enterprise#3407).
Checks run on GAL Cloud guest gal-cosmos-dev (separate machine from the authoring seat),
Lean 4.36.0 / Mathlib v4.36.0, toolchain binaries unmodified.

| Check | Result | Detail |
|---|---|---|
| All project modules compile (`lake build`) | pass | zero errors at successor head; Mathlib from the official cache (9,117 files) |
| `#print axioms` for the 35 headline theorems | pass | `propext`, `Classical.choice`, `Quot.sound` only (guest /tmp/audit.log) |
| Comparator per claim (statement matching + axiom whitelist + Lean kernel + nanoda) | pass | 59 claims judged in the unified run; `--paranoid` (all bundled kernels) for the two ALL-PARANOID claims |
| `leanchecker` kernel replay, module by module | pass | Solution, SolutionCC, SolutionNu, SolutionA1, SolutionSeq, SolutionUni, SolutionEinstein, SolutionObs — each rc=0 (guest /tmp/check-leanchecker.log) |
| Inert export, independent kernels | partial | Export sha256 e371268fdc06e4e0368d01d22f174082a93b8aa472d0df13991f87d667180a52 (1.3 GB, lean4export 3.1.0). The bundled con-leche/con-ron/nanoda CLIs reject this export format version (they accept Comparator's internal export, exercised via `--paranoid`); standalone inert-export replay with those CLIs is outstanding |
| `lean4lean` on compiled modules | not run | bundled lean4lean reports "incompatible header" on the 4.36 module-system oleans (tooling gap, recorded) |
| Sandboxed rebuild reproduces the build byte for byte | pass (modulo path) | clean-archive rebuild in /tmp/sandbox-verify: 7/10 compared oleans byte-identical; Solution/SolutionNu/SolutionUni differ in exactly 18 bytes — the embedded source path (`/home/ubuntu/cosmos/...` vs `/tmp/sandbox-verify/...`), same size, same content. A full-environment leanexport byte-compare was attempted and abandoned as impractical (still serializing past 1.6 GB); Comparator's dependency export is the pruned artifact and is byte-stable through its own runs |
| Statement identity by a second implementation | partial | Comparator's statement matching is the only implementation run; con-leche/con-ron `--compare` blocked by the same export-format gap |
| Provenance | pass | every verdict binds full adapter + Lean-source SHA-256; changing any source marks prior verdicts stale (exercised live) |
| Negative controls | pass | sign-flip, historical wₐ sign, sorry, smuggled axiom, definition swap — each rejected for the intended reason, paired controls accepted |

Caveat (as on the GRH page): a passing check shows the formal statements, as written in Lean
against Mathlib's definitions, follow from the three standard axioms according to the kernels
used. It relies on those kernels and on Mathlib's definitions being what they are intended to be.
