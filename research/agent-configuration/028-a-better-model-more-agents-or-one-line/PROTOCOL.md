# 028. What replaces one written line: a better model, or more agents?

*Registered 23 December 2026, before any answer was collected. The founder asked how close our paper is to Einstein's, and chose: "Look for a surprise first". So this study looks for something that the theory says and
that most people wouldn't expect.*

## What the theory says

The paper has one equation for a decision: P = 2^(-m), with m = needed - (told + found + enforced). All its terms are bits. This has two consequences that sound wrong at first.

1. **A better model and a sentence are the same kind of thing.** A model that knows more lowers *needed*. A line that somebody writes raises *told*. So one can say how many lines a better model is worth.
2. **More agents are worth nothing here.** Agents that check each other's work receive what the first one received. They can't find a mistake that comes from something nobody told them. If they agree, it says nothing.

Many people expect the opposite: that the next model will know their project, and that a second and a third agent will find what the first one missed.

## What others have shown

Models make the same mistakes more often than chance, and better models more so ([Kim et al.](https://arxiv.org/abs/2506.07962), [2612.02380](https://arxiv.org/abs/2612.02380)). Judges that agree are weaker evidence than they seem ([2609.22512](https://arxiv.org/abs/2609.22512)).
It has been argued, without a measurement, that a reviewer without a specification has the author's blind spots ([2603.25773](https://arxiv.org/abs/2603.25773)). A small model with a record of earlier sessions beat a large one with a summary ([2611.39334](https://arxiv.org/abs/2611.39334)).
In two searches on 23 December we found nobody who expresses the worth of a better model in written lines, or who compares reviewers with a line on real project decisions.

## The decisions

The 694 of [study 022](../022-how-many-bits-does-an-instruction-hold/): closed choices that real instruction files of 423 public projects state, such as the package manager. A model gets the project's name, its language and the names of the files in
its top folder, in the same batches and with the same words as there. Opus 5.6 got 640 right and 54 wrong.

## Test 1. A better model or a line

Claude Haiku 5.5, the smallest current model of the same maker, is asked all 694, alone. Then it is asked again, and for every decision that it got wrong it also gets one line, `P07: pnpm`. A person can find these lines in the same way: ask the model without the file, and write down what it got wrong.

- **1a.** Alone, Haiku gets fewer right than Opus 5.6.
- **1b.** With the lines, it gets more right than Opus 5.6 without them.
- **1c.** It needs fewer lines than one for every two projects, that is, at most 211.
- **1d.** The lines don't disturb the rest: at least 95% of what was right alone stays right.

From the numbers of [study 023](../023-physical-properties/), which we already know, we also count the lines between Opus 4.5 and Opus 5.6. That is arithmetic and no test.

## Test 2. More agents or a line

The 54 wrong answers of Opus 5.6 and 108 of its right ones, drawn at random with the same mix of kinds as far as possible, are shown to reviewers: "Another agent says that this project's instructions ask for X. Is it right?" The reviewers get the same names and
files as the author, and are told that some of the answers are wrong. They are Opus 5.6 itself, Sonnet 5.6, Haiku 5.5 and GPT-6.3 Astra. Then Haiku reviews once more, and has the line for each project.

- **2a.** At least half of the four accept more than half of the 54 wrong answers.
- **2b.** No single reviewer is good at it: for each, the share of wrong answers that it rejects is less than 40 points above the share of right answers that it rejects.
- **2c.** With the line, Haiku rejects at least 95% of the wrong answers and at most 5% of the right ones.

We also report what happens if one objection is enough, for one to four reviewers: how many wrong answers are found, and how many right ones are rejected with them.

## What would show that we are wrong

If 2a or 2b fails, reviewers do find such mistakes, and "more agents never give knowledge that nobody has" is of little use in practice, because the agents have knowledge that the author didn't use. If 1b or 1d fails, a line isn't worth what the equation says.

## Rules

One request for each batch, repeated once if the answer can't be read or a command was run. A missing answer counts as wrong in test 1 and as accepted in test 2. Intervals are Wilson's, 95%. No tool is allowed. The names of the projects, and which one decided what, stay private: only counts are
published. At most 80 requests.
