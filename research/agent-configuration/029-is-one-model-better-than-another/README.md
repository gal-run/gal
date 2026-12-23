# 029. Is one model better than another?

**One file can take away nearly the whole lead of a better model, and another file gives it back.** On 694 real decisions Claude Opus 5.6 was 73 ahead of Claude Haiku 5.5. With a file that was written for Haiku, and that both of them read, it was 4 ahead. With a file that was written for Opus,
it was 82 ahead. So how much better a model is isn't a property of the model alone.

**We expected more, and it wasn't shown.** The theory says that the same file for both can also turn the order round. This is proved, if a line disturbs nothing else. With real models we didn't see it clearly in any of three pairs.

*23 December 2026. The rules, the predictions and two additions are in [PROTOCOL.md](PROTOCOL.md). Each was saved before the answers that it speaks of.*

## What is proved

An agent does F(model)(h) = c(h, model(g(h))). [Relative.lean](formal/Relative.lean) has 12 theorems about it:

| Theorem | In words |
|---|---|
| `another_model_can_do_the_same`, `lines_are_enough` | for every agent and every other model there is a configuration with which the other model does the same. If it repeats what it is told, lines are enough |
| `no_property_belongs_to_the_model` | so nothing that one can observe of an agent belongs to its model alone |
| `one_configuration_tells_them_apart` | with a fixed configuration, two models can be told apart |
| `worth_of_a_line` | the same line is worth one decision for a model that didn't know it, and nothing for one that did |
| `absolute`, `absolute_iff` | no file for both can put a model ahead of another exactly if the other gets everything right that it does |
| `at_least_the_lead_and_one`, `the_lead_and_one_is_enough` | otherwise there is such a file, and the shortest has as many lines as the lead has decisions, and one more |
| `each_can_be_first` | of any number of models, each that isn't contained in another is the first with some file that all receive |
| `a_line_moves_one`, `no_more_often_than_a_mixed_pattern` | needed for the length, and for test 3 |

The order theorems assume that a model gets right what it is told, and that a line disturbs nothing else.

## Test 1. The same file for two models

A file has one line for everything that a model got wrong in two or three rounds without it. Then two models received the same file.

| File for both | Lines | Lower model | Opus 5.6 | Lead of Opus 5.6 | McNemar |
|---|---:|---:|---:|---:|---:|
| none, against Haiku 5.5 | 0 | 566 | 639 | 73 | |
| H, written for Haiku 5.5 | 163 | 682 | 686 | 4 | p = 0.48 |
| O, written for Opus 5.6 | 59 | 612 | 694 | 82 | p < 0.00001 |
| none, against Opus 4.5 | 0 | 546 | 639 | 93 | |
| V, written for Opus 4.5 | 170 | 678 | 684 | 6 | p = 0.26 |

- **1a and 1c weren't shown.** We expected the lower model to pass Opus 5.6 with its own file. It came within 4 and 6.
- **1b held.** With the file for Opus, Opus was far ahead.
- **1d held.** The rule A ∪ S gave the count in all six cases to within 17 of 694. The largest differences were 12 and 16, for the two lower models with their own files.

Those 12 and 16 are the reason for the failure. The lines disturbed the lower models: they got 11 and 16 decisions wrong that they had got right in every round without a file. And they had little to set against it. In both rounds, Haiku knew 8 decisions that Opus 5.6 never got, and Opus 4.5 knew 10.

There is a practical side. A team that tries a new model with the file that it wrote for the old one sees very little of the progress: here 6 decisions instead of 93.

## Test 2. Real programming tasks

[SWE-bench](https://github.com/swe-bench/experiments) publishes which of 500 real programming tasks each run solved. Of the 13 models that ran in mini-SWE-agent 2.0.0, 11 had a usable record, which gives 55 pairs.

- **2a held.** In no pair did the better model solve everything that the other one solved.
- **2b held.** In all 55 pairs the lower model solved at least 10 tasks that the better one didn't.
- **But both mean nothing.** The lower model alone solved at most 32 tasks. The lower of two runs of *the same model* alone solved up to 33. Two models differ no more in what they solve than one model differs from itself.

So one run of each model can't tell what a model knows from chance. We needed another test.

## Test 3. Does the lower model know something of its own?

Take two rounds of each model. If the lower one has a smaller or equal chance in every case, then "the lower one right twice, the better one never" is no more frequent than any of the four patterns in which each is right once. This is proved, too.

| Pair | Only the lower one, twice | Mixed, four patterns | p |
|---|---:|---:|---:|
| 694 decisions: Haiku 5.5 and Opus 5.6 | 8 | 2 | 0.00008 |
| 694 decisions: Opus 4.5 and Opus 5.6 | 10 | 0 | < 0.00001 |
| 500 programming tasks: ten pairs together | 38 | 192 | smallest of the ten: 0.25 |

- **3a held.** In the real decisions, the lower models do know something that the best one doesn't. It is little, about 1% of the decisions.
- **3b failed.** In the programming tasks no pair shows it. There, the models are ordered as far as we can see: what a lower one solves reliably, a better one solves, too.

A possible reason is that the two ask for different things. A programming task says what is wanted, and a model has to work it out. A project's decision has to be known. We didn't test this explanation.

## Test 4. An older large model and a newer small one

In our answers there was one pair in which each knows much that the other doesn't: Haiku 5.5 and Opus 4.5. We chose it for this reason, after the failure of test 1, and asked everything anew in two rounds.

| File for both | Haiku 5.5 | Opus 4.5 | Decisions right more often: Haiku, Opus 4.5 | Sign test |
|---|---:|---:|---:|---:|
| H, written for Haiku 5.5 | 680 and 681 | 659 and 657 | 38, 12 | p = 0.0003 |
| V, written for Opus 4.5 | 666 and 673 | 679 and 679 | 14, 25 | p = 0.11 |

- **4a held.** With the file for Haiku, Haiku is ahead.
- **4b wasn't shown.** With the file for Opus 4.5, Opus 4.5 was ahead in both rounds, but not clearly enough for the rule that we had written down.

We had said that the reversal counts as shown only if both hold. So it isn't shown. We had also said that this is the last test, and we keep to it.

## What this means

1. **"How much better?" needs a file in the answer.** The lead of Opus 5.6 over Haiku 5.5 was 73, 4 or 82, depending on what both of them had read.
2. **"Which is better?" mostly doesn't, in what we saw.** The theorem allows a reversal, and the best model came out ahead or level each time. What weaker models know lies nearly inside what it knows.
3. **A file is written for a model.** It holds what that model got wrong. After a change of model, ask again without the file, and compare.

## What this doesn't show

The decisions are closed choices about tools and style. The lines give the answers, so that a model does well with them isn't a surprise. The surprise is in what is left between two models afterwards. All three Claude models come from one maker. GPT-6.3 Astra, in the answers of [study 022](../022-how-many-bits-does-an-instruction-hold/), also knew only 8 to 11 decisions that Opus 5.6 didn't, but we didn't give it a file.
The public runs of the programming tasks used two versions of the harness. Test 3 allows for that, but it can miss small differences. That nothing was found there doesn't prove that nothing is there.

## What others have shown

That sources of information have only a partial order is [Blackwell's](https://doi.org/10.1214/aoms/1177729032) theorem of 1953. That a ranking of models changes with the prompt has been [measured](https://arxiv.org/abs/2603.03336). In five searches we found nobody who gives the same file to two models and asks how their order changes, or how long the shortest file is that turns it round.

## To repeat it

`check.sh` checks the proofs, refuses a wrong statement and compares every number on this page with [data/summary.json](data/summary.json). [ask.py](study/ask.py) asks the models, 324 requests in all, and [count.py](study/count.py) counts. The answers name projects and stay private. The records of the programming tasks are the version of 3 September 2026, commit `40f164d5b8f1`.

## What we expect next

When the next version of Claude Opus after 5.6 comes, it and Opus 4.5 will both read file V. We expect that the new model then keeps less than a quarter of the lead that it has without a file. Written down on 23 December 2026.
