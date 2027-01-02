# 002. One conversation, many workers

Who needs to know what the rest of the team is doing? A person should be able to ask
one lead what is finished, what still needs a decision, and why. A worker with a free
slot only needs to know which eligible task it can claim. These two arrangements can
coexist in one team.

Consider a catalogue with five dates and five spellings to check. Someone still has
to choose a spelling convention. A worker sets the spelling task aside and checks
dates. If four other workers encounter the same question on the same facts with the
same choices, the lead shows it once and preserves each recommendation. A different
edition can require a fresh decision. An explicit refusal closes the dependent work.

## The cost of reserving a worker

We kept all the inputs from [study 001](../001-who-decides/README.md). We compared
reserving one worker for the unanswered question with placing the question on a
separate list. The latter policy stops new work at two distinct questions. There is
only one in this experiment, so independent work can use the whole team.

| Workers | Input cases | Earliest finish with separate limits | Earliest finish with a worker reserved | Largest delay from the reservation, ticks |
|---:|---:|---:|---:|---:|
| 1 | 550 | 550 | 150 | 8 |
| 2 | 550 | 550 | 360 | 2 |
| 4 | 550 | 550 | 516 | 1 |
| 8 | 550 | 550 | 547 | 1 |

The [table](data/2027-01-01.csv) comes from [the simulation](study.py). In 627 of
2,200 cases the reservation delayed completion. With one worker, a single unanswered
question could occupy the entire team. With eight, only three inputs showed a delay.
The policy with separate limits reached the bound for every input. This follows from
the assumptions of study 001. The result is a check on the implementation.

The comparison assumes that a parked task uses no worker capacity, all ready tasks
are known, and handing off work is free. If carrying the decision requires work by
the lead, count it. With a stream of questions, slow answers or costly handoffs this
experiment cannot identify the best worker or question limit. No model was used.

## From a policy to a team

The [reference queue](../team.py) gives workers one task at a time. A short critical
section protects each claim. Work happens outside that section. A worker cannot
finish another worker's task. Only the lead receives the grouped requests, maps
answers to tasks and verifies the results. The host is responsible for authenticating
the source of a reply. A task can suggest an option but cannot certify an answer.

The [protocol](PROTOCOL.md) fixes the predictions. Run the [project checks](../README.md#reproduce).
The [proof](../formal/Team.lean) and [tests](../test_team.py) cover the following.

| Result | Check |
|---|---|
| threshold_closed, pause_wait, closed, independent and bound | Compare free slots for 1,152 states including cancellation, saturation, full pause and independent work. |
| unique and exclusive | Race twelve workers for one task. Reject a different owner's result. Assume atomic observation and update. |
| release_iff | Check all sixteen combinations of scope, facts, source and refusal. Also reject invalid, duplicate and incomplete answers. |

One coordinator holds this in-memory queue. Decentralized assignment here means
workers take the next eligible task themselves. This study does not establish
distributed consensus or persistence after a crash.
