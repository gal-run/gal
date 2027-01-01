<img src="../../../logo/logo.svg" alt="GAL" width="56">

# When can a cloud lend capacity safely?

Cloud Computing Research · Study 002 · Draft 0.2.0 · 1 January 2027

[Whitepaper](lending.pdf) · [Article](paper.md) · [Evidence and references](supplement.md) · [Bibliography](references.bib) · [Protocol](PROTOCOL.md) · [Domain](../README.md)

How much spare capacity can an owner lend until it can get the resource back? If demand is at most P, is now x and can rise by at most g per tick, the largest constant loan on capacity C through tick H is **C − min(P, x + gH)**. The legal demand that rises as fast as possible proves that one more unit can fail. The clock starts at the reading used in the decision and includes the delay to verified return.

In a constructed pair of 24-unit machines, shortening the horizon from two ticks to one changes the count of states permitting both forty borrowers and 95% busy at admission from zero to 28 of 81. A tick has no assumed duration. The count gives no observed frequency, operating limit, throughput claim or evidence of 90% useful reservation efficiency.

## Evidence

- The [protocol](PROTOCOL.md) was committed locally before the study code and results. Its SHA-256 is `fdcf56db6f95bf1162ce8467a186a11d1882cddfe3bb6b8d91c8b5ada0abd765`. The example was deliberately chosen. The proof covering every positive horizon came after the enumeration. There was no external registration.
- [Peak cases](data/peaks-20270101.csv) record one admissible path per starting level, horizon and reachable peak for each of four policies. Excess and missed opportunity are positive differences in loan units from the decision with hindsight. The counts give each attainable peak equal weight within a starting case.
- [Paired placements](data/pairs-20270101.csv) cover every ordered pair at the four specified horizons for eligibility on A alone or on both A and B. Busy includes owner demand on both machines. Each job consumes one unit and starts at once.
- [Summary](data/results-20270101.json) contains policy comparisons, the boundary case, joint counts and separate useful reservation examples. The paper's maps read the paired placements. [The field design](supplement.md#how-to-test-a-real-workload) is a proposal.

## Reproduce

Use the standard libraries of Lean 4.36.0 and Python 3.12.3, a POSIX shell and GNU coreutils on Linux. The checks use local files. From this directory run `sh check.sh`. In a full GAL checkout one can also run `make check-study STUDY=002-when-can-a-cloud-lend` from the repository root.

The [check](check.sh) verifies the protocol digest, compiles [the specification](Lending.lean), checks the axiom report and all 648 decisions, compares every dated data file byte for byte, then runs the [regressions](test_lending.py). Two isolated mutations must fail for the expected reasons. To regenerate the data separately, use a new directory.

```sh
set -eu
out=$(mktemp -d)
lean -DwarningAsError=true Lending.lean > "$out/proof.log"
mkdir "$out/fresh"
python3 -IB experiment.py "$out/proof.log" --output "$out/fresh"
for f in data/*; do cmp "$f" "$out/fresh/$(basename "$f")"; done
```

## What each test checks

The proof uses nonnegative integers, constant capacity, a known initial demand at most the protected maximum, a maximum at most capacity, a bound on every upward step and a fixed loan through the end tick. Only Lean's standard `propext`, `Classical.choice` and `Quot.sound` occur in the axiom reports. The [Python implementation](experiment.py) is checked by comparison with the specification. Its interpreter and the field measurement process remain outside the proof.

| Lean result | Assumption or prediction checked | Python assertion |
|---|---|---|
| `reaches`, `bounded`, `exactLimit`, `oneExtra` | One path reaches the owner bound. Every legal path fits the largest loan. A larger loan can fail. | `test_paths_without_pruning` enumerates all continuations on a smaller grid. `test_accounting` checks all dated peak cases. |
| `delay`, `constant`, `atPeak` | A longer horizon cannot increase the loan. Zero growth and peak demand fix the reserve. | `test_delayed_return`, `test_limits` |
| `debit`, `onePlace` | Prior claims share a horizon and fit. Only one contender can take the last place. | `test_last_place` checks both orders, the stale double grant and an excessive prior claim. No concurrent runtime is tested. |
| `slack`, `target`, `twoHosts`, `boundary` | The sample is fresh, sufficient eligible work starts immediately and units are comparable. | `test_eligibility` checks 46 and 44 busy units. Lean searches loan sizes independently for every paired case. |
| `cannotPool`, `jointRegion` | Unit jobs run only in eligible places. In the two-provider model both goals hold exactly at H = 1 and x + y ≤ 6 for positive H. | `test_joint_region`, `test_accounting` |
| `noOffset` | Useful time for each disjoint claim is capped separately. | `test_credit` checks the exact 90% boundary, an equal sum that fails, missing data and zero denominator. |

`test_missing_and_invalid` also checks the input contract before the mathematical premises apply. A missing observation produces an unknown result. Invalid units or impossible orderings are refused.

## Rebuild the PDF

The [typesetter](typeset.py) uses the shared [GAL layout](../../agent-configuration/papers/full.py), Pandoc 3.15 and Tectonic 0.17.0 with a populated local cache. Set `PANDOC` to the Pandoc executable if needed. Keep the directory structure in the archive.

```sh
set -eu
out=$(mktemp -d)
python3 -IB typeset.py > "$out/lending.tex"
(cd "$out" && SOURCE_DATE_EPOCH=1798761600 tectonic -X compile --untrusted --only-cached lending.tex)
cmp lending.pdf "$out/lending.pdf"
```

Exact PDF bytes can depend on the fonts, TeX cache and platform. The data checks are independent of typesetting.

## Status and license

Prepared for author review with AI assistance in research, writing, proofs, programming and typesetting. The study uses constructed examples. It includes no deployment-specific records or controller.

GAL Runtime. Code is under [Apache-2.0](../LICENSE). Text, figures and data are under [CC BY 4.0](../LICENSE-TEXT).
