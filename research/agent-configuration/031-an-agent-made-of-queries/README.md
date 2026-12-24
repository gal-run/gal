# 031. What does an agent gain when it is made of queries?

*24 December 2026. The [protocol](PROTOCOL.md) was written before anything was measured. Each of the [five](AMENDMENT-1.md) [amendments](AMENDMENT-2.md) [was](AMENDMENT-3.md) [written](AMENDMENT-4.md) [before](AMENDMENT-5.md) the runs that it describes.*

## The answer

1. **In a session like real work, the same Claude Code read 9.1 times less and cost a third.** 40 requests, the same model and permissions, and all 40 right both ways. In the last ten requests it read 13.5 times less.
2. **The difference grows with the length of the work.** An agent that sends everything again reads with the square of its steps. One whose question holds what the step needs reads in proportion to them. So every factor is passed at some length. This is [proved](formal/Tries.lean) (`every_factor_is_passed`).
3. **In one short job there is less to gain.** 24 files needed only 10 to 17 questions. The same agent read 2.3 times less there. Asking anew at the wrong moment cost more than it saved, and once the agent had forgotten what it found.
4. **A refusal that says what is wanted works. A bare "no" doesn't.** With the first, 40 of 40 pieces of work became right, in 2 tries on average. With the second, 7 of 40, and only those that were right at once.
5. **An order of magnitude over a whole session is not shown yet.** We expected more than 10 times, and got 9.1.

## What was compared

Both sides are Claude Code 2.1.357 with Haiku 5.5. One side is as shipped: one session, in which every question holds everything before it. On the other side, [`gal ask`](../../../products/gal/docs/ask.md) works out each question: the rules for what this request touches, the files that it names, a few lines about the requests before, and the request. Claude Code's own instructions are left out with settings that it documents. Of its tools the agent gets four: Read, Edit, Write and Bash. Its permissions and hooks stay on.

## A session like real work

24 modules of about 110 lines. 24 requests to repair a fault, and 16 to add a function with a test, mixed. A test that the agent doesn't see judges each new function.

|  | right | questions | tokens read | first ten requests | last ten | largest question | price |
|---|---|---|---|---|---|---|---|
| Claude Code as shipped | 40 of 40 | 137 | 9,438,054 | 1,320,211 | 3,242,736 | 111,283 | $0.233 |
| `gal ask` | 40 of 40 | 133 | 1,040,859 | 274,916 | 239,920 | 12,022 | $0.075 |
| Claude Code, test after each change | 40 of 40 | 121 | 8,444,029 | 1,182,199 | 3,049,388 | 110,768 | $0.221 |
| `gal ask`, test after each change | 40 of 40 | 134 | 1,051,108 | 254,862 | 276,099 | 11,231 | $0.077 |

The last two rows have a program that runs the tests after each change. We expected that it would save questions. It didn't, because the requests also say "run it", and the agent ran it once more.

## Forty short requests

Each asks for one small function, under 20 rules that a program can check. A is Claude Code as shipped, C starts a new session for each request, G is `gal ask`. We improved G after the first functions. So the runs with new functions count.

| functions | way | right | rules broken | questions | tokens read | price |
|---|---|---|---|---|---|---|
| first | A | 40 of 40 | 0 of 800 | 81 | 4,001,689 | $0.071 |
| first | C | 40 of 40 | 6 of 800 | 207 | 4,837,414 | $0.178 |
| first | G | 40 of 40 | 0 of 800 | 129 | 758,493 | $0.058 |
| first, says "it" | A | 40 of 40 | 0 of 600 | 82 | 3,563,024 | $0.059 |
| first, says "it" | G | 40 of 40 | 0 of 600 | 109 | 600,522 | $0.044 |
| new | A | 40 of 40 | 4 of 800 | 81 | 3,608,503 | $0.062 |
| new | G | 40 of 40 | 0 of 800 | 86 | 487,844 | $0.046 |
| new, says "it" | A | 40 of 40 | 3 of 600 | 86 | 3,549,875 | $0.058 |
| new, says "it" | G | 38 of 40 | 0 of 600 | 94 | 529,312 | $0.044 |

The two that G got wrong with "it" come from a sentence of ours that can be read in two ways: "a text such as `2 h 5 min`, without the hours if there are none". Our test wanted "1 h 0 min", and G wrote "1 h". It counts as wrong. It also shows a cost of asking anew: **what nobody wrote down is tossed again in every new question, while a session remembers its first toss.**

## One long job

24 files with one fault each, to repair and then to report.

| run | way | repaired | named rightly in the report | questions | tokens read | price |
|---|---|---|---|---|---|---|
| 1 | A | 24 of 24 | 24 of 24 | 11 | 337,518 | $0.0132 |
| 1 | G | 24 of 24 | 23 of 24 | 14 | 271,605 | $0.0195 |
| 2 | A | 24 of 24 | 24 of 24 | 13 | 418,571 | $0.0142 |
| 2 | G | 24 of 24 | 24 of 24 | 14 | 380,746 | $0.0244 |
| 3 | A | 24 of 24 | 24 of 24 | 12 | 360,145 | $0.0142 |
| 3 | G | 24 of 24 | 17 of 24 | 13 | 263,941 | $0.0200 |

G asked anew after eight steps here. That was wrong: a new question has to be stored, and at list prices storing costs 20 times as much as reading again from the cache. Now G goes on until reading again has cost as much as a new question would, and asks anew then. Whoever does that pays at most twice the best possible, and one step more (`when_to_ask_anew`). With that rule:

| run | way | repaired | named rightly in the report | questions | tokens read | price |
|---|---|---|---|---|---|---|
| 1 | A | 24 of 24 | 24 of 24 | 17 | 502,761 | $0.0157 |
| 1 | G | 24 of 24 | 24 of 24 | 11 | 171,216 | $0.0122 |
| 2 | A | 24 of 24 | 24 of 24 | 12 | 360,942 | $0.0142 |
| 2 | G | 24 of 24 | 24 of 24 | 10 | 179,366 | $0.0117 |
| 3 | A | 24 of 24 | 24 of 24 | 13 | 370,914 | $0.0137 |
| 3 | G | 24 of 24 | 23 of 24 | 12 | 185,171 | $0.0119 |

G read 2.3 times less at 0.82 of the price, and its reports named 71 of 72 faults rightly, A's 72. We ran these after the first three, with the same files, and wrote no expectation for them. **G didn't have to ask anew in any of them.** So how well an agent goes on after it asked anew inside one job rests on the first three runs, and there one report of three got worse.

## What real work looks like

We replayed 75 sessions of our own work with Claude Code, 96,541 questions, and kept only counts. For each token written, 271 were read. One request took 27 questions.

| a question holds | tokens on average | times less |
|---|---|---|
| everything, as now | 302,803 |  |
| the present request, and a record of the others | 149,591 | 2.0 |
| the same, with short words and tools | 63,606 | 4.8 |
| the last steps, and a line for each before | 30,199 | 10.0 |
| the same, with long outputs cut | 24,218 | 12.5 |

This is arithmetic on real sizes, and not a run. **It doesn't say whether the work would be as good.**

**There is a limit.** The model has to read each new thing once. In these sessions that is 1,888 tokens for each question, 160 times less than was read. With 1,500 tokens around it, 89 times. No way of asking can do better on the same steps. In money the limit is far lower, because what the model writes costs the same in both.

## What comes back with a refusal

A file with one to five decisions that nobody wrote down, two options each. Eight pieces of work for each number of decisions.

| what comes back | right in the end | tries, when right |
|---|---|---|
| only "no" | 7 of 40 | 1.00 |
| what is wanted instead | 40 of 40 | 1.98 |
| told | 10 of 10 | 1.00 |

If a refusal only says "no", an agent has to try half of all possibilities on average, and no order of tries does better (`a_bare_no`). If it says for each wrong decision what is wanted, the second try is right (`says_what_is_wanted`). The model didn't even try half. It gave up after about three.

## Ten functions at once, under 100 rules

| way | right | rules broken | questions | tokens read | price |
|---|---|---|---|---|---|
| A | 10 of 10 | 0 of 200 | 9 | 256,167 | $0.0128 |
| A+ | 10 of 10 | 0 of 200 | 7 | 203,242 | $0.0134 |
| B | 10 of 10 | 0 of 200 | 12 | 422,589 | $0.0198 |
| C | 10 of 10 | 1 of 200 | 60 | 1,400,375 | $0.0473 |
| BC | 10 of 10 | 0 of 200 | 65 | 1,576,086 | $0.0563 |
| S | 10 of 10 | 0 of 200 | 8 | 75,658 | $0.0066 |
| Q | 10 of 10 | 0 of 200 | 53 | 173,633 | $0.0134 |
| QT | 10 of 10 | 0 of 200 | 24 | 84,776 | $0.0110 |

A+ checks all rules before it ends. B has the rules only in `rules.gal`. C and BC start anew for each function. S is one session with short words. Q starts anew with short words, and QT also puts the rules into the question. **We had expected that a present agent breaks many rules of a long file. It didn't.** Whoever starts anew without shortening the maker's own text reads most.

## What we had overlooked

A rule or a hook of Claude Code watches the agent while it opens a file. When a program puts the file into the question, the agent never opens it, so **nothing watches**. Our `gal ask` had two such gaps, and we found both by reading our own code, before anyone else used it:

- It put a named file into the question although Claude Code's own rules refuse to read it. It had asked only the rules in `rules.gal`.
- It followed a line such as `@~/notes.md` in a project's `CLAUDE.md`. Claude Code asks a person first if such a file lies outside the project.

Now a file goes into a question only if no `Read` rule could be against it and no hook would have checked it. In doubt it stays out, and the agent has to open it itself. The projects of our runs had neither such rules nor such lines, so the numbers here don't change. **Whoever moves something into the question also has to move the control over it.**

## What we expected, and what came

| | Expected | Came |
|---|---|---|
| E1 | "no" needs (2^m + 1) / 2 tries | **no**: the model gave up before |
| E2 | a consequence needs 2 tries, never more than 3 | yes |
| E3 | A breaks 10 times as many rules as Q | **no**: neither broke any |
| E4 | A+ breaks as few as Q | yes |
| E5, E6 | growth with 20 and 40 functions in one job | not run |
| E7 | the difference in money is smaller | yes |
| E8 | the work is as good | yes |
| E9 | short requests: A reads 10 times as much | **no**: 7.4 |
| E10 | starting anew as shipped reads 5 times as much | yes |
| E11 | A costs 3 times as much | **no**: 1.4 |
| E12 | as many functions right | yes |
| E13 | A grows with each request, G doesn't | yes |
| E14 | as good with "it" | **no**: 38 and 40 |
| E15 | 80 requests | not run |
| E16 | long job: A reads 5 times as much | **no**: 1.2 |
| E17 | as many files repaired | yes |
| E18 | the report is as good | **no**: once 17 of 24 |
| E19 | half the price | **no**: 1.5 times the price |
| E20 | session: A reads 10 times as much | **no**: 9.1 |
| E21 | session: less than half the price | yes: a third |
| E22 | session: as good | yes |
| E23 | session: A grows, G doesn't | yes |
| E24 to E26 | the automatic test saves questions | **no** |
| E27 | and the work is as good | yes |

## What was known before

- That a session costs with the square of its length: Dadhich [derives it](https://arxiv.org/abs/2607.21503), and Jabbarvaziri [states it](https://arxiv.org/abs/2606.14945) for an agent that sends its whole history again. Our `whole_transcript` is the same sum, checked by a computer.
- That old results can be left out: [observation masking](https://arxiv.org/abs/2508.21433) more than halves the cost of SWE-agent, [AgentDiet](https://arxiv.org/abs/2509.23586) saves 21% to 36%, and [CliffCompaction](https://arxiv.org/abs/2609.26779) up to 50%, also in Claude Code. They were measured on public tasks, and ours on tasks that we made.
- That fewer tokens needn't cost less: in 2,848 runs of Claude Code, shorter results from tools [saved 38% of those tokens, and the bill rose by 7%](https://arxiv.org/abs/2607.12161). We met this too, in our first long job.
- When it pays to take something out of a running session: [Yang and others](https://arxiv.org/abs/2611.22238) give a rule, for a known number of steps to come.

These shorten one conversation while it runs. We found nobody who does the following, and a search isn't a proof that nobody has:

- ask each request anew, with the rules that it touches, the files that it names and a line for each request before it
- decide when to ask anew without knowing how long the work will be, with a proof that this costs at most twice the best and one step (`when_to_ask_anew`)
- count the agent's own configuration as a part of the same question

## Limits

- **One model, the smallest of its family, and one run for each session.** The long job has three runs each way.
- **We built G and we tested it.** Nobody else has repeated this.
- The projects are made by a program. Each request can be judged by a test, and most real requests can't.
- The sessions were short. The largest question of A held 111,283 tokens. In our own work an average question holds 302,803.
- What the agent found and didn't say is gone when G asks anew. Our report shows it.
- `gal ask` sends no tool servers and no helpers.
- Others also shorten what an agent reads: they summarize a session, clear old outputs or start helpers with a context of their own. We compared with Claude Code as it is shipped, and not with each of these.

## Do it again

```
python3 study/session.py A claude-haiku-5-5 PATH/TO/gal out.json     # Claude Code as shipped
python3 study/session.py G claude-haiku-5-5 PATH/TO/gal out.json     # gal ask
bash check.sh                                                        # the proofs and the tables, without a model
```

`study/table.py` makes every table from [`data/`](data/). [`while-building.json`](data/while-building.json) holds the runs that we built with, which count for nothing.
