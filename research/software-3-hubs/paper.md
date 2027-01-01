# When does an edit to an instruction change what GAL evaluates?

A software contribution can consist of a question, a worked example and the outcome the contributor expects. The reader needs to know which of those fields change the assessment, who can authorize its use and which evidence was considered.

## 1. A counterexample

In an example matcher the output is a function of the examples and the input. Hold those fixed. Replacing the instruction leaves every prediction unchanged. Even an opposite instruction can appear to pass. A comparison of those predictions cannot establish that the instruction works.

GAL already [separates evaluation from review](../evaluations/README.md). Its [plan reader](../../products/gal/cli/src/evaluation.rs) reads a judge question from a committed plan. Put the contributor’s instruction, example and expected answer in that question. Pin a project task, evidence path and source version independently. A preview can now show what the evaluator will receive. Only a completed assessment can support a claim about model behaviour. Two policies can still elicit the same answer.

## 2. What a reviewer receives

The contribution unit is an immutable proposal in a named project, derived from one task and optionally a previous returned proposal. A change to any field produces a new identity. A retry of the identical submission by the same author in the same workspace returns the original. A stale tab must never move an edit into a newly selected team. The server reads the sign-in, checks current team eligibility and compares the intended team. Use durable version IDs, a bounded inbox and a serialized read, decision and replacement. The author can read their proposals. A project reviewer can inspect pending proposals. Team export and deletion must cover the new records.

A reviewer checks relevance to the exact project and compliance with its code of conduct. A reviewer must be distinct from the author, including when the same person switches teams. The first valid decision consumes the pending state. A rejected proposal needs a reason so its author can amend it. Approval makes the exact plan available for maintainer review. A change to the evidence or question calls for a fresh decision.

## 3. Authority

The receiver determines project, task, allowed files, plan format and stages. The author supplies text only. Text cannot safely prove purpose, consent, correctness or compliance. Human review and restricted evidence limit exposure. The Hub never chooses a provider, supplies a key, opens an arbitrary file or sends a job. A reviewer can inspect the downloaded plan before committing it in GAL and running the existing preview. The operator controls the decision to send and the provider separately.

A sponsor would additionally have to verify its own project, target, authorization, budget, worker and current conduct decision immediately before accepting work. An old runner catalog is insufficient for a new source. A plan carries no sponsor authority. The [evaluation protocol](../evaluations/PROTOCOL.md) describes the separate run boundary.

## 4. How to check

The accompanying specification treats role membership, author identity and review checks as observations supplied by the service. Check the decision table against the receiver. Submit two concurrent decisions for one pending item. At most one succeeds under serialization. Compare the real GAL preview for two instructions and hold the evidence fixed. Keep a control that changes the expected answer as well. These checks do not establish semantic alignment, the accuracy of a reviewer, provider behaviour or the authenticity of a production identity.
