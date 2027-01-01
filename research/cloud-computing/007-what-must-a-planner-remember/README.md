# What must a planner remember?

Cloud Computing 007 · 0.7.0 · Draft for review

[Paper and supplement](retention.pdf) · [Text](paper.md) · [Experiments](supplement.md) · [Sources](references.bib) · [Original design](PROTOCOL.md) · [Follow-up design](ORDER.md)

A planner can compare partial assignments by the lesser of the available amount and the remaining demand bound for each resource. Keep actual charges and placements intact. The 40-request example in the article illustrates why sorting by name alone can be expensive.

## Evidence

- The [small grid](data/small-20270101.csv) has one row per ordered triple of menus and capacity triple. The menu number is the three zero-based indices from the protocol, written as digits in base six. The room number encodes three base-four amounts. Earlier digits belong to earlier requests or resources. The [Lean reference](Oracle.lean) computes each optimum by direct recursion. [measure.go](measure.go) independently tries both dynamic programs and verifies original debits.
- The [larger comparison](data/scale-20270101.csv) gives the known maximum even when a calculation stopped. The status identifies a complete answer or the exceeded limit. The [order checks](order_test.go) reuse the original search unchanged. The [order table](data/order-20270101.csv) reports a bound and actual work **per budget**. The states column is the number reserved in addition to the fixed budget. Zero bounds with an unchecked order mean that no certificate was issued. A missing answer is encoded as −1.
- The paired answer is attained by taking one eligible request per available host up to the common limit. Either site can hold the entire flexible case. Taking every power of two attains the capacity exactly. Adding the competing all-capacity request cannot improve it. In the work control we can choose one of four sites per request and put 32 at each.

| Checked result and assumption | Comparison |
|---|---|
| [Residual.lean](Residual.lean) · optionLe, upper, fits, indistinguishable, optimum, successor. Common suffix options and a feasible representative for each key. | Compare both counts to every oracle row. Require no increase in peak retained records or attempted extensions. Check original debits and named indices. |
| saturate, accumulate, machine, tooSmall. Bounded supply and exact signed input domain. | Understate future demand by one in a disposable copy. Require disagreement on case 19,21. The Go product separately needs maximum-integer tests. |
| paired. One available place per host and one common debit per selected request. | Both orders, six shared budgets and 256 permutations. |
| [Order.lean](Order.lean) · unchanged, range, recover, appendBound, appendUnique. Each named request occurs exactly once. | Check the permutation, observed width and attempts for every certified order. Reducing the bound must contradict a small input. |
| forRooms, productCheck, conservative. The full width estimate is checked before multiplication and all budgets share a work allowance. | Forecast with 1 and 16 states, exercise actual width and work refusals. This checks the forecast arithmetic. Multiple distinct budgets are a separate product test. |

## Reproduce locally

Use Lean 4.36.0, Go 1.26.12, a POSIX shell and standard Unix tools. Run `sh check.sh` in this directory. It rebuilds the evidence offline and compares it with the dated files. The two final error controls require specific failures in temporary copies. No cloud service or product module is involved.

To reproduce the reading copy, use the [shared GAL layout](../../agent-configuration/papers/full.py), the adjacent filter and mark, Python 3.12.3, Pandoc 3.15 and Tectonic 0.17.0 with a populated cache.

```sh
set -eu
out=$(mktemp -d)
python3 -IBS typeset.py > "$out/retention.tex"
(cd "$out" && SOURCE_DATE_EPOCH=1798761600 tectonic -X compile --only-cached --untrusted retention.tex)
cmp retention.pdf "$out/retention.pdf"
```

Codex assisted with the proofs, experiments, text and typesetting. The [code](../LICENSE) uses Apache-2.0. [Text and data](../LICENSE-TEXT) use CC BY 4.0. The article is a local draft pending author approval.
