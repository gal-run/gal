# 028. What replaces one written line: a better model, or more agents?

**Neither did.** On 694 real decisions, the smallest model with 131 short lines did better than the best model that we asked without them. When that model was wrong, at least half of four reviewing agents accepted 85.2% of its mistakes. With the line, the smallest agent found 53 of 54 alone.

*Answered 23 December 2026.* [Protocol](PROTOCOL.md), saved before any answer was collected · [Counts](data/summary.json) · `bash check.sh`

## The question

The founder asked how close our paper is to Einstein's papers, and chose to look for a surprise first. The equation of the paper counts what a model knows and what somebody wrote in the same unit, bits. If that is right, one can say how many written lines a better model is worth. And agents that
check each other should add little, because they receive what the first one received. We think that many people expect otherwise. We didn't ask them.

## A better model or a line

The decisions are those of [study 022](../022-how-many-bits-does-an-instruction-hold/): closed choices from the instruction files of 423 public projects, such as the package manager. A model sees the project's name, its language and the names of the files in its top folder.

| | Right, of 694 | |
|---|---:|---|
| Claude Haiku 5.5, alone | 563 | 81.1% (95% interval 78.0% to 83.9%) |
| Claude Opus 5.6, alone | 640 | 92.2% (90.0% to 94.0%) |
| **Claude Haiku 5.5 with 131 lines** | **666** | **96.0% (94.2% to 97.2%)** |

Haiku is the smallest current model of its maker. It got one line for each decision that it had got wrong alone, such as `P07: pnpm`. These lines concern 118 of the 423 projects, and their answers have 632 characters together. Haiku followed 130 of them.

**How many lines is a year of progress?** Study 023 asked five versions of Opus the same. 101 decisions were right only with the newest and not with the oldest. So on these decisions, the way from Opus 4.5 to Opus 5.6 is worth 101 lines, about one for every four projects.

## More agents or a line

Opus 5.6 got 54 decisions wrong. We showed them to reviewers, mixed with 108 of its right answers, and said that some were wrong.

| Reviewer | Wrong answers that it rejected, of 54 | Right answers that it rejected, of 108 |
|---|---:|---:|
| Claude Opus 5.6, the author | 18 (33.3%) | 3 (2.8%) |
| Claude Sonnet 5.6 | 11 (20.4%) | 2 (1.9%) |
| Claude Haiku 5.5 | 20 (37.0%) | 23 (21.3%) |
| GPT-6.3 Astra | 15 (27.8%) | 12 (11.1%) |
| **Claude Haiku 5.5 with the line** | **53 (98.1%)** | **0 (0.0%)** |

- At least half of the four accepted 46 of the 54 mistakes (85.2%, 95% interval 73.4% to 92.3%). All four accepted 23.
- If one objection is enough, more reviewers find more, and they also reject more that is right:

| Reviewers | Mistakes found | Right answers rejected with them |
|---:|---:|---:|
| 1 | 29.6% | 9.3% |
| 2 | 43.5% | 16.0% |
| 3 | 52.3% | 21.5% |
| 4 | 57.4% | 25.9% |

## Against the protocol

All seven expectations held. Two remarks belong to them.

- **1d held only just.** At least 95% of what was right alone should stay right, and 95.2% did (536 of 563). 27 answers changed for the worse. Whether the lines or chance did it we can't say, because we didn't ask a second time without the lines.
- **One sentence of the protocol was too strong.** It said that more agents are worth nothing here, and that their agreement says nothing. The reviewers did find mistakes, and the author found 18 of its own. They knew something that the first answer hadn't used. What the theory says is less: they can't find what none of them knows.

## What this doesn't show

- **The lines come from the answers.** Somebody has to know what is missing. A person can find it in the same way: ask the model without the file, and write down what it got wrong.
- **Only closed choices** about tools and style. A better model is better at many other things, such as finding a fault in a program. That isn't measured here.
- Opus 5.6 with such lines would do better still. We compare with it as it is. It was the best of the models that we asked, and we didn't ask every model that there is.
- The patterns that found the decisions make some errors, and an answer of the model can be right where our record is wrong. Such cases are among the 54, and they make reviewers look worse. The reviewer with the line shows only that it follows the line.
- The reviewers saw names of files and not the files. A reviewer that opens the project finds more, as the author would.
- One run for each question, with four models of two makers.

## What others have shown

[Kim et al.](https://arxiv.org/abs/2506.07962) found that models make the same mistakes more often than chance. [Judges that agree](https://arxiv.org/abs/2609.22512) are weaker evidence than they seem. It has been [argued](https://arxiv.org/abs/2603.25773) that a reviewer without a specification shares the author's blind spots.
A small model with a record of earlier sessions [beat a large one](https://arxiv.org/abs/2611.39334) with a summary. In two searches we found nobody who expresses a better model in written lines, or who compares reviewers with a line on real decisions. A search can miss things.

## Repeat it

`bash check.sh` compares this page with the counts. The answers name projects and aren't published. `study/ask.py` and `study/count.py` do the same on another sample from study 022's `find.py`.
