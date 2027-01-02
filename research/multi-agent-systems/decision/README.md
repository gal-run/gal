# Combining independent objections to one act

This is a worked application of Governance G001 and Enforcement § 9 prepared after reading the prior work. It is outside the four study protocols. It concerns permission for one act on one fixed input. It makes no claim about the system cost of consensus or the quality of the observations.

One trusted decision owner supplies the reference decision, the scope of the act, the revision and the two required observers. The construction assumes truthful reports tied to each observer, act and revision. A change of input, required observers or decision requires a new revision. The host publishes the new revision under the same lock used to inspect the state. No worker may publish one. Authority is an assumption about the caller. This example has no authentication, remote service or effect.

Use two independent observations per act. A missing observation holds the act. An objection takes precedence over any number of favorable reports in that revision. A new revision starts with no reports. An old or future report cannot satisfy the new decision. Work outside the act uses its own state.

## Verification plan

- Check that swapping two reports or replaying one cannot change their combined evidence. Check that the requirement to have seen both observers matters and an objection survives an additional favorable report.
- Require the current revision and the owner’s permission in addition to the evidence. A replacement must invalidate old results. Enumerate missing, favorable and adverse evidence for both observers, both permission states, both report orders and old, current and future revisions. Compare each outcome with the independent Lean specification.
- Race the two observers and a replacement. Check the final evidence without assuming the winner. Reject altered versions accepting an old reply, losing an objection or admitting on one observation. Work in temporary copies.
- Preserve separate negative checks for the wrong act, a duplicate report and a refusal by the owner.

This is a local test of a consistent view of the evidence. No conclusion follows about a partitioned network, time before a revocation arrives, an action already in progress, billing or the truth of a report. An actual effect must use the current decision at its point of enforcement. A favorable observation in this example is no reusable authority.
