# How we decide

Nobody hands out work: the [issues](issues.md) say what is broken or missing, and whoever wants one takes it. People bring changes; the
people who look after an area decide whether they stay. This is the kernel's way too: the kernel's own management guide says the name of the
game is to avoid making big decisions, and to turn the ones you must make into small, reversible ones, decided by whoever knows the details
best.

## Who decides what

- **A maintainer decides a change to the files of their area** ([`MAINTAINERS`](../../MAINTAINERS)). Accept, ask for a change, or decline
  with the reason, in the archive.
- **Maintainers who disagree, or a change that crosses areas,** go to the founder, who decides.
- **Only the founder decides** what the project keeps closed (research/company/001), a change of licence, anything that costs money,
  and anything that is a security change.
- **An agent never decides.** It prepares, so a person can decide faster.

## How a decision is made small

- A change is applied only if it can be undone: every merge can be reverted, and a revert is a normal commit.
- A change that breaks something that worked is reverted first and discussed after ([regressions.md](regressions.md)).
- A decision comes with its reason in the archive, so the next person need not guess.
- The smaller the change, the easier the yes. If a change is large, split it.

## Where work comes from

GAL has no roadmap file. Studies come from questions the research asks of itself, in order; the questions are listed in
`research/agent-configuration/README.md`. Anyone can propose another by describing the problem and what would count as an answer, on the
list, before writing code. Posting a plan does not oblige anyone to answer, and the maintainers would rather see the work. The kernel
works the same way, and its history shows why: its work comes from thousands of people with their own needs, accepted by a few hundred
maintainers, on a calendar.

## How a maintainer is made

By doing the work. Someone who sends good changes and reviews other people's well, over time, is asked by an existing maintainer, with the
founder's agreement. An area nobody looks after is marked `Orphan` in `MAINTAINERS`, openly, and a change to it waits for someone to take
it ([continuity.md](continuity.md)).
