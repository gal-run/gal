# Contract for a risk decision that reaches enforcement

This contract states what a register, a release, an enforcement point and an attestor must do for a recorded risk
decision to govern what an agent can do, and for the register to learn what is being enforced. Definitions are
the ones checked in [formal/Chain.lean](formal/Chain.lean). The reference implementation is
[reference/chain.py](reference/chain.py).

## 1. Verdicts

Three verdicts, ordered by permissiveness: `refuse < hold < admit`. `hold` withholds the effect pending a person
or a later release. It is never an admit. Combining verdicts takes the least permissive one (`meet`), so a block
wins over an allow.

## 2. Decision record

A decision is `(scope, verdict, owner, review)` with optional named conditions:

| Field | Meaning | Missing or lapsed |
|---|---|---|
| `scope` | The actions it covers, as equalities over observed action fields (activity, data origin, route, account, destination). | Not optional. |
| `verdict` | `allow`, `conditional` or `block`; empty means unknown. | `hold` |
| `owner` | The person accountable for the decision. | `hold` |
| `review` | The time until which the decision stands. | `hold` at and after `review` |
| `conditions` | Closed list of named conditions the action must carry for an `allow` to admit. | `hold` when unmet |

An action covered by no decision is unknown and held. Free text cannot set any field. The register's
prose, such as observations, contract quotations and rationale, is evidence for a reviewer, not compiler input.

## 3. Release

A release is `(version, rules, signature, expires)` produced by the signed configuration process from the
register's decision export. A point uses a release only when the signature checks, `t < expires` and
`version` equals the version the register calls current. Otherwise it holds.

## 4. Host

A hook runs inside a host. The host has two defaults: one for a hook that errors, times out or answers
malformed, and one for a hook that is not eligible to run (disabled, untrusted, modified or removed). Neither
default may be `admit`. Where a host's documented behaviour admits on failure, or skips a hook that is not
eligible, the point is not an enforcement point for this contract. It still yields evidence when the attestor
watches it.

## 5. Attestation

An attestor independent of the hook reads the host's effective inventory: the host's own decision that the
hook will run (`eligible`), and the version of the release it loaded. File presence is recorded but never read
as activation. The register calls a point active at `t` only when an attestation within the last `T` reports
it eligible on the current version. Silence is drift.

## 6. Guarantees, theorems and assertions

| Guarantee | Theorem in `formal/Chain.lean` | Assertion in `reference/tests.py` | Negative control |
|---|---|---|---|
| P2a. An admit needs a covering decision, and every covering decision is complete, current and `allow` | `admit_needs_complete` | `P2a …` (all 768 time–action pairs; review instant; uncovered; unknown; no owner; block wins) | Lean: unknown admits, lapsed review stands, uncovered admitted. Python: unknown admits, uncovered admitted, join instead of meet. |
| P3. Tightening never adds an admit | `monotone_tightening` | `P3 …` (200 seeded tightenings; an appended allow detected as expansion; a lapsed block relaxes to hold) | Lean: extra decisions may admit; no tightening premise. Python: tightening check ignores appended allows. |
| P1. The gate admits only under a valid release whose rule admits | `gate_sound` | `P1/P2b …` (expiry instant, superseded, missing, unsigned, tampered) | Lean: signature ignored. Python: signature skipped. |
| P2b. No release or an invalid one never admits | `gate_fail_closed` | same | Lean: missing release admits. |
| Host. The effect is sound iff neither default admits | `host_fail_closed_iff`, `effect_sound` | `Host …` (all 9 default pairs) | Lean: skip default admits. |
| P4. Active is sound within `T` | `active_sound`, `enforced_or_reported` | `P4/P5/H3 …` | Lean: attestation not truthful. Python: window ignored. |
| P5. No silent disablement | `no_silent_disablement` | same | Lean and Python: register reads presence. |
| H3. Disablement visible after `T` | `disablement_visible_within_T` | same, boundary `d + T − 1` can be active | Lean: visible before the window ends. |
| Presence is not activation | `presence_unsound` | `Presence …`; `study/drift_codex.py` states S2 and S3 on a real host | none; this states a counterexample |
| Rollout | (instance of P1 and P4) | `Concurrent rollout …` | none |

The assumptions behind the theorems are the attestor's truthfulness (`truthful`), a host whose defaults are not
`admit`, and an observation of the action's fields that is correct. None of these is proved. The drift study
measures the first on one host. Observation fidelity for route and account is outside this study.

## 7. What is not claimed

A compiled rule is as correct as the reviewed decision it comes from. This contract does not interpret
contracts or terms. A hook is not an operating-system boundary. A process that never calls the host's tool
interface is outside every hook. `T` bounds how long a disabled point can go unreported, not how long it can
act: within `T` a point can run unenforced.
