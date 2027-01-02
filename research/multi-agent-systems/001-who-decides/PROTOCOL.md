# What can a team finish while a person decides?

Study 001 in Multi-Agent Systems · 1 January 2027 · Protocol for review

## An exact prediction for unit tasks

At the start of a tick each worker can start a single task. Each task takes one tick. A tasks
are independent. B tasks depend on the same human decision, available at the start of tick D.
The workers share a queue and never duplicate a claim. There is no setup time or communication
cost. Every task is ready at the start apart from that decision.

At a deadline T at or after D, a schedule exists exactly when both conditions hold.

- All A + B tasks fit into W × T worker slots.
- All B dependent tasks fit into W × (T − D) worker slots.

Predict that filling early slots with independent tasks reaches the earliest feasible deadline.
Compare it with holding the whole queue until the reply. Neither schedule may start a dependent
task before the reply. The two schedules should finish together if there is no waiting time or
no independent work. A refusal or cancellation never releases a dependent task.

Before generating the table, fix A from 0 through 10, B from 1 through 10, W in {1, 2, 4, 8},
and D in {0, 1, 2, 4, 8}. Keep every combination. The example uses A = B = 5 and D = 4.
Report a counterexample if any timestamp, dependency or bound disagrees. Include a deliberately
early dependent start and require the checker to reject it. This is a finite test of a discrete
model. Its ticks have no conversion to seconds or tokens.

## A separate comparison with models

This is a proposed experiment. The comparison has not run. Freeze the task files, answer key,
executable checks, model revision, tool versions, prompts, planner, time and token limits, price
table, question limit and response delay in a public dated manifest before the first model call.
Record amendments separately. An unfilled field blocks the comparison.

Use three setups. In conversation a lead asks and waits. In a swarm workers leave questions for
one lead and take available work. The planner chooses between them before each task using only
the task description and the checks available at the start. Assign tasks with dependent steps,
missing checks or expected decisions to conversation. Assign independent tasks with separate
checks and no expected decisions to the swarm. Keep staged workflows as a follow-up experiment.

Use ten tasks requiring at least five decisions each, ten independently checkable tasks, and a
separate mixed set of five of each. In each setup run each task three times with the same resources.
Use a scripted respondent. Answer only questions covered by the key, one decision at a time and
after the same delay. Count individual questions, including repetitions, even if shown together.
Log the number of interruptions separately. Require evidence of the particular answer before any
dependent action. An unanswered or invented decision fails the run even if the output is correct.

Score each run using its prewritten check and the decision trace. Count a task as passed when
at least two runs pass. Charge a failed or exhausted run its entire budget for each metric.
Take the median over repetitions and then over tasks within each group. Keep the unsuccessful
runs. Record waiting time, work redone after replies, and cost per passing task separately.

| Test | Criterion fixed before measurement |
|---|---|
| Frequent decisions | Conversation asks at most half as many questions as the swarm and passes at least as many tasks. |
| Independent work | The swarm takes at most half the elapsed time at no more than twice the cost and passes at least as many tasks. |
| Mixed workload | On the decision subset the planner asks no more questions than the lower median of the two fixed setups. On the independent subset it takes at most 110% of the faster setup's median time. |

Report each criterion separately even if it fails. Because each necessary decision must be
answered, the first criterion requires the swarm to ask redundant questions. Grouping questions
alone cannot satisfy it. Avoid selecting a winner solely on a lower question count.

Use only purpose-built public tasks with redistributable inputs. The experiment does not call
for training, recording personal decisions, or giving agents permission to perform external actions.
