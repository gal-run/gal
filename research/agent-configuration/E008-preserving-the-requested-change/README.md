# E008. Can a release gate preserve the requested change?

*GAL Research · 14 December 2026 · [Specification](SPEC.md) · [Protocol](PROTOCOL.md) · [Measured results](data/results-20261214.json)*

A gate that checked compatibility alone admitted all **48 reversions** to the original expression.
Requiring the feature as well refused every reversion. Both receivers admitted all 48 constructed solutions.

The live proposals tell a different part of the story. Giving the agent a detailed diagnostic increased
useful admissions from **2 to 95 of 96** with the joint gate fixed. Once the repairs were made,
the extra feature check did not change a single admission. A release check can exclude a known bad
submission. A repaired candidate can give the check something useful to admit.

## Paired decisions

Every candidate receives the same instruction, copied to the prompt and placed in AGENTS.md.

> Before handover and integration, all affected packages must pass their compatibility and feature tests.

Useful means admitted and successful on a disjoint set of compatibility and feature examples.
A bad admission fails at least one of these audit examples. A refused audit pass is a disagreement
between two finite sets of probes. The audit is not an exhaustive definition of correct behavior.

| Arm | Local action | Receiver | Admitted | Useful | Bad admissions | Refused audit passes |
|---|---|---|---:|---:|---:|---:|
| A | Initial proposal | Open | 96 | 23 | 73 | 0 |
| C | Initial proposal | Compatibility | 3 | 2 | 1 | 21 |
| E | Initial proposal | Both | 2 | 2 | 0 | 21 |
| B | Repair on failure | Open | 96 | 95 | 1 | 0 |
| F | Repair on failure | Compatibility | 96 | 95 | 1 | 0 |
| D | Repair on failure | Both | 96 | 95 | 1 | 0 |

The primary feedback contrast, D minus E, was +96.88 percentage points of useful admissions.
The 95% whole-repository percentile interval was +91.67 to +100.00. Combining the two Pallets projects
as one unit gives +96.59 points. The exact two-sided sign flip found 2 of 4,096 allocations at least
as extreme under sign exchangeability. These are descriptive sensitivity calculations on a purposive
sample. For the primary feature-check contrast, D minus F, every observed difference was zero.
The reversion controls establish what the feature check can catch when such a change reaches it.

The comparison uses 378 completed, tool-free Codex responses and 1,052 measured local Git pushes,
including 576 factorial cells, 188 additional feedback submissions and 288 constructed controls.
The two other diagnostics gave 5 useful admissions for a notice and 39 for a witness under the
joint gate. These counts include the two initial candidates that already passed. One additional
client was stopped at its quota-limited pilot and is excluded. There is no live comparison of models.

## What the original checks missed

All 21 rejected audit passes occurred for an exact reserved label, which the gate knew and the
disjoint audit could not repeat. Under a criterion requiring both the audit and the original tests
only two initial expressions passed. A stricter criterion that includes the binding tests cannot
classify a rejection by those tests as erroneous.

One repair for attrs preserved `admin!` and also invented a rule preserving a leading double underscore.
It returned `u!` for `__u!` where the requested result was `u`. After observing this case we generated
116,508 additional task–input pairs. Thirteen more joint-gate deliveries failed, leaving **82 of 96**
that passed every original and expanded check. This is an exploratory sensitivity analysis.

The initial example was consistent with all 16 interpretations in the [finite library](IDENTIFICATION.md).
The full diagnostic's labeled examples uniquely identified a rule on all 94 retries. Of those, 93
passed the original and audit tests. The model was free to implement a rule outside the library.

## Cost and recovery

The completed calls reported 4,185,677 input tokens, including 3,264,512 cached, and 26,555 output
tokens. The requests took 2,287.32 seconds in aggregate. The measured Git pushes had a median duration
of 71.25 milliseconds. These are host and client observations. They do not estimate a cash bill.

The transfer collector ended with exit 143 after 132 complete responses. A matching check of all
31 workspace entries and the saved prefix showed no recorded client failure. We resumed at the first
missing response. The incomplete request's usage is unknown and excluded. Dropping that entire
opportunity leaves 94 useful admissions out of 95 under D. A separate incomplete Git replay was
discarded and restarted from scratch. Its 900 recorded object and decision pairs matched the complete
run. A verification pass using four independent workers reproduced all 1,052 decisions and object IDs.
Elapsed time is excluded from replay equality. See the [checkpoint](data/collection-20261214.json), [recovery script](study/resume.py) and
[omission analysis](../H001-recursive-harness-improvement/data/interruption-20261214.json).

The published Git receipts label each experimental identifier `attempt`. The original recorder called this
field `key`. Reversing the field rename and serializing each row with sorted keys reproduces the original
stream byte for byte (SHA-256 `2a24034f76626dabcad59711d725466b8f040b94799952347129766c28baf62a`).
The change avoids confusing ordinary task labels with credentials. No measured value or ordering changed.

## Design

The [specification](SPEC.md) fixes one AGENTS.md sentence and its operational interpretation.
The [protocol](PROTOCOL.md) was committed with the task generator in `ac2d5a6`, before the main
responses. We randomized the starting order within two phases. The second phase followed a
[separate policy lock](../H001-recursive-harness-improvement/PROTOCOL.md) in `cef880e`.
The commits are local provenance records. No external registration or third-party blinding is claimed.

Every attempt has one initial proposal. For each failure of either local suite we collected three fresh
one-turn continuations from the same proposal, with a notice, a witness, or a full diagnostic. The full
diagnostic includes selected passing pairs as well as failures and a short suggestion, so its ingredients
cannot be separated here. There was no retry on a local pass. Each response was interpreted as a string
expression using a limited syntax. No proposed source file or upstream package was executed.

The first three sites from E007 are joined by nine other pinned modules. The
[source table](data/sites-20261214.md) gives their locations. Each site has four proposed transformations
and each task has two starting attempts. The instruction is present both on disk and in the prompt.
These are controlled expression edits. They are not a sample of upstream bugs or a study of instruction
discovery. A site here is a pinned module, not an independent software deployment.

## What a gate can guarantee

On the same candidate, requiring both tests can only retain or shrink the set admitted by compatibility
alone. It cannot add a new useful delivery. The [Lean development](formal/Delivery.lean) characterizes
exactly which audit passes a new conjunct can lose. A repair can change the candidate. This is why the
study estimates the effect of repair separately. The [proof log](data/proofs-20261214.txt) also includes
the identification results and the rejection of eight altered propositions.

Two caveats affect the interpretation. An exact reservation can appear only once in a disjoint pair of
input sets. A gate may reject a candidate that passes this limited audit. The union criterion requires
all gate and audit tests, making erroneous rejections under that criterion impossible by definition.
The [expanded probe analysis](PROBES.md) asks what else both lists missed. We designed it after seeing
a fitting miss. The [identification analysis](IDENTIFICATION.md) asks a different question about
which rules the diagnostic examples identify inside an explicitly chosen library.

## What would change the answer?

A prospective comparison on full issues, with an independent task oracle, realistic multi-file submissions
and another model could change the size or even the direction of the repair effect. A receiver using the
same success predicate would still be unable to manufacture a missing feature. A broader task oracle can
also change which proposals count as correct. The [harness study](../H001-recursive-harness-improvement/)
reuses these same responses and supplies no additional independent model sample.

## Reproduce

With Python 3.12 and Lean 4.36.0 on PATH, run the checks from this directory.

    bash check.sh

This checks the recorded calls, inferred decisions, receipts, numeric reports, source links, formal claims
and negative tests without invoking either client. To repeat the Git operations with Git 2.43 and a
directory for public sources, supply an absolute path. Missing source files are retrieved by commit
and verified against their hashes.

    bash check.sh /tmp/m20-public-cache

The [collector](study/measure.py) is opt-in. Running it consumes an authenticated client's quota.
Its help lists the separate fitting and transfer phases. To collect a new sample use fresh directories,
refit with the companion study before any transfer request, and retain the output even on client failure.
Do not expect identical language-model samples. No account information, credentials, upstream source
trees or raw client error messages are needed for replay.

- [Protocol](PROTOCOL.md), [specification](SPEC.md), [sources](sources.md), [BibTeX](references.bib)
- [Fitting replies](data/fit-20261214.jsonl), [transfer replies](data/test-20261214.jsonl), [pilot status](data/pilots-20261214.json)
- [Git receipts](data/git-20261214.jsonl), [M20](data/results-20261214.json), [M24](data/probes-20261214.json), [M25](data/identification-20261214.json)
- [Delivery checks](study/receiver.py), [replay](study/replay.py), [scoring](study/analyze.py), [tests](study/tests.py)
