<img src="../../logo/logo.svg" alt="GAL" width="56">

# Evaluations Research

What can an observer learn about the work from an evaluation, and what happens when a review carries that evaluation to an author?

[Whitepaper, version 0.1.0](evaluations.pdf) · [Text](paper.md) · [Supplement](supplement.md) · [Study 001 protocol](PROTOCOL.md) · [Reproduce](REPRODUCE.md) · [Sources](references.bib)

This is an unpublished draft. Start on page 8 for the connection to earlier domains, page 9 for the measurements and pages 10–11 for the comparison of existing tools and the proposed test of a common record. The physical property studied first is whether the available evidence distinguishes cases that require different answers.

## What the other domains supply

| Research | What we inherit | What we measure in return |
|---|---|---|
| [Configuration 009](../agent-configuration/009-configuration-equivalence/), [023](../agent-configuration/023-physical-properties/) and [024](../agent-configuration/024-one-form-for-every-file/) | What reaches the model and what follows from its answer | Which differences change the observation, even when the file looks the same |
| [Enforcement E002](../agent-configuration/E002-what-is-an-enforcement/), [E005](../agent-configuration/E005-one-set-of-principles/) and [E008](../agent-configuration/E008-preserving-the-requested-change/) | The point that can prevent an effect and the evidence available there | Coverage, misses, false refusals and whether a proposed repair preserves the task |
| [Governance G001](../agent-configuration/G001-from-risk-decision-to-enforcement/) | Ownership, scope, authority and time | Whether the observation applies to the present decision and what is still unknown |
| [Model comparison 029](../agent-configuration/029-is-one-model-better-than-another/) and [agent design 031](../agent-configuration/031-an-agent-made-of-queries/) | The model works inside a changing context | Reliability across trials, cases and conditions, subject to cost and time |

## Study 001. The same work under different observations

[010](../agent-configuration/010-configuration-effectiveness/) and [H002](../agent-configuration/H002-learning-to-revise/) provide separate panels. The new recount keeps gains and losses visible. The controlled experiment changes evidence and then delivery. With the patch fixed the answer about a write changed. With the findings fixed the visible review changed. The current work measures no live model accuracy.

The evaluator owns assessment. A review owns presentation and follow-up. An editor or Git hook chooses the moment and must identify the correct input. The project owner supplies criteria and authority. The exchange and maintainer adoption tests remain open. This study proposes no new project configuration syntax.

## Licence

[Apache 2.0](LICENSE) for code. [CC BY 4.0](LICENSE-TEXT) for the paper and data. External projects retain their own terms.
