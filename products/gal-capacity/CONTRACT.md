# Contract version 1

The Go entry point is `capacity.Evaluate(raw []byte, ref capacity.Reference) capacity.Reply`. The executable reads one UTF-8 JSON document from standard input and requires `--epoch`, `--revision` and `--at`. Supply them from the reference snapshot or its current owner. Passing values copied from an old document can replay history but cannot verify its freshness.

## Inputs

The [example](examples/shared.json) is a complete document. Use a single clock and integer units. Identifiers are 1 to 96 ASCII characters, beginning with a letter or digit and continuing with letters, digits or `._:/-`. Quantities and ticks are integers between 0 and 9,223,372,036,854,775,807 inclusive. Duplicate object keys and booleans used as numbers are invalid.

| Field | Meaning and obligation |
|---|---|
| `schema` | Exactly `gal-capacity/1`. |
| `epoch`, `revision` | Identity of the authority's incarnation and a non-reused sequence number for the whole decision. Advance on any change affecting readiness, eligibility, supply, charges or protection. |
| `observed`, `expires` | The caller's tick must be at or after observation and strictly before expiry. If readings cannot refer to one consistent interval, withhold coverage. |
| `return_by`, `covered_until` | Require expiry at or before the latest guaranteed return, with protection through that return. A missing or unenforceable bound requires incomplete coverage. No timestamp returns a resource. |
| `complete` | Boolean. True asserts that all compatible options, constraints, possible states and obligations in scope are covered and reconciled. The package cannot prove this assertion. |
| `capacity` | Map each independent constraint to its budget before charges. Use distinct names for different physical resources, even in the same class. Share one name for a common bottleneck. A parent and a guest must not create two copies of one budget. |
| `protected` | Nonempty map of possible state names to dense vectors. Include every axis explicitly. Each amount covers other protected demand for the whole horizon. Exclude the outstanding claims listed separately. |
| `claims` | Map of currently charged request incarnations to sparse nonzero cost vectors. Include pending, uncertain, draining and unconfirmed work exactly once. Keep each charge until authoritative evidence of its return. |
| `requests` | Ready identities distinct from claims. Each maps placement names to sparse nonzero cost vectors over known axes. A missing axis in a cost means zero. An empty menu means eligibility was checked and no option exists. Unknown eligibility requires incomplete coverage. |

A placement bundles all resources necessary to start a job. Costs are nonnegative and additive. Every option must have a stable meaning across all supplied states. An extra binary axis can encode a particular conflict. Hidden interactions, unknown return delays and truncated alternatives invalidate an exact interpretation. A known idle machine alone cannot supply any of these facts.

## Results

Every reply carries the schema, version, `binding=false` and a status. Only exit 0 supplies a result. Treat absent output, an unexpected version or status, process failure, or a broken pipe as no result.

| Status | Exit | Meaning |
|---|---:|---|
| `exact` | 0 | Exact for this finite input. A zero count can be a complete answer. |
| `invalid` | 2 | Input cannot be interpreted. Check the format, names, amounts and identity reuse. Invalid CLI arguments can produce usage text on stderr. |
| `unknown` | 3 | Required evidence is missing, stale, contradictory, or outside a search limit. No proposal is returned. |

The result echoes the observed decision identity, caller tick, expiry and return bounds and a SHA-256 digest of the original bytes. The digest identifies those bytes and provides no authentication. `ready` counts distinct submitted requests. `minimum` is the least remaining amount for each constraint after all charges. `fixed` is a maximum common plan. `states` gives the per-state solutions as alternatives. Each plan contains a count, a request-to-option map and all debit totals. `adaptive` and `possible` are the smallest and largest per-state counts. Per-state plans must never be combined. None is a reservation.

The objective is maximum cardinality. There is no fairness, priority, latency, utilization or completion objective. The search begins in name order. If the bounds in study 007 cannot certify that order, the search may bring together requests that touch the same set of resources. This is allowed only when the new order fits the calculated bounds for all budgets. Each request keeps its own name and options. Ties are deterministic for a particular build and document. Do not depend on a particular optimal witness across versions.

Two prefixes can share one comparison key when every remaining placement would see the same usable amounts. Each key records the lesser of what remains and the sum of the remaining requests' maximum costs per resource. The winning plan keeps its original debits. Dropping a distinction in the search never releases a resource.

## Bounds

The input limit is 1,048,576 bytes. At most 32 axes, 16 states, 4,096 outstanding claims, 128 requests and 16 alternatives per request are accepted. At most 16,384 distinct comparison keys survive in a search layer. Up to 250,000 candidate extensions are evaluated across the whole comparison, reusing equal budgets. These limits exclude decoding, calculating the bounds, passing over a request, hashing and validating placements. They give no response-time guarantee.

After a positive calculation the incumbent allocation authority must validate the work again and atomically protect the entire debit or keep the proposal unbound. Changed revisions, timeouts and unobserved returns require reconciliation. This executable has no commit, dispatch or return operation.
