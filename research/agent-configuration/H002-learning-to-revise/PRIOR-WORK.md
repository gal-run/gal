# What would count as a better optimizer?

A harness can improve the result of a repair while becoming worse at learning the next
repair policy. The question depends on the object being changed. In [H002](README.md) we
test a policy, the program that edits policies and the choice of a successor to that program.
The following comparisons explain why the study keeps some parts fixed. Our experiment
does not implement these systems or compare their published benchmark scores.

## How much of the harness may change?

Google DeepMind's [AutoHarness](https://arxiv.org/abs/2603.03329v1) learns code that restricts
actions using feedback from a game environment. A legal action can still be a poor move.
For a coding agent the distinction is visible in a pair of edits to the same plotting library.
Both passed the required tests. Only one respected explicit vertical limits. We hold the
[admission check](study/tasks.py) fixed and measure the remaining error on a disjoint audit.
This lets an optimizer request more feedback without giving it the authority to waive a test.

There is also a choice about how much prior work to repeat. [HarnessMinusMinus](https://arxiv.org/abs/2610.32813v3)
retains decisions that can be executed when their dependencies are met. In H002 exact edit
identity lets us reuse a test receipt within an issue. Different model calls can have
different lengths, so we separately report calls, tokens, cache use, model time and test time.

## What does it cost to find a useful change?

Three Microsoft Research projects put the cost in different places.

| Study | Decision it makes | Corresponding control in H002 |
|---|---|---|
| [AutoSaddler](https://www.microsoft.com/en-us/research/publication/autosaddler-automatic-harness-optimization-with-durable-updates-from-agent-execution-traces-2/) | Diagnose failures, propose harness edits and evaluate them on validation examples. | Separate repositories for fitting and selection. Record when selection scores cannot distinguish any candidates. |
| [HarnessFlow](https://www.microsoft.com/en-us/research/publication/harnessflow-mcts-guided-harness-optimization-for-llm-agents/) | Prioritize the next candidate through a tree search. | Match the number of candidate evaluations and keep even repeated states in the [trace](data/search-20261214.jsonl). |
| [ActiveSaddler](https://www.microsoft.com/en-us/research/publication/activesaddler-automated-curriculum-learning-for-agent-harness-optimization/) | Allocate training effort according to changing patterns of failure. | Hold the fitting issues fixed so that a changed training curriculum cannot explain a gain. |

The control can reveal a problem with the experiment itself. All three fixed reviews scored
eight on the same 16 selection issues. They also tied on fitting utility. Their ranking was
therefore decided by the predefined order. It would be misleading to credit the selection
data with discovering that the probe would work well in the first transfer pass.

## What has to transfer?

[AutoML-Zero](https://arxiv.org/abs/2003.03384) searches a program space built from elementary
operations. [STOP](https://arxiv.org/abs/2310.02304v3) turns an optimizer on its own code.
[Recursive Harness Self-Improvement](https://arxiv.org/abs/2607.15524v1) evolves a description
of the agent loop. These choices suggest a direct test. Give two selected update programs
the same initial policy and the same possible edits, then evaluate what each produces.
We repeat this on [256 shared starts](data/frozen-20261214.json), with an independent chooser,
the original update rule and the untouched policy as comparators.

Two papers with researchers at Google Cloud AI Research help separate improvement on a task
from transfer of a learning procedure. [Harness²](https://arxiv.org/abs/2610.14224v1)
combines adaptation on a task with learning across tasks. [RRSI](https://arxiv.org/abs/2609.24972v3)
studies overfitting in repeated harness search. We separate the learned program from its
endpoint and hold out entire repositories from policy search. These public repositories may
still be familiar to the underlying model.

The closest comparison is [Improving the Improver](https://arxiv.org/abs/2612.14010v2).
Its authors test successive creators under shared conditions in web search. Gains fluctuate
between generations. We evaluate each [retained optimizer](data/generations-20261214.json)
as well as the selected one. A comparison across generations answers a different question
from a comparison with an independent proposal process at the same search budget. At the
first rewrite we can also [characterize when every highest-ranked choice must copy the
parent](LIMITS.md).

## What is left after removing the history?

[Meta-Harness](https://arxiv.org/abs/2603.28052v1) makes earlier code, scores and traces
available to a proposer. [Self-Improvement Memory](https://arxiv.org/abs/2611.18856v2), with
authors at Google, stores the context, rationale and measured consequences of earlier edits
for the optimizer. In our [smaller experiment](EDIT-HISTORY.md), a record says only which
coefficient was changed and how the fitting score moved. We compare correct feature identities,
rotated identities and an empty record. An aligned history can beat a random edit and still
lose to making no edit. These measurements leave the value of richer histories open.

The [H001 literature map](https://github.com/gal-run/gal/blob/4b418dbc2a525f9ca606a74e71c5acc558597146/research/agent-configuration/H001-recursive-harness-improvement/data/reading-20261214.md)
gives the broader source set, institutional evidence and study-specific limitations.
