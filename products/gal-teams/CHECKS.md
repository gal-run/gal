# How to check GAL Teams

Run `sh check.sh` from the source directory with Go 1.26.12, a C compiler
for the race detector and Lean 4.36.0. No package download is required.
The script checks formatting, runs Go vet, checks the three independent
Lean models, inspects theorem dependencies and passes their emitted cases
to `TestLean`. Running `go test ./...` alone skips the Lean comparison.

| Model | Guarantee and corresponding test |
|---|---|
| `Team.lean` | `independent`, `bound`, `closed`, `threshold_closed` and `pause_wait` determine free places for 1,152 snapshots. `unique` and `exclusive` motivate competing claims in `TestConcurrent`. `release_iff` supplies 16 combinations of scope, facts, lead and refusal. |
| `Division.lean` | `repeated` supplies four grouping cases. `noDouble` and `stop` constrain 384 admission cases. `exact` and `reverse` supply the common account target in 8,280 rows checked in both orders. The independent allocation bounds, reconciliation, `lastUnit` and `sufficient_necessary` describe the alternative of fixed shares. The library implements only the connected account. |
| `Wave.lean` | `refusal`, `empty`, `admitted` and `bounded` give counts and balances in 2,592 equal-price examples. The test represents a refused batch or zero slots by closing admission before attempting any claim. |

The 12,428 comparisons include deliberately saturated states. A missing
lead is represented by a zero handle and changed facts by a different
decision ID. Separate tests change the actual facts, choices and owners.
The proofs assume serialized claims, current evidence, whole units and
trusted host decisions. They cover the mathematical models. Go locking,
the exact task order, text validation, host authentication and external
effects are outside those proofs. The script accepts only the usual Lean
foundations `propext`, `Classical.choice` and `Quot.sound`.

`TestConcurrent` races 16 workers for one task, then for one unit.
`TestCompetingAnswers` races an answer with a refusal. The race detector
runs both repeatedly. Independent tests cover invalid registration, stale
claims and audiences, changed choices, refusal, failure, detached snapshots,
an exact fit, zero balance, the largest unit count and the command example.

Eight disposable copies deliberately change the threshold, retain a
waiting worker, omit a debit, allow duplicate task ownership, allow two
claims by one worker, resume a refused task, accept a superseded question
or reuse a consumed answer. Each selected test must fail at the expected
assertion. A compiler error or an unrelated failure fails the check.
