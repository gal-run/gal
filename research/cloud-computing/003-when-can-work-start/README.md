# When could waiting work have started?

[Paper 0.3.0](windows.pdf) · [Text](paper.md) · [Protocol](PROTOCOL.md) · [Sources](references.bib) · [Summary](data/summary-20270101.json)

The unit can be one complete place for a particular calculation, or one unit of physical time. Decide which question a counter answers before adding it to another counter. The result is an inclusive interval for the number of marked ticks reaching a threshold.

## Reproduce

Run `sh check.sh` in this directory using Lean 4.36.0, Python 3.12.3, a POSIX shell and GNU core utilities. No downloads, cloud access, external Python packages or in-tree build products are needed. The check verifies the protocol digest, rebuilds the Lean model and [oracle](Oracle.lean), compares the results against every matrix in the design and checks the three data files byte for byte. To generate independent copies in a fresh directory, use the following commands.

```sh
set -eu
out=$(mktemp -d)
lean -j 1 -DwarningAsError=true -o "$out/Windows.olean" Windows.lean
LEAN_PATH="$out" lean -j 1 -DwarningAsError=true --run Oracle.lean > "$out/expected.csv"
python3 -IBS experiment.py "$out/expected.csv" "$out/generated"
diff -r data "$out/generated"
```

The design is locally recorded with no independent timestamp. [Cases](data/cases-20270101.csv) encode one source as cap.low.high and separate sources with a slash. Each row reports the selected count, endpoints and the effect of merging sources. [Split cases](data/split-20270101.csv) use exact totals a1,b1 then a2,b2 for the two sources in each half. Point means equal endpoints. Zero, positive and unresolved classify existence of a hit. An empty selection contributes a point at zero.

## Verification map

[Windows.lean](Windows.lean) describes arbitrary rows on two blocks of ticks. [experiment.py](experiment.py) checks [bounds.py](bounds.py) against the Lean specification and a separate direct enumeration. [Independent regressions](test_bounds.py) remain separate from the generated reference.

| Theorem | Mathematical premise | Concrete checks |
|---|---|---|
| `necessary`, `pooled` | Each row is capped at every tick and never exceeds its total | `raw` enumerates the original caps. `entry` requires containment by the pooled interval. `test_parallel_cap` rejects reuse of one source. |
| `construct`, `threshold` | Nonnegative integer entries, bounds inside n times capacity, unrestricted order, disjoint sources | `check_witness` verifies every entry, length, total and endpoint for both matrices. `test_invalid` and `test_repeated_provider` check concrete refusals. |
| `maximum` | Search through every selected count from zero to m | `Oracle.lean` uses this linear search. `entry` compares both endpoints to binary search and direct counts. `test_large_integers` checks precision. |
| `complement`, `dualMass` | Integer threshold inside total capacity and valid rows | `test_equality`, `test_noisy_totals` and all lower witnesses check equality, uncertainty and missed ticks. |
| Block decomposition in the paper | No additional restriction across the split | `halves` compares all specified half summaries. `test_refinement` checks contrasting splits. This corollary is argued on paper. |

The supporting equalities for prefix sums and balanced rows are dependencies of the checked results. Axiom reports are limited to propositional extensionality, quotient soundness and classical choice. The oracle is an executable specification. Its serialization, matrix permutations, the Python implementation, actual telemetry and system behavior are outside the formal proof. The independent tests require separate mutations of the per-source cap and the integer complement boundary to fail at the named assertions. Empty evidence stays unknown. The caller must verify time alignment, physical identities and the interpretation of each unit.

## Rebuild the article

The typesetter uses the common GAL layout and mark, with Pandoc 3.15 and Tectonic 0.17.0 and its existing font and package cache. Run in the original layout from this directory.

```sh
set -eu
out=$(mktemp -d)
python3 -IBS typeset.py > "$out/windows.tex"
(cd "$out" && SOURCE_DATE_EPOCH=1798761600 tectonic -X compile --only-cached --untrusted windows.tex)
cmp "$out/windows.pdf" windows.pdf
```

The first figure uses the two computed witnesses. The second reads the dated comparison. PDF bytes may depend on the rendering environment. All tests of the model are independent of rendering.

Draft for author review, 1 January 2027. GAL Runtime. AI assistance in research, writing, code, proofs and typesetting. [Apache-2.0](../LICENSE) covers code. [CC BY 4.0](../LICENSE-TEXT) covers prose, figures and data.
