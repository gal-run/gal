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
