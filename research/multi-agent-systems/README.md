# Multi-Agent Systems

[Governed Coding Swarm](governed-coding-swarm.pdf) · Draft 0.6.0 · 2 January 2027

*Unifying the centralized and decentralized properties of multi agent systems*

See the [source register](SOURCES.md) for the earlier results on governance, configuration, enforcement, memory, revision and review. Sections 16 and 17 apply them to a change in an installer. Sections 18 to 24 follow three real runs, in which up to 48 agents worked at once with one rented GPU.

Read the [paper](paper.md) and [supplement](supplement.md) together. The [follow-up calculation](002-one-conversation/reservation-plan.md) tests how the time of a lost worker interval affects the finish. See [reproduction instructions](REPRODUCE.md) and [version history](VERSIONS.md).

Which tasks must wait for a human decision? This project studies how a team divides
work, checks an answer, and decides when it needs a person.

Start with [one conversation, many workers](002-one-conversation/README.md) and
the [shared queue](team.py). One lead handles decisions with a person while independent
workers claim ready tasks. The human contact stays the same when the team grows.

The [general model](MODEL.md) and its [first reference implementation](coordination.py)
separate a task's eligibility from a team's choice of how much work to take. The
[formal specification](formal/Admission.lean) covers a single atomic claim and the
capacity available to a proposed batch.

## Studies

| Study | Question | Evidence |
|---|---|---|
| [001 · Who decides?](001-who-decides/README.md) | What can a team finish while a person decides? | A scheduling bound, a reproducible simulation and a proposed [model comparison](001-who-decides/PROTOCOL.md) |
| [002 · One conversation, many workers](002-one-conversation/README.md) | Does an unanswered question need a worker slot? | Two admission policies, a checked task queue and a [comparison](002-one-conversation/data/2027-01-01.csv) |
| [003 · Questions after a refusal](003-questions-after-refusal/README.md) | When does a follow-up question cease to matter? | A formal path test and all 16,932 states of small ordered graphs |
| [004 · One decision, many workers](004-one-decision-many-workers/README.md) | Which choices require agreement and which can workers make? | Two formal bounds, 7,776 scripted conversations, 8,280 budget cases and a [revised assignment](004-one-decision-many-workers/trace.md) |
| [005 · Many agents, one GPU](005-many-agents-one-gpu/README.md) | What do many agents need from one machine? | Nine formal statements, a program that measures a run, made-up runs to try it on, and the counts of three real runs |

The [worked example of independent objections](decision/README.md) connects the first four studies to Governance G001 and the enforcement of a decision across workers. It was added after the studies.

Two open questions follow.

- When questions arrive faster than a person can answer them, which tasks should stop taking
  new work first?
- When can two tasks safely share an answer, and what change of facts should invalidate it?

The Agent Configuration project studies what individual
agents know and how they receive instructions. Company Research studies
how an organization makes and enforces decisions. Here the unit of study is the team.

## Reproduce

From the repository root, run the following command with Python 3.12 and Lean 4.36.0 available.
It uses the standard libraries, reads the dated data and writes only temporary files.

~~~sh
sh research/multi-agent-systems/check.sh
sh research/multi-agent-systems/002-one-conversation/check.sh
python3 -IB research/multi-agent-systems/example.py
sh research/multi-agent-systems/003-questions-after-refusal/check.sh
sh research/multi-agent-systems/004-one-decision-many-workers/check.sh
sh research/multi-agent-systems/decision/check.sh
sh research/multi-agent-systems/005-many-agents-one-gpu/check.sh
~~~

The [general checks](test_coordination.py) compare every generated state with the
reference implementation before the first study runs. In the study a ready task costs
one unit and there is no reserve for open questions. See [the assumptions](MODEL.md).
To adapt this work to a new system, first identify its physical capacity and the facts
required to release each task. Then test the system's mapping against the same cases.

Each study records its predictions and rejection criteria before generating its data. Study 005 is an exception in part.
It began after the first two of its three runs, and its [protocol](005-many-agents-one-gpu/PROTOCOL.md) says what was known at each point.
Keep the original data when amending a study. Include the counterexamples and the scope
of any proof.

Text and data use [CC BY 4.0](../../LICENSE-TEXT). Code uses [Apache-2.0](../../LICENSE).

## Where a worker may run

[Worker limits](worker_limits.py) applies the distinction on page 36. The host supplies
a default. The person can select an alternative within host policy. A proposal can
repeat that choice or omit it. Disagreement yields no location. The caller admits
only known places, checks the selected service and stops on failure. It has no
permission to transfer work somewhere else. Capacity and permission to spend
are separate gates.

[TeamSettings](formal/TeamSettings.lean) proves preservation of the host and
personal choices, refusal of conflicts, independence from a proposed location,
selection without a pin, the two upper bounds and the sequential limit. The
[comparison](test_worker_limits.py) uses the same 27 input cases with each name
in the default position, then checks 256 worker limits. Run sh check.sh.
The model assumes a single launch with stable settings and positive counts.
The same proof says nothing about the availability or isolation of a service.
