# Delivery contract, version 1

## Trusted inputs

Both documents have schema `gal-delivery/1`. Use UTF-8 JSON objects of at
most 65,536 bytes each. The reader rejects duplicate and unknown keys,
case aliases, nulls, trailing data and invalid types. Labels start with a
lowercase ASCII letter and use up to 63 lowercase letters, digits and
hyphens. Revisions and generations are positive unsigned 64-bit integers.
Reserve the largest generation for exhaustion.

The [policy](examples/policy.json) names a project, owner, revision and
actions. Each action is `auto`, `review` or `off`. An absent action is off.
The observer and reviewer must never take policy, authority, trust
classification or a test verdict from the change being evaluated.

The [observation](examples/change.json) describes one effect. All strings
and integers are required. A missing Boolean is false. An unchecked
observation may omit the tree.

| Input | What the trusted observer must supply |
| --- | --- |
| project, target, change | Stable labels for the policy, destination and request. |
| generation | Monotonic destination generation. Consume it at most once. Never reuse it on restore. |
| base, head, tree | The expected destination commit, source commit and candidate tree. Full lowercase nonzero Git IDs of the same width, 40 or 64 hex characters. |
| evidence | Nonzero lowercase SHA-256 of a complete manifest. Include the target identity, test profile, results, owner restrictions and applicable build, release, artifact, retention, traffic and fallback details. |
| phase | Next phase established from durable predecessor receipts. |
| scope | `ordinary`, `protected` or `unknown`. Protected requires review even in automatic mode. Unknown blocks. |
| receipt | For this effect, `absent` only after a conclusive lookup, `unknown` on uncertainty, or `applied` after verification. |
| open | Current owner, stop controls, access, locks and competing work all permit consideration. |
| checked | Required predecessors, exact tests and action-specific conditions are independently verified. |
| capacity | Sufficient operating resources and any required fallback are available. |
| health | `pending`, `good` or `bad` from the relevant observation window. |

## Routing

Use the phase names `save`, `transfer`, `review`, `merge`, `build`,
`release`, `canary`, `promote`, `confirm` or `retire`. The observer owns
phase ordering. A phase of `review` means opening a review. A mode of
`review` means requiring an independent decision for the selected action.

For promote, confirm and retire, pending health blocks progress. Good
health keeps the phase. Bad health selects `rollback`, which has its own
policy and requires its own evidence and compatible fallback. Earlier
stages use their own prerequisites. Supply all fields, including receipt
and evidence, for the selected direction. A retired target must first
have drained its requests, settled its writes and passed the owner's
independent recovery checks. The library never dispatches retirement.

## Output and consumption

The proposal ID is the lowercase SHA-256 of the fixed version 1 Go JSON
encoding of policy, observation and selected action, in that order.
The encoding uses the declared field order and sorted action keys.
Whitespace and object input order do not affect it. Even an unrelated
policy edit invalidates the proposal. Reassess when changing library versions.

| Outcome | Receiver action |
| --- | --- |
| recorded | Use the verified receipt. Do not repeat the effect. |
| reconcile | Determine the previous result before retrying. |
| blocked | Resolve the reported reason or keep the action off. |
| review | Locate an authenticated approval for this proposal. |
| ready | Recheck at the destination. Retirement is eligibility only. |

The command exits 0 for a ready non-retirement proposal, 1 for other
valid results and 2 for invalid input or usage. An exit code cannot
authorize a write.

In Go, `Dispatch` asks the recipient for fresh state. For a review it
consults a separate trusted lookup. The recipient must validate the
proposal and the continued validity of that authority inside its own
conditional transaction. Serialize the comparison, effect, receipt and
advance together. Recheck controls and ownership there. Require a new
generation for any changed state, including a revoked approval. Without
a suitable commit boundary, use only `Assess`.

`ErrChanged` signals a mismatch before an effect. `ErrBlocked` prevents
dispatch. `ErrUncertain` requires destination readback. The library
does not retry. It provides no durable queue, remote authentication,
distributed transaction or production metrics.
