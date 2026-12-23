# 029. Is one model better than another?

*Registered 23 December 2026, before the new answers were collected and before the public results were opened. After study 028 the founder chose "Look for a bigger surprise", and asked for something that could stand beside special relativity.*

## What everybody assumes

Models have an order. Lists of the best models give it, and people upgrade because of it. If two models get the same instructions, one expects the better one to stay the better one: the same help for both changes nothing about who is ahead.

## What the theory says

An agent's behaviour depends on the model and on the configuration together, F(model)(h) = c(h, model(g(h))). Nobody has ever observed a model without some configuration. Two statements follow. Both are proved in [`formal/`](formal/).

1. **Equivalence.** For every agent, and for every other model, there is a configuration with which the other model does exactly the same. So what an agent does can't tell whether something is known by its model or written in its configuration.
2. **Relativity of the order.** Let A be the decisions that one model gets right, B those of another, and S the decisions that a file states. The same file for both gives A ∪ S and B ∪ S.
   - If B lies within A, no file can put the second model ahead. This order is *absolute*.
   - If the second model gets even one decision right that the first one gets wrong, there is a file, the same for both, that puts it ahead. This order is *relative*.
   - The shortest such file has exactly |A| - |B| + 1 lines: the lead, and one more.
   - Of any number of models, each one that isn't contained in another is the first with some file that all of them get.

Einstein found the same shape for the order of two events: it is absolute if one of them can reach the other, and otherwise it depends on who looks. The likeness is one of form. We don't claim that it is the same law.

## What others have shown

That information sources have only a partial order is Blackwell's theorem of 1953. That a ranking of models changes with the prompt has been measured ([2603.03336](https://arxiv.org/abs/2603.03336)), and so has that several benchmarks can't always be joined into one order ([2602.07593](https://arxiv.org/abs/2602.07593)).
The Blackwell order has been used for the choice of a context ([MDPI, 2026](https://www.mdpi.com/2504-4990/8/10/336)). In five searches on 23 December we found nobody who gives two models *the same* file and reverses their order, who says how long the shortest file is, or who tests it.

## Test 1. The same file for two models

The 694 real decisions of study 022, with the same batches and words. A file is written as teams write it: ask the model, and add a line for everything it got wrong.

| File | Written for | From |
| --- | --- | --- |
| H | Claude Haiku 5.5, the smallest | its answers of study 028 and two new rounds |
| V | Claude Opus 4.5, a year older | its answers of study 023 and one new round |
| O | Claude Opus 5.6, the best that we asked | its answers of study 023 and one new round |

Each file then goes, letter for letter, to two models: H and O to Haiku 5.5 and Opus 5.6, V to Opus 4.5 and Opus 5.6.

**What we know already.** With the old answers alone one can count A ∪ S. With a file for its own mistakes the lower model has 694, and Opus 5.6 has 679 with the lines for Haiku and 678 with those for Opus 4.5. This is arithmetic. It assumes that a line works for both, that it disturbs nothing, and that a model answers the same twice. None of this is certain: in study 028 Haiku lost 27 right answers when it got lines about others. That is more than the 15 on which the order turns, so the test can fail.

- **1a.** With file H, Haiku 5.5 gets more right than Opus 5.6.
- **1b.** With file O, Opus 5.6 gets more right than Haiku 5.5.
- **1c.** With file V, Opus 4.5 gets more right than Opus 5.6. Then an upgrade of the model, with nothing else changed, has made the agent worse.
- **1d.** The rule A ∪ S is right in size: in each of the six cases the count is at most 17 (2.5% of 694) from |A ∪ S|, with A from the model's latest round without a file.

For 1a, 1b and 1c we also compute McNemar's exact test over the decisions that only one of the two gets right. If the direction is right but p is above 0.05, we say *not shown*.

## Test 2. Real programming tasks

SWE-bench Verified has 500 tasks from real projects. Its public records say for each run which tasks were solved. We have seen the names and descriptions of the runs, but not which tasks they solved. We take the 13 models that ran in the same harness of the same version, mini-SWE-agent 2.0.0: 78 pairs.

- **2a.** In none of the 78 pairs did the better model solve everything that the other one solved. So no order among them is absolute.
- **2b.** In at least 90% of the pairs, the lower model solved at least 10 tasks (2%) that the better one didn't.

A run contains chance, and the same model run twice also solves different tasks. So we take the models that ran in this harness twice, in two versions, and count the tasks that only the lower of the two runs solved. The largest of these numbers is our measure of chance. We say in how many of the 78 pairs the lower model is above it. We have no expectation for this number.

This test doesn't give anybody a file. It says whether the condition of the theorem holds in real programming.

## What would show that we are wrong

If 1a and 1c fail, the order of two models is firmer in practice than the theorem says, because lines work less well for some models or disturb what they know. If 2a fails often, real models do lie in one line, and the order is absolute.

## Rules

One request for each batch, repeated once if the answer can't be read or a command was run. A missing answer counts as wrong. No tool is allowed. The names of the projects stay private: only counts are published. At most 200 requests. We stop if the account's weekly limit reaches 95%, and then report what is there.

## Added on the same day, after the first count of test 2

The records gave less than planned. One of the 13 models has no record for each task, and one has a record that says 0 solved tasks, although its description says 69.6%. We leave both out. So there are 11 models and 55 pairs.

2a and 2b held, but the measure of chance was as large as anything we saw: the lower model alone solved at most 32 tasks, and the lower of two runs of *the same model* alone solved up to 33. So these records can't tell a difference between two models from chance. We need a sharper test. We wrote it down here before counting anything with it, and before looking at any answer of test 1.

**Test 3. Does the lower model know something that the better one doesn't?** Take two models with two runs each, and the cases that two of the four runs got right. If the lower model has a smaller or equal chance in *every* case, which is what an absolute order means, then "both runs of the lower one, and none of the better one" can't be more frequent than any of the four mixed patterns, in which each model is right once:

p²(1 - q)² ≤ p(1 - p) q(1 - q) if p ≤ q.

So we count x, the cases where the lower model is right twice and the better one never, and y, the cases of the four mixed patterns. If the order is absolute, x is at most a fifth of x + y on average. A one-sided exact binomial test with 1/5 says whether it is more.

- **3a.** In the 694 real decisions, for Haiku 5.5 and Opus 5.6, and for Opus 4.5 and Opus 5.6 (the last two rounds without a file): p is below 0.05 in both. Then the order of these models is relative.
- **3b.** In the 500 programming tasks, for the five models that ran twice, 10 pairs: p is below 0.005 (0.05 divided by 10) in at least one pair. We are less sure of this one. The help that a project's own habits give is missing there, because the tasks were chosen so that the text says what is wanted.

The lower model of a pair is the one with fewer right answers in its two runs together.

## Added after the first three tests: one last test

**1a and 1c weren't shown.** With the same file for both, Haiku got 682 right and Opus 5.6 got 686 (p = 0.48), and Opus 4.5 got 678 and Opus 5.6 got 684 (p = 0.26). The file took nearly the whole lead away, 73 and 93 decisions, and didn't reverse it. 1b and 1d held, and 3a held. 3b failed: in none of the 10 pairs of programming tasks.

Two numbers explain the failure. The lower model knew only 8 and 10 decisions that Opus 5.6 didn't. And the lines disturbed it: it got 11 and 16 decisions wrong that it had got right in every round alone. The theorem assumes that a line disturbs nothing. So a reversal can only be seen if what the lower model knows alone is clearly more than what the lines disturb.

In our answers there is one such pair, an older large model and a newer small one. Without a file Haiku 5.5 got 566 right and Opus 4.5 got 546. Haiku alone was right in 55 decisions and Opus 4.5 alone in 35, and test 3 gives p = 0.0002 for this pair. We chose the pair because of these numbers.

**Test 4.** Haiku 5.5 and Opus 4.5 both get file H, and both get file V, the same files as before. All four cases are asked anew, in two rounds. For each decision we count how often each model was right, and an exact two-sided sign test runs over the decisions in which one was right more often. The rule A ∪ S predicts 694 against 659 with H, and 671 against 694 with V, less what the lines disturb.

- **4a.** With file H, Haiku 5.5 gets more right than Opus 4.5, with p below 0.05.
- **4b.** With file V, Opus 4.5 gets more right than Haiku 5.5, with p below 0.05.

If both hold, which of the two is better depends on the file that both of them read. If one fails, we say that the reversal wasn't shown with real models. This is the last test of this study, whatever comes out. It takes 144 more requests, and the stop at 95% of the weekly limit stays.
