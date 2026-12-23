# 022. How many bits does a real instruction hold?

**A short instruction with a closed choice holds about 0.1 to 0.2 bits for today's best models.** We hid 694 real instructions and let two models guess them from the project's name and the names of its files. They were
right in 92.2% and 87.3%. Most of these lines tell a model what it would have guessed anyway.

[Protocol](PROTOCOL.md) · [Counts](data/summary.json) · `bash check.sh`

## The question

The founder asked whether we had gone to a small enough scale. In theory we had: [study 020](../020-what-is-a-configuration-worth/) got down to one bit, and information has nothing smaller. In measurement we had
not. We had counted whole files, and bits only for made-up decisions.

An instruction is worth what an agent couldn't have known without it. If a model guesses it with probability P, then -log2 P bits were missing, and the text adds them.

## What we found

694 decisions in 423 public projects, each with a closed choice that a pattern can find: "Use pnpm", "2 spaces", "120 columns".

| Decision | Found in | Most common choice | Name: Opus 5.6 | Name: GPT-6.3 Astra | Files: Opus 5.6 | Files: GPT-6.3 Astra | Bits left: Opus | Bits left: Astra |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| JavaScript package manager | 284 | 42.3% | 88.0% | 70.1% | 96.5% | 93.0% | 0.05 | 0.11 |
| JavaScript test runner | 169 | 58.6% | 85.2% | 68.6% | 92.3% | 84.0% | 0.12 | 0.25 |
| Python tool | 94 | 71.3% | 88.3% | 74.5% | 92.6% | 90.4% | 0.11 | 0.15 |
| Indentation | 65 | 43.1% | 89.2% | 81.5% | 87.7% | 86.2% | 0.19 | 0.22 |
| Quotes | 41 | 56.1% | 75.6% | 75.6% | 82.9% | 78.0% | 0.27 | 0.36 |
| Line length | 41 | 41.5% | 70.7% | 53.7% | 78.0% | 65.9% | 0.36 | 0.60 |
| **All** | 694 | 51.0% | 85.7% | 70.7% | 92.2% | 87.3% | 0.12 | 0.20 |

*Name*: the model gets the project's name and main language. *Files*: also the names in the top folder. *Bits left*: what the text still has to say after that, on average.

- **What a file name shows needn't be written.** With `pnpm-lock.yaml` in the folder, "use pnpm" adds almost nothing.
- **Quotes and the longest line hold the most**, 0.27 to 0.60 bits. The intervals are wide, and indentation was as easy to guess as a tool.
- **Another model needs other bits.** Opus had to be told less than Astra. By the equation, knowing more changes how much is needed, and never what a missing bit costs.
- **An average hides the exceptions.** About one line in ten is one that the model gets wrong, and that line is worth all its bits. Nobody can tell from the text alone which one it is. One has to ask a model without it.

This may be why two studies found that instruction files don't raise the share of solved tasks in general, and why one sentence can still decide ([010](../010-configuration-effectiveness/)).

## Against the protocol

- Expectation 1 held: with the names of the files, both models are right about the package manager in more than 90%.
- **Expectation 2 failed for indentation**, with 87.7% and 86.2%, and for quotes with Opus (82.9%). I had expected less than 80%. Style is easier to guess than I thought.
- Expectation 3 held: the names of the files never hurt by more than the interval.
- Expectation 4 held: less than one bit over all kinds.
- Not registered: in projects with 100 to 999 stars, which a model is less likely to remember, Opus was right in 88.2% and Astra in 82.4%. In the popular ones it was 93.7% and 89.2%.

## What this doesn't show

- **Only closed choices.** How a module is designed, what a name means or whom to ask has no list of options, and such an instruction can hold many more bits. These are the ones worth writing.
- An agent can open files, and then it finds more. So the bits left are an upper limit for these decisions.
- The projects are public. A private project is not in a model's memory, and its instructions hold more.
- The patterns read what a text names. In a few cases that is a side remark, such as a package manager that only the website uses. Such cases count as wrong guesses and make the bits look larger.
- Quotes and line length have 41 cases each, so their intervals are wide.

## Repeat it

`bash check.sh` compares this page with the counts. The list of projects isn't published, so the guesses can't be counted again from this folder. `study/find.py` and `study/ask.py` do the same on another sample.
