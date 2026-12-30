# Reproduce study 001

The draft uses the GAL tree at `f95d9d647da8f8df020d62f6d0cd6a5596f07c70` plus this folder. Run the commands here. The original protocol was recorded locally before these measurements. It was never externally registered. Prior outcomes in 010, H002 and the RAILS pilot were known.

## Check the observations

Use Python 3.12.3, SQLite, Git 2.43.0, Lean 4.36.0 and [reviewdog 0.21.3](https://github.com/reviewdog/reviewdog/releases/tag/v0.21.3). The official Linux x86-64 archive used here has SHA-256 `7029c2faf54e1237454cae8f1adf876c965b3d13d054f1a392206459091af4a1`. The local reporter needs no GitHub access. Run in a clean, isolated workspace with no credentials. The fixture starts only the two temporary authored programs and the named local tools. No inputs from a pull request are executed.

```sh
grep '  PROTOCOL.md$' data/registered-20261230.txt | sha256sum -c -
python3 -I recount.py --check
python3 -I observe.py > /tmp/gal-observation-rerun.json
diff -u data/observations-20261230.json /tmp/gal-observation-rerun.json
lean +leanprover/lean4:v4.36.0 -DwarningAsError=true formal/Evidence.lean
python3 -I check.py
```

The JSON fixtures include the patch, its inputs' identifiers, observed row counts and the visible output for each filter. The history uses fixed test identities and times. A second run can be kept under a new date. The negative control `python3 -I check.py --omit-caller` must exit unsuccessfully with “a caller-only repair reused the stale answer”. Removing the caller reproduces the collision.

## Check the interpretation

| Statements in the Lean file | Observable test and limits |
|---|---|
| possible_iff, opposite, refinement | The Git patches are identical, the effects differ and both possible forced predictions miss one case each. A caller-aware rule has no error here. Existence on all cases assumes definite labels and says nothing about efficient computation. |
| silence | The local reporter shows the same empty output for an excluded finding as for no finding. The tests retain exact marker sets for all four modes. |
| paired | Apply the gain and loss identity to each record table. The tests check the off-diagonal counts independently of the net changes. |
| changed_caller, unchanged, revoked | The repaired caller changes observed writes. A historical subject is still a match. Changed caller, changed rule and withdrawn approval fail a local comparison. |
| never_relax, replay | Test both possible suggestions against a refusal and compare a duplicate trial with two distinct trials. These are model tests. No remote locking or exactly-once delivery guarantee follows. |

The proofs use only standard Lean axioms as listed by the source. Revision identifiers stand for the selected inputs. They cannot prove selection completeness, independence of trials or the correctness of an external judge. Concurrency between a final check and a remote write remains untested.

## Data decisions and typesetting

The recount uses the blank and rule conditions of the two 010 issue files with their assigned keys. The H002 panel is the first `transfer-live` record set. We prefer the full-coverage fixed probe policy, the two-report choice in the protocol. We also display the other two full-coverage fixed alternatives to isolate offsets in the net result. All use the earlier study's release fallback and audit. No trained policy selection is rerun. The profiles have different tasks and are never averaged together.

The paper uses GAL's shared layout, Pandoc 3.15 and Tectonic 0.17.0 with the corresponding cached TeX bundle. The command emits TeX on standard output. Compile in a separate temporary directory with `tectonic -X compile --untrusted --only-cached evaluations.tex`. Its PDF is the review copy. Recheck page and source links after changing the text. The bibliographic keys in references.bib give the linked technical sources. Prior papers are cited by their study codes.

```sh
python3 -I typeset.py > evaluations.tex
tectonic -X compile --untrusted --only-cached evaluations.tex
```
