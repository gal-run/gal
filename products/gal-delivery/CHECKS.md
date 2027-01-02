# What the tests establish

[Software Delivery 011](../../research/software-delivery/011-delivery-decisions/)
establishes the result before implementation. The research revision is
`058f8721ba78f6f1d958767c5fd74c1df8a9acd9`. The standalone implementation
and tests first passed at `d500454a8fe970dbc642dea975375be8b72e816d`.

From the source kit run `sh check.sh`. In the full repository also run
`sh check.sh ../../research/software-delivery/011-delivery-decisions`
with Lean 4.36.0 to derive the expected rows again. Both commands run the
Go race detector and deliberately change one rule at a time in temporary
copies. A fault passes its check only when the intended assertion fails.

| Independent result | Implementation | Concrete checks |
| --- | --- | --- |
| readyIff, reviewCannotEnable, protectedReview | delivery.go, validate and assess | TestLean compares every mode, receipt, eligibility, protection and approval combination with testdata/decisions.txt. TestStops varies individual conditions. TestReview checks missing, stale and matching decisions. |
| noRetry | assess and Dispatch | TestLostReply commits once, drops the response, reads the receipt and checks that uncertainty prevents another call. |
| reverseIff, pendingStops | route | TestRoutes covers every stage and health value and checks missing rollback permission. |
| eligibilityOnly | Dispatch | TestRetirement demands zero writer calls even with favorable health. |
| changed | Assess, Dispatch and the recipient | TestBinding changes each part of the proposal. TestChanges moves state before and during review. |
| oneWinner | CompareAndApply contract | TestConcurrent synchronizes the observations of competing workers and counts successful effects inside one locked receiver. |
| Input assumptions | input.go and cmd/gal-delivery | TestBoundary, TestDocuments and TestCommand check bounds, ambiguous keys, invalid inputs, a stable example ID and exit codes. |

The proofs cover the abstract conditions and an atomic generation change.
They assume authentic and complete observations. The Go tests exercise a
specific in-memory receiver. They cannot establish atomicity, correctness
or availability of any external provider. The command performs no writes.
