# 004 · One decision, many workers

[Protocol](PROTOCOL.md) · [Specification](Division.lean) · [Reference code](division.py) · [Enumeration](study.py) · [Results](results.json) · [Worked example](trace.md)

One person deals with one lead. The lead can prepare the work, consolidate matching
questions, carry the answers and report checked results. Any free worker can claim an
eligible task. These two arrangements can coexist. An indivisible shared claim keeps a
common account even when workers choose the tasks. A team without communication has to
divide its rights in advance. Neither arrangement grants permission.

## Reproduce the comparisons

Run 'sh check.sh' here with Lean 4.36.0 and Python 3.12 from the full archive.
The test compares counters against the Lean output, checks the schedule and refuses
three mutations in disposable copies. The 7,776 conversations, 8,280 resource cases
and ten worked observations are separate sets. The worked example came later. No
wall clock time, service, answer quality, cost or human attention was measured.

| Result in the article | Checked statement | Comparison with the reference program |
|---|---|---|
| § 4 and Table 3 | Division.repeated | All four identity and grouping pairs, five policies on every five-page sequence, equal permitted tasks. Merging different facts must fail. |
| § 13 and Table 4 | Division.exact, reverse, reconcile | Alternating lead, both worker orders and surrendered units against the pooled maximum in every case. |
| §§ 13–14 | Division.bounded, shortfall, sharp, balance | Fixed shares against the independent specification, worst loss at each split, best worst loss. The choice of tasks is counted separately. |
| § 13, last unit | Division.sufficient_necessary, lastUnit, noDouble | Two full copies of a one-unit allowance would overspend. Eight callers compete for one unit, and separately for one task. The model assumes one atomic change. |
| § 15 | Division.stop and permits | 384 snapshots and direct assertions about a lower limit, revision, missing balance, stop and refusal. The comparison must fail when an empty balance allows a claim or a charge is dropped. |

Only the standard Lean principles propext, Classical.choice and Quot.sound occur in the reports.
The theorems concern arithmetic, exact equality and the given classifications. A lock,
a source of permission, a stored answer, the clock and a result checker are separate
obligations. There is no proof of reliable storage or network coordination. A task end
releases the worker in the model. It cannot certify the result. A lost grant must be
reconciled before reissue. An unavailable host cannot promise an immediate stop.

## How far the comparison goes

The lead and the unified arrangement share the same method of matching requests by
design. The peer comparison uses both requests to select a reporter. Answers for a
repeated request are scripted to agree. Access to this information is free in the
calculation. For the resource experiment all available checks have unit cost. A
worker owns a distinct set of checks for the interval, and the connected book
grants them one by one. An order test changes priority, not capacity. There are no
retries or additional arrivals in that calculation. No result sets a default worker
limit, number of open questions or a trigger for adding capacity.

The [example](replay.py) uses the decision identities from Study 002, the refusal
rule from Study 003, the original batch selector and the new book. It applies fresh
limits only between snapshots. Known receipts and test scopes are supplied. The
host must validate such inputs before a real use. A scripted answer is no authority.
