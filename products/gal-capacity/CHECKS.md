# How to check the calculation

The independent specification is GAL Cloud Computing 005, *A promise before the next observation*, paper revision `1db2c1619942982e9b1330c4eebd0f49a8426f84`. Study 006, *What runs the scheduler?*, revision `9f8e586013d988a5f961b96cfc6bc1a7ce7ce9d3`, sets the language comparison. The first Go implementation is `0d8431bbf15d3877617e326e5dfdc3fb1a6f38ec`. These local development pins are subject to review.

Run `sh check.sh` to build the CLI, exercise the Go package and CLI, and require seven deliberate faults to fail in disposable copies. To include the independent reference from the complete GAL checkout, first reproduce study 005, then use these commands from this directory.

```sh
export CAPACITY_ORACLE=../../research/cloud-computing/005-which-requests-fit/data/cases-20270101.csv
sh check.sh "$CAPACITY_ORACLE"
CGO_ENABLED=1 GOTOOLCHAIN=local GOPROXY=off go test -race -count=1 ./...
go test -run '^$' -bench '^BenchmarkPlanner$' -benchmem -benchtime=5x -count=5 .
```

The external data check and CLI test report a skip when their inputs are absent. Standalone source tests cannot by themselves qualify a release. The race detector also requires a compatible host C toolchain. The runtime uses only the Go standard library.

| Claim and assumptions | Go checks |
|---|---|
| Study 005 §§ 1–2. One named physical axis per constraint. Disjoint outstanding charges and protection over the entire horizon. `debit`, `retained`, `earlyReturn`. | `input.go` lines 1–153 decode exact keys, numbers, completeness, revision and clock. Lines 154–255 subtract every charge before making offers. `TestInterval`, `TestPending`, `TestCoverage`, `TestBoundary`, `TestDuplicate`, `TestMalformed` check missing, invalid, overflowing and stale inputs. |
| §§ 2–3. One invariant menu, attained coordinate minima. `allStates`, `order`, `leastWorld`, `gap`. | `capacity.go` lines 177–221 solve the minimum and each state. `TestOppositeSites`, `TestMixed` and `TestStudy` check all three counts. The last test uses all 1,134 cases and independently adds the selected original costs. |
| § 4. Nonnegative additive costs and a common suffix of requests. `maximumSpec`, `extension`, `prune`. | `capacity.go` lines 66–176 retain a best plan at each total and recheck the witness. The planner keeps the previous layer immutable and stores zero-padded keys of width 4, 8, 16 or 32. `TestAxes`, `TestRetainLarger`, `TestSearchStops`, `TestGenerated` and `TestShapes` cover width boundaries, limits, 160 seeded exhaustive comparisons and the four larger workloads. |
| §§ 5–6. A strictly increasing decision revision, unique names, a single authority and verified return. `serial`, `lastPlace`, `rejectStale`, `retained`. | `authority_test.go` is a test-only owner. `TestConcurrent` runs 40 two-reader races. `TestReceipt` checks a replay, reuse of a prior generation, a lost reply, an identity conflict and an early or misdirected return. The fixture uses one mutex and has no persistence. |
| Study 006 §§ 3–4. A bounded standalone executable that cannot bind a resource. | `capacity.go` lines 1–65 and `cmd/gal-capacity/main.go` lines 1–47 expose the reference, response and process exit status. `TestBinary` exercises the actual binary. `TestRepeat` checks deterministic witnesses. |

A negative test substitutes maxima, drops the better equal-cost witness, ignores claims, accepts duplicate keys, ignores the caller's revision, accepts an old version or credits an unconfirmed return. The check requires the intended test and failure message. These checks do not formally verify the Go compiler, all possible inputs, any operating inventory, production concurrency, a real service deadline or the behavior of another authority.
