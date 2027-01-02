# Who can take the next task?

This is the general model for the project. It needs a finite set of tasks, a set of
decisions, and a way to check finished work. There is no assumption about what carries
out a task. A person, a program and a team can each count as one worker if they occupy
the same resource for the period being counted. Count a shared resource only once.

## What must stay true

1. A task is ready only when it is unclaimed, its prerequisites passed their checks
   and all decisions it needs are current. A refusal does not satisfy a prerequisite.
   A change to the facts invalidates a decision and any result that depended on it.
2. A claim observes a single snapshot and changes the ready task to owned in the same
   operation. The owner counts against capacity until its work stops. An independent
   check retires the task. A request for input instead releases the worker and parks
   the task. Multiple owners waiting for the same decision on the same facts count
   as one open question. They remain distinct owners.
3. A cancellation or failure closes admission. Work already in progress may still
   have effects. A full pause admits only one task at a time and none while a
   question is open.
4. A proposed batch cannot spend more than the available budget, allocate the
   same task twice or exceed the number of available places. Use a single unit of
   cost and positive integer estimates throughout. Estimates do not bound actual cost.

Changing task names, worker labels or transport cannot change these conditions.
Changing the order of equally eligible tasks can change which one is chosen.

## What is a choice

The reference policy stops new claims when the number of distinct open questions
reaches the width of the team. Running tasks may still ask questions, so this is
an admission threshold, not a bound on the final queue length. The planner is more
conservative. It reserves a place for each outstanding decision and tries ready
tasks in input order, skipping unaffordable ones. It makes no optimality claim for
unequal costs.

Use a conversation for a decision-heavy step, a staged workflow for a dependency
between groups and a shared queue for independently checkable tasks. A caller chooses
the threshold for switching to conversation. The switch cannot turn an ineligible
task into a ready one. [Study 001](001-who-decides/README.md) isolates the limit
imposed by the arrival of one shared answer. Its optimal schedule has no extra
reservation policy.

## Checks specified before running the reference implementation

For every combination of readiness, cancellation, failure and full pause, compare
each claim with Lean at widths 1, 2 and 4 and counts 0, 1, 2 and 4 for both running
tasks and distinct open questions. Include saturated and inconsistent snapshots.
Compare the planner against the checked free capacity for independent and serial
work. For budgets 0 through 6 and costs 3, 1 and 2, check the balance, ordered
selection and the size of each batch. Require equality at the boundary to reject
a new claim. Deliberately admit a claim at that boundary and require a failure.
Keep a separate check for a renamed task list and a duplicate task.

An implementation supplies the lock or transaction, evidence of human answers and
checks, and the mechanism that stops or executes work. An untrusted proposed plan
has no authority to run anything. The reference code reads no external state.

This protocol concerns the general policy only. The [model comparison](001-who-decides/PROTOCOL.md)
requires separate measurements.

[Study 002](002-one-conversation/README.md) tests a second policy on the same inputs.
It separates worker capacity from the question threshold. The general project keeps
the original allocation rule as a comparator.

## One team under changing conditions

[Study 004](004-one-decision-many-workers/README.md) separates the right to
represent a person, the choice of which eligible task to claim and the right to
accept a result. These are independently observable. A single lead may preserve
one conversation throughout. A written dependency graph can govern some stages
while workers take other independent steps. Reconsider the eligible set after
each reply, refusal, failed check, change of scope or stop. The historical
arrangement names refer to comparison conditions, not a required product selector.

A lead must withhold a shared resource that a mandatory check will need.
Where capacity is common, reserve a unique task and its cost together. Where
the workers cannot communicate, grant disjoint rights first. Withheld work and
an inability to observe a new stop are separate risks. A policy that requires
immediate revocation needs an available authority at the point of action.

### When a proposed group cannot run

Allocation is tentative. A planner can find enough free workers and enough budget for two
independent checks, yet the chosen process may require a later reviewer. The host checks
the entire proposed group against the same rules it uses to start work. If the group is
incompatible, the preview explains why and restores the available budget. It must not add
a reviewer, invent dependencies or silently choose another process.

[Wave.lean](formal/Wave.lean) models acceptance of a complete group and conservation of the
unallocated budget. Its accepted case assumes the candidate group already fits the budget.
The [allocator checks](test_wave.py) compare equally priced tasks against its closed form
and also exercise mixed costs and concurrent callers. Each caller has a separate planning
snapshot. The proof does not cover execution, actual charges or shared ledger updates.
