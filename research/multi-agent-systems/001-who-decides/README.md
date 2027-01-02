# 001. Who decides? On many agents and one person

GAL Research · Multi-Agent Systems · 1 January 2027

[Protocol](PROTOCOL.md) · [Proof](Capacity.lean) · [Simulation](study.py) · [Data](data/2027-01-01.csv) · [Sources](references.bib)

Suppose a team is checking a collection of entries for a catalogue. A person still has to
choose which spelling convention to use. The team can check dates immediately. It must wait
to check spellings. Should the question pause the whole team?

**The useful limit is the amount of work that can still be done after the answer arrives.**
If the spelling checks alone fill all the remaining time, finishing the date checks even
earlier cannot move the deadline. If the date checks would also need some of that time,
doing them now can make the difference.

## An example

Five checks can start immediately and five require a reply. A reply arrives at the start of
tick four. Each worker can complete one check in a tick. These rows come from the
[generated table](data/2027-01-01.csv) with independent and dependent counts of 5 and reply time 4.

| Workers | Checks before the reply | Finish if independent work continues | Finish if everyone waits | Ticks saved |
|---:|---:|---:|---:|---:|
| 1 | 4 | 10 | 14 | 4 |
| 2 | 5 | 7 | 9 | 2 |
| 4 | 5 | 6 | 7 | 1 |
| 8 | 5 | 5 | 6 | 1 |

With two workers, the five date checks finish in three ticks. Both workers are idle in the
fourth tick. This is the earliest possible finish because the five spelling checks still
need three ticks after the reply. Keeping every worker busy would require changing the work
or guessing the person's answer.

## Which deadlines are possible?

Let A be the number of independent tasks and B the number waiting for a single decision.
All tasks are available at the outset, apart from that decision. There are W identical workers.
The reply arrives at time D. Time starts at zero. For a proposed finish T at or after D, check
two inequalities.

1. **Total capacity** requires A + B ≤ W × T.
2. **Capacity after the decision** requires B ≤ W × (T − D).

They are necessary because each task occupies one worker for a tick and a dependent task
cannot take an earlier slot. They are sufficient too. Put as many independent tasks as possible
before the decision. If they all fit, only B remain. Otherwise every early slot was filled, so
the first inequality leaves enough room for the rest.

For positive W and B, the earliest finish is the larger of ⌈(A + B) / W⌉ and D + ⌈B / W⌉.
If everybody waits, the finish is D + ⌈(A + B) / W⌉. A human may require a full pause for
reasons outside the model. A shorter schedule never overrides that choice.

## How to check the result

Run [check.sh](check.sh) as described in the [project guide](../README.md#reproduce).
The script checks [Capacity.lean](Capacity.lean), regenerates all 2,200 rows in a temporary
file, compares them byte for byte and runs [the independent checks](verify.py).
The simulation uses the [general allocator](../coordination.py) on the eligible tasks at
each tick. The two capacity inequalities provide an independent check of the result.

| Claim in the capacity model | Executable check |
|---|---|
| deadline, ticks and greedy | At the simulated finish both inequalities hold. A tick earlier at least one fails or the reply has yet to arrive. The number of early starts equals the smaller of A and W × D. |
| hold and idleCannotHelp | The full pause has the predicted duration and never finishes earlier. |
| noEarlyDecision | A trace with an early dependent task must fail. Refusing the decision releases no dependent work. |

The checker also rejects a duplicate task and an overbooked worker. The proof assumes that
the scheduler can assign any free slot to any task eligible at that time. It says nothing
about the quality of a model's answer, the correctness of a dependency label, or the time
taken by communication, retries or review. In particular, a cancellation can stop a real
task midway. The trace test checks admission after cancellation only.

## Why compare three ways of working?

Spelling and date checks share a deadline. Only one group needs the decision. This distinction
suggests a way to choose how a team works. These are hypotheses for the next study.

| What is known at the start | Arrangement to try | What waits |
|---|---|---|
| The next question depends on the last answer | A lead holds the conversation and checks each step | Each dependent step |
| A decision separates two stages with their own checks | A workflow with a decision between stages | The next stage |
| The checks can run separately | A swarm takes tasks from a shared list | Only tasks whose workers discover a missing decision |

Give each task one owner and an acceptance check. If two owners need the same decision on
the same facts, the lead can ask once and show both recommendations. A changed fact can
invalidate an earlier answer. A refusal still blocks the dependent work. Gathering questions
in a list saves interruptions only if the lead can carry the right answer back to each owner.

The scheduling bound assumes one question. With many questions, if the team produces more
distinct questions than a person can answer in an interval, the rest accumulate. One possible
response is to limit new claims while the lead works through the list. Whether that helps
depends on how much independent work those claims could have finished.

A planner can choose between conversation and a swarm from the known dependencies.
The [protocol](PROTOCOL.md) specifies which comparisons to run first and how to count failures.
**No model runs have been measured in this study.**

Three findings motivate the design. Kim and colleagues report that the advantage of coordination
varies with how work splits [Kim2026](https://arxiv.org/html/2512.08296v3). Wang and Rachev
model limited human review capacity [Wang2026](https://arxiv.org/html/2601.22295v1).
Cemri and colleagues classify failures including premature termination and inadequate verification
[Cemri2025](https://arxiv.org/html/2503.13657v3). We consulted the abstracts and relevant sections
on task structure, congestion and failure categories. The scheduling model and synthetic data
above are our own.

GAL's related work asks [whether more agents can replace a missing instruction](../../agent-configuration/028-a-better-model-more-agents-or-one-line/README.md)
and [when an agent should make another query](../../agent-configuration/031-an-agent-made-of-queries/README.md).
