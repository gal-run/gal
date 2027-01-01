<img src="../../logo/logo.svg" alt="GAL" width="56">

# Evaluations Research

How do we enforce a rule whose violation depends on what the code means? Two booking services save the same row. They have identical model and application files. One starts the write in the wrong layer. What would let a reviewer tell them apart?

[Whitepaper, version 0.2.0](evaluations.pdf) · [Text](paper.md) · [Supplement](supplement.md) · [Reproduce](REPRODUCE.md) · [Sources](references.bib)

This is an unpublished draft. Start with pages 4–5 for the experiment, 10–12 for the measurements, 13 for links to the earlier domains and 17 for the proposed trial on real changes.

## Study 003. Who chooses when and where to ask?

[Working paper](providers.md) · [Protocol](PROVIDERS.md) · [Observations](data/providers-20270101.json)

The same rule can run on a saved edit, an index tree or an exact revision. The owner chooses a service independently. Review can show a result without asking the model again.

## Study 002. Who decided to save the appointment?

[Local protocol](PLACEMENT.md) · [Case results](data/placement-20261230.json) · [GAL observations](data/gal-views-20261230.json) · [Lean specification](formal/Placement.lean)

Two proposed responsibilities belong to the application. It starts the write and turns a stale result into a conflict. We varied the location of each decision and the way functions are connected. Across twelve constructed TypeScript implementations, each of four scenarios produced the same external outcome. Nine implementations violated the joint rule.

With just the model file, any reviewer forced to answer would make at least two errors. With the application as well, one error remained unavoidable. We checked this in the actual questions delivered by GAL 0.9.3 to a local stand-in. Following the assignments in these known forms settled the twelve cases. A trace of a successful write alone left six unresolved. Causing a conflict supplied the missing observation.

These are controlled examples. The criteria are proposals for a project owner. The tests measure no live model accuracy. The next comparison should give a typed check and an existing model reviewer the same unseen changes and evidence, then vary the evidence. Keep a missing fact visible to whoever can supply it.

## What the other domains supply

| Research | What we inherit | What we measure in return |
|---|---|---|
| [Configuration 009](../agent-configuration/009-configuration-equivalence/), [023](../agent-configuration/023-physical-properties/) and [024](../agent-configuration/024-one-form-for-every-file/) | What reaches the model and what follows from its answer | Which differences change the observation, even when the file looks the same |
| [Enforcement E002](../agent-configuration/E002-what-is-an-enforcement/), [E005](../agent-configuration/E005-one-set-of-principles/) and [E008](../agent-configuration/E008-preserving-the-requested-change/) | The point that can prevent an effect and the evidence available there | Coverage, misses, false refusals and whether a proposed repair preserves the task |
| [Governance G001](../agent-configuration/G001-from-risk-decision-to-enforcement/) | Ownership, scope, authority and time | Whether the observation applies to the present decision and what is still unknown |
| [Model comparison 029](../agent-configuration/029-is-one-model-better-than-another/) and [agent design 031](../agent-configuration/031-an-agent-made-of-queries/) | The model works inside a changing context | Reliability across trials, cases and conditions, subject to cost and time |

## Study 001. The same work under different observations

[Local protocol](PROTOCOL.md) · [Observed effects and review filters](data/observations-20261230.json)

[010](../agent-configuration/010-configuration-effectiveness/) and [H002](../agent-configuration/H002-learning-to-revise/) provide separate panels. The new recount keeps gains and losses visible. The controlled experiment changes evidence and then delivery. With the patch fixed the answer about a write changed. With the findings fixed the visible review changed. The current work measures no live model accuracy.

The evaluator owns assessment. A review owns presentation and follow-up. An editor or Git hook chooses the moment and must identify the correct input. The project owner supplies criteria and authority. The exchange and maintainer adoption tests remain open. This study proposes no new project configuration syntax.

## Licence

[Apache 2.0](LICENSE) for code. [CC BY 4.0](LICENSE-TEXT) for the paper and data. External projects retain their own terms.
