# From one instruction to feedback and a binding decision

## Claim and scope

The system studied here is an agent proposing a string expression in a projected Python module.
The responsible repository owner supplies one sentence and a trusted interpretation.

> Before handover and integration, all affected packages must pass their compatibility and feature tests.

The two test suites, affected scope, trusted source version and decision points are separate inputs.
A word like “feature” cannot by itself create a correct test. E007 studied a controlled mapping
from instructions to checks. Here the interpretation is fixed directly. The study makes no claim
to recover human intent from unrestricted prose.

1. **Deliver the instruction.** Place its exact bytes plus a newline in AGENTS.md and copy the
   sentence to the request. A model reply is only a proposed expression. The study does not depend
   on a particular file discovery implementation. See [collection](study/measure.py).
2. **Check the handover.** The local checker compares the proposed expression against the registered
   legacy and feature examples. Both failures can generate feedback. The agent can try one correction.
   A diagnostic has no veto power here. A and C omit the feedback. B and D use the full diagnostic.
   E and F complete the factorial comparison in the [protocol](PROTOCOL.md).
3. **Bind the incoming effect.** Integration is a single create-ref event for `refs/heads/result`
   on a fresh local Git repository. For a protected receiver, the manifest is external to the submitted
   tree and pins the instruction, task, source, registry, interpreter and receiver. Check the submitted
   commit in the receiving process. Require an ordinary file at each expected path and keep the
   unchanged bytes around the return expression. Refuse missing evidence and unrecognized conditions.
   The open baseline has no admission check. See [receiver](study/receiver.py).
4. **Measure outcomes.** Check both the process status and the actual resulting ref. Check the file
   bytes on admission. Score every candidate on separate test strings whether or not it was admitted.
   The score never influences this request or its repair. H001 uses the labeled fitting records to
   search for future policies. See [receipts](study/replay.py) and [scoring](study/evidence.py).

This receiver is a research fixture. Its assumptions include a trusted interpreter and scripts, an
unchanged test registry, a controlled Git instance, a single event and no other writers. It does not
model an existing production branch, dependencies outside the projection or a change to the external
controls. The candidate's code and the upstream modules are never executed. The string interpreter
defines the semantics of the exercise, including the scope of accepted syntax.

## What the two checks imply

Let C and F be the two binding test predicates on the incoming candidate x. Let V mean that both
separate audit suites pass. A useful delivery under the joint rule is a member of C ∩ F ∩ V.
Every such delivery would also be useful under C alone, on the same x. The good candidates lost
by requiring F are exactly the members of C ∩ V outside F. Thus a stronger check can remove harmful
admissions and can also refuse an audit pass. It cannot repair the candidate. The agent-side
feedback changes x, so its effect must be distinguished experimentally.

An alternative definition of correctness takes the union of gate and audit **inputs**, so all
four suites must pass. Under that criterion a rejection of a correct submission by the joint rule
is impossible. That is a logical consequence of including the gate tests in the criterion. It is
not evidence that the gate is complete. [Delivery.lean](formal/Delivery.lean) and its
[negative controls](formal/check.py) make the distinctions explicit. The formalization proves
statements about predicates on submissions. It does not verify Git, the interpreter or the tests.

## The local task family

Each ordinary label has one proposed change before the existing string transformation. Remove one
leading `@`, remove one final `!`, remove one outer pair of square brackets, or replace an initial
`old/` by `new/`. Empty payloads remain unchanged. Each project has one exact reserved label, one
case-insensitive label, one case-sensitive path family and one case-insensitive path family across
its four tasks. The mapping is in [tasks.py](study/tasks.py). An exact label has no second spelling
to test independently. A hidden input never duplicates a gate input within the same task, but both
sets share the generator. The separate [test specification](study/tests.py) uses regular expressions
to check the finite labels, including the reserved cases.

The two extra feedback policies receive either the names of failing suites or a witness per failing
suite. The full diagnostic includes all failing examples, up to six passing pairs per suite and a
short suggestion to infer a reservation rule. Treat that package as a single intervention. The study
does not identify the separate effect of each sentence or of revealing more examples.
