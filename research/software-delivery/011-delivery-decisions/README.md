# When does a delivery decision survive a second read?

Software Delivery 011 · Research note · 2 January 2027

A release job tests one tree, requests review and waits. By the time a
worker acts, either the code or the owner's rules may have changed. Even
an unchanged branch does not tell a second worker whether the first
worker's interrupted request took effect.

## Result

A project can delegate work to a shared controller while retaining its
own writer. Treat a decision as an answer about one immutable proposal.
Evaluate it again at the recipient. A second read detects changes up to
that read. Only a conditional write at the recipient can close the
remaining race. A missing reply requires reconciliation with the recipient.

This extends the [exact revision example](../010-public-main/) from
preparing a change to deciding which operation the recipient may consider.
There are three separate inputs.

1. The owner publishes a project, owner, revision and a mode per action.
   An omitted action is off. Automatic actions on protected changes still
   require review. A decision by a reviewer cannot turn on a disabled action.
2. A trusted observer identifies the project, change, source, destination
   base, proposed tree, evidence digest, generation, phase, scope and
   operating conditions. The evidence digest commits to the target,
   test profile, outcomes and any artifacts. Include the release version,
   environment, capacity and fallback in that evidence where applicable.
3. A trusted reviewer may independently attest the complete proposal.
   A public digest identifies a proposal. Knowledge of it proves nothing
   about who gave approval.

## Derivation

Let the receiver report one of three outcomes for the requested effect.
An applied effect has a receipt. An uncertain one requires a readback.
Only a definite absence permits new work. Among absent effects the owner
must enable the operation, the subject must be known, and the recipient
must be available, have capacity and have checked the prerequisites.
The inputs include an affirmative release of any hold. An absent fact
never supplies that affirmation.

The next ordinary operation is the current phase. Promotion, confirmation
and retirement also require a favorable observation. An adverse observation
at one of those phases selects rollback under its own policy. A pending
measurement permits neither direction. In particular, a failed window
does not silently borrow permission to promote for the reverse operation.
Retirement denotes eligibility for a separate storage review only.

For an otherwise eligible request the review condition is the disjunction
of owner review mode and protected scope. If that condition holds and
the attestation does not name this proposal, the outcome is review.
Otherwise the proposal is ready. A worker must compare the entire new
proposal with the expected one, even for automatic actions.

At the recipient, compare the observed generation with the expected
generation and atomically commit both the effect and its receipt. On
success advance the generation. Two writers expecting the same
generation cannot both succeed since the second comparison fails.
If comparison and advancement are separate both could read the same
old value and both proceed. The proof assumes no wraparound, restoration
of a consumed generation or unobserved changes with the same identity.
A recipient without atomic consumption must decline the operation or
supply equivalent durable idempotency. A local check cannot provide
that property for a distant writer.

## Reproduction and limits

[Spec.lean](Spec.lean) proves the decision conditions, routing and
single-winner result. Run `sh check.sh` with Lean 4.36.0. Its table lists
the abstract cases that the [Go implementation](../../../products/gal-delivery/)
must reproduce. The project tests also exercise distinct projects,
changed evidence, hostile input, a lost reply and simultaneous workers.

The proof assumes authenticated inputs, a complete evidence description,
unambiguous proposal identities, an honest receipt lookup and a receiver
that serializes conditional writes. It establishes no fact about the
truth of a test report, identity of a reviewer, remote availability,
quality of deployment health checks or atomicity across systems.
