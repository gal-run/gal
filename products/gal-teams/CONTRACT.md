# Team contract

## Ownership

Create one team with `New(scope, policy, budget)`. Give a single trusted
host the `Lead` handle. It registers work, presents questions, records the
person's verified replies and reviews results. Copies of either handle
refer to the original queue. The host assigns stable worker names and
keeps each claim with its owner. Go handles separate the interfaces inside
a trusted application. They provide no identity checks across a trust
boundary.

Use a new scope for each run or change of underlying facts. Close the old
team, let active work stop, and reconcile its effects before replacing it.
Never reuse a previous budget on restart. A snapshot is for inspection.
It cannot restore claims. Multiple processes need an external transactional
owner for the same resources.

## Admission and spending

- Set positive worker and question limits. `Pause` or `Review` sets both
  effective limits to one. `Separate` keeps each task's question distinct.
- Register only tasks whose prerequisites have passed. Names must be
  unique throughout the run. A bad batch adds nothing. All text fields
  require nonblank printable UTF-8. Equality is exact.
- `Take(scope, worker)` selects the first ready task in registration order
  whose cost fits the balance. Each worker can hold one claim. Admission
  stops at the worker limit or the open question threshold. Running workers
  may still ask, so the number of questions can exceed that threshold.
- Each successful claim debits a positive whole number of units under the
  same lock that changes ownership. The initial balance is an unsigned
  64-bit integer and can be zero. No refunds apply. An answer makes a task
  eligible again. Its next attempt costs the same as its first attempt.
  A task can therefore be ready but unaffordable. This bounds admitted
  units. Actual external costs require a separate meter and enforcement.
- A nil claim with no error means nothing is available to this worker.
  `ErrStale` rejects the wrong scope or a consumed claim or decision.
  `ErrInput` rejects malformed data. `ErrClosed` stops admission.
  Only use handles returned by successful operations.

## Questions and outcomes

`Ask` parks a running task and frees its worker in one operation.
The question title, facts and ordered choices must match for tasks to
share a question. Include the action, target and revision in the facts.
Recommendations can differ. Choices must be distinct and must include
the suggestion when present. An empty list allows a free-text answer.

The ID covers the scope, question, audience, recommendations and a fresh
revision. If another task joins, present the new group before accepting an
answer. Each group accepts one reply. Invalid replies leave the group
intact. A valid answer reaches all current owners together. The next claim
on each task can read it using `Answer()`. The first claim returns an empty
answer. A new question needs a fresh reply. Use `Refuse` to end those tasks
without resuming them. An ordinary text answer, even the word "no", is
data for the task. The host must translate a denial to `Refuse`.

`Finish` marks an attempt done for independent review. `Fail` closes
admission for the team. `Close` also blocks new registrations, questions
and replies. Claims in progress can still finish or fail. Neither operation
undoes external effects. On any uncertain outcome reconcile the destination
before retrying. A blocked worker has no automatic lease expiry.

## Offline transcript

Use `gal-teams --version` or feed a trusted transcript on standard input.
Start one session per process. Each line has tab-separated fields in the
order shown. Keep lines below 64 KiB. The replay uses the default parallel,
grouped policy.

| Operation | Fields after the operation |
|---|---|
| `start` | scope, worker limit, question threshold, budget |
| `ready` | new task name, positive cost |
| `take` | worker name |
| `ask` | attempt number, title, facts, suggestion, then zero or more options |
| `finish` or `fail` | attempt number |
| `reply` | scope, displayed ID, answer |
| `refuse` | scope, displayed ID |
| `close` | none |

Each successful line returns one JSON snapshot. A successful take returns
a positive `Attempt` and the latest `Answer`. Zero means no claim was
issued by that line. Use the attempt number once. Question IDs and
attempt numbers belong to that replay. The command exits zero on a valid
transcript, including an unfinished one. Invalid input or I/O errors stop
it with a nonzero exit. Earlier output may already have been written.
There is no connection to a person or service. Never use replay output
as evidence of consent.
