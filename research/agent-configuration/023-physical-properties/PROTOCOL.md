# 023. What are the physical properties of agent configuration?

*Registered 23 December 2026, before anything below was measured. The proofs and the harness were finished before.*

The founder asked "what's physically possible for agentic configurations to contain, which properties define it and how to best standardize them into a simple harness in the most fundemental, generalistic way", for "30 years
forward or maybe more", and later: "Doesn't it something that has to do with guidance and controls?" and "Is there something deeper and meaninful than guidance and controls".

## What *physical* means here

Two things, and nothing more.

1. **A property is what can be observed.** Two configurations that no run of any model tells apart are the same configuration. This is the rule by which physics decides what is a property and what is only a way of writing it down.
2. **Bits are physical.** Erasing one costs at least kT ln 2 of energy (Landauer), and asking for one costs at least the time that light needs for the way there and back. These are limits for every machine.

We claim no new physics and no new mathematics. That two machines are the same when their behaviour is the same is known theory.

## A. Which properties define it, and what is the simplest harness?

Proved in [formal/Properties.lean](formal/Properties.lean) and tried in a small harness. Not a measurement. *(Added later the same day: the harness went into [study 024](../024-one-form-for-every-file/form/).)*

## B. What can it contain?

Counted by [study/scale.py](study/scale.py) from constants, from published numbers and from the instruction files of the 782 projects of [study 014](../014-how-does-it-reach-everyone/):

- the most that a context of a million tokens can hold, with 200,000 different tokens;
- the size of each project's largest instruction file, and its size after compression (LZMA), as an upper limit for what it holds;
- the smallest energy for erasing these bits at 300 K, against the published energy of one median prompt (0.24 Wh);
- how many years the known improvement of computers would need to get there, at a doubling every 2.29 and every 2.6 years.

*Expected:* the median file compresses to less than half its size, and the distance to the physical limit is more than ten powers of ten.

## C. What changes when models get better, and what doesn't?

By the equation of [021](../021-which-forces-act/), a better model changes how many bits are *needed*, and never what a missing bit costs. Five versions of one model line answer the same questions: Claude Opus 4.5, 4.8, 5, 5.5 and 5.6.

1. **Real instructions.** The 694 decisions of [022](../022-how-many-bits-does-an-instruction-hold/), at the step with the names of the files, with the same words. The answers of Opus 5.6 are those of 022. 18 requests for each of the other four.
2. **Made-up decisions.** The condition *told* of 021: two bits are missing, and the limit is 25%. Three requests, 192 answers, for each of the other four. For 5.6 the 384 answers of 021 count.

*Expected:*

- C1. Opus 5.6 is right about more real instructions than Opus 4.5 (exact McNemar test on the same decisions, p < 0.05). So an instruction of this kind loses value as models get better.
- C2. The share doesn't have to rise at every step. We report all five.
- C3. No version is above 25% by more than its interval at 99% (five comparisons). So the price of a missing bit doesn't age.

*What would show that I'm wrong:* no difference between 4.5 and 5.6 in C1: then guidance of this kind doesn't shrink with better models, at least not over these versions. A version above the limit in C3: then the equation is wrong or the
experiment leaks.

## What this can't show

Five versions of one maker's model aren't thirty years. A newer model may be right because it has seen more of these public projects, which is one way of knowing more. Trends of the past needn't go on.
