# Amendment 10: thinks only when it is surprised

Written on 24 December 2026, before the counted run.

## Why

In part 9 the agent that asks when it is surprised read 9.0 times less than Claude Code. But it cost only 1.56 times less, and it was right in 31 of 36 runs against 35. We looked into its 153 recorded questions, and found two reasons.

**It thought at every question.** All its answers together have 63,801 letters. It was charged for 323,414 tokens that were written. So about nineteen of twenty tokens weren't an answer, but the model thinking to itself.

**It looked in the wrong place.** Its first question carried up to 16,000 letters of the program, chosen by who calls whom. For 19 of the 22 faults that we had used, the faulty part wasn't among them. A plain ranking by words, with the measure that search engines have used since 1994, puts it among the first ten of about 380 parts for 18 of the 22, and among the first twenty for 20.

Both are the same mistake. What a program can find out needn't be asked, and what isn't surprising needn't be thought about.

## What is new

**L** is `study/less.py`. It has the model, the form and the judge of part 9, and it differs from O in eight points.

1. The program ranks the parts by the words of the request, of the failing test and of its message. The first question holds the likeliest ones whole, and names some more.
2. The model is asked with Claude Code's switch for little thinking, `--effort low`.
3. The conversation stays open. A further question sends only what is new, and the model's maker charges a tenth for what it has read before. In part 9 each question began from nothing.
4. An answer may hold up to four different changes, the likeliest first. The program tries them one after the other. A try costs no question.
5. A change stays only if fewer tests fail after it. Otherwise it is taken back. The model is told which tests fail with it, with what message, and in which line the test stops now.
6. If the test only stops in another place, the model is told whether it got further, so that a part of the repair is still missing, or whether the failure only moved.
7. When five questions haven't solved it, a new conversation begins, with more thinking and more of the program, and with a list of what was tried. After five more, a third and last one begins with still more, for up to eight. Only these faults pay for it.
8. A search also shows the parts in which the text stands, and a sentence before the list does no harm.

These points come from the practice, in which seven versions followed one another. An early one kept every change after which the test failed in another way, because this looked like progress. The model then went on from a wrong change to the next one. A later one gave up after nine questions, and three or four faults of 22 stayed wrong.

The 22 faults of part 9, its twelve and the ten of its practice, were used to build it. They aren't counted.

## What is asked

The faults are the next 36 of the list in the same order drawn by chance, with the numbers 12 to 47. No program and nobody has worked on them before. Each way does each fault once, because 36 different faults say more than twelve three times.

- **A** is Claude Code as it comes, in a new session for each fault, as in part 9.
- **B** is the same with `--effort low`, and with the switch by which Claude Code stores what it read for five minutes and not for an hour, which costs less. L has this switch too. Whoever wants Claude Code to be cheap can have both today, so our way has to be better than this one too.
- **L** is the program above.

## What we expect

| | Expectation | Fails if |
|---|---|---|
| E45 | L reads at least 20 times less than A, over all runs | it is less than 20 |
| E46 | L gets at least as many right as A | it gets fewer |
| E47 | L costs at most a fifth of A | it costs more |
| E48 | L asks at most a fifth as many questions | it asks more |
| E49 | L reads at least 10 times less than B and costs at most a third of it | one of the two isn't so |

These are the marks that we set before we built L, and we leave them where they are. In the practice L was about 3 times cheaper than Claude Code, and it read about 11 times less. So we already doubt E45 and E47. But to be ten times better means to pass marks like these, and a mark that is lowered to what one can reach says nothing.

## What this can't show

The limits of part 9 remain: one program, one language, one small model, and planted faults, most of them in one line. The words with which a fault is told come from the same people as the words in the program, and this helps a ranking by words. Real reports are often worse. A public benchmark still has to follow.

That one asks a model to think harder only after a failure isn't new. A report on a local model that switches modes after a failed test ([2611.38055](https://arxiv.org/abs/2611.38055)) and planning after a failed trial (PaT, ACL 2026) do so. To find the place by a ranking of words before a model is asked is older still. What we ask is how much of an agent's work remains when both are done by a program around one and the same model.

## What came out

*Written on 24 December 2026, after the counted run. All 108 runs finished, on the 36 faults above, each way once. The model was Haiku 5.5. The rows are in [data/less.json](data/less.json), and `python3 study/ten.py data/less.json` prints the table.*

| Means for one fault | Right | Questions | Tokens read | Tokens written | Price | Seconds |
|---|---|---|---|---|---|---|
| A, Claude Code as shipped | 36 of 36 | 13.2 | 522,773 | 6,969 | $0.0159 | 50 |
| B, Claude Code told to think little | 35 of 36 | 10.9 | 366,479 | 5,382 | $0.0098 | 41 |
| L, thinks when it is surprised | 36 of 36 | 3.7 | 84,326 | 7,629 | $0.0085 | 58 |

| | Expectation | What came out |
|---|---|---|
| E45 | L reads at least 20 times less than A | **Fails.** 6.2 times less |
| E46 | L gets at least as many right as A | Holds. 36 and 36 |
| E47 | L costs at most a fifth of A | **Fails.** A little more than half: 1.9 times less |
| E48 | L asks at most a fifth as many questions | **Fails.** 3.6 times fewer |
| E49 | L reads at least 10 times less than B and costs at most a third of it | **Fails.** 4.4 times less read, 1.2 times cheaper |

So the agent isn't ten times better than Claude Code. It repairs as much, reads much less, and costs about half. Against a Claude Code that is set to think little it is hardly cheaper. It also writes more than Claude Code and takes longer.

The mean hides how uneven the runs are. Of one fault the typical (middle) run of L read 25,900 tokens and cost $0.0035, against 390,754 and $0.0128 for A: 15 times less read and 3.7 times cheaper. A few hard faults, in which L began a second and a third conversation, make up most of its cost. We saw this after the run and didn't ask it before, so it shows where to look and nothing more.
