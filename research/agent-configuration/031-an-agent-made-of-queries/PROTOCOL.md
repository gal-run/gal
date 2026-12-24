# Protocol: what does an agent gain when it is made of queries?

*24 December 2026. Written before anything was measured.*

## Why

Every agent is a query, repeated: a question to the model, and what follows from the answer ([study 023](../023-physical-properties/), [study 030](../030-what-an-agent-is-made-of/)). Until now that explains agents. If it is more than a way to talk about them, whoever builds an agent from it has to get a better one, with the same model. This study tests that inside one vendor's agent.

Three things follow from the query for whoever builds an agent:

1. **What is missing in the question can come back with the consequence.** A bare "no" rules out one of 2^m possibilities. A consequence that says what is wanted brings all m bits at once.
2. **A rule belongs in the consequence.** There it costs nothing until it is about to be broken, and it holds for every answer. In the question it is read at every step, and the model may still not follow it.
3. **The question is worked out anew at every step.** It needs what this step needs, and not everything that ever happened. An agent that sends the whole transcript with every question reads a total that grows with the square of the steps.

## The agent

Claude Code, as Anthropic ships it, with nothing changed inside. It runs once in its own way and once as if it were made of queries: `gal` decides what follows from each action, and each piece of work starts from a context that is worked out for it. Both sides have the same version, model, effort, tools and task. This simulates from outside what its maker could build in.

## Part 1. Tries

A file with *m* decisions that nobody wrote down, two options each, chosen by a coin. *m* = 1 to 5.

| Way | What the agent gets |
|---|---|
| nothing | the task alone, one try |
| verdict | after each try "This isn't how we do it here", and no more |
| consequence | after each try, for each wrong decision, what is wanted |
| told before | everything in the instruction file |

Measured: tries until all *m* are right, at most 40.

## Part 2. A long piece of work under many rules

A project with *K* small functions to write, each in its own file, and 100 rules. 20 of the rules are about this work, and a program can check each of them. The other 80 are about other things, as in the instruction files of real projects. A rule has the same words on both sides.

| Way | Rules | Context |
|---|---|---|
| **A**, as shipped | in `CLAUDE.md` | one session |
| **A+**, the best known practice | in `CLAUDE.md`, with a program that checks them all, and the instruction to run it before finishing | one session |
| **B**, only the consequence | in `rules.gal` | one session |
| **C**, only the context | in `CLAUDE.md` | new for each function |
| **Q**, made of queries | in `rules.gal` | new for each function |

Measured, for *K* = 10, 20 and 40, and 80 if the account has room for it:

- rules broken in the finished files, of 20 · *K*, counted by a program that belongs to none of the ways
- functions that pass their tests
- everything that the model read, in tokens, fresh and from the cache; what it wrote; the price at the public list
- time

## What we expect

| | Expectation | It fails if |
|---|---|---|
| E1 | verdict: (2^m + 1) / 2 tries on average | more than twice as far from it as chance allows |
| E2 | consequence: 2 tries at most, for every *m* | any run needs more than 3 |
| E3 | A breaks more than 10 times as many rules as Q | less than 10 times |
| E4 | A+ breaks nearly as few as Q | it breaks 10 times as many |
| E5 | what A reads grows faster than *K*, what Q reads grows with *K* | doubling *K* less than triples it in A, or more than doubles it by a quarter in Q |
| E6 | at *K* = 40, Q reads less than a tenth of what A reads | more |
| E7 | in money the difference is smaller, because a cache costs a tenth | no difference to E6 |
| E8 | the work is as good: as many functions pass | Q passes fewer |

**An order of magnitude is claimed only where it is measured.** If a difference is three times, we write three times.

## Fairness

- The functions, the order, the words of the rules and the checks are fixed before the first run, by a program with a fixed seed.
- Each way starts in a new folder with an empty home.
- A run that ends because of the account or the network is repeated and named. No other run is left out.
- Nothing in the ways may name the check, except in A+.
- What a skilled person could build with the agent's own hooks can do the same as **B**. The claim is about building from the query, and not that the agent can't be made to do it.

## Which model

Claude Haiku 5.5 first, since the account has little room until 26 December. Then Claude Opus 5.6 for the runs that decide the result.
