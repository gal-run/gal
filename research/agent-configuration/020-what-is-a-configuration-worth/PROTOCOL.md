# 020. What is a configuration worth?

*Registered 23 December 2026, before any answer was collected. The founder asked for "an equation like E = mc^2 for agentic configurations", found by thought experiments.*

## Two thought experiments

**The locked room.** Somebody tosses a coin to choose left or right and tells nobody. The cleverest mind there can be is right half of the time. With two coins, a quarter. Being clever doesn't
help, because the answer isn't in the room.

**The model that knows everything.** What do you still have to tell it? Only what you decided yourself and nobody could work out. The better the model, the less that is. It never becomes nothing.

## The equation

    P = 2^(-m)        m = needed - received

- **needed**: the bits of a decision that can't be worked out from the task or from what the model knows. One of 16 equally likely options needs 4 bits.
- **received**: the bits about that decision in what the agent received.
- **P**: the best chance, over all agents, that the result is the one that was wanted.

It is a limit. A real agent can do worse, and none can do better. For options that aren't equally likely, `m` is the conditional min-entropy, and the same equation holds. All of this is known in
information theory. The question is whether real agents, with real configuration files, sit on that line.

Without a second try, a control can't raise P. It can keep wrong results out. If it knows `g` more bits, then of what it lets through a share of 2^-(m - g) is right.

## The experiment

- 64 made-up modules in each request. Each has 16 possible codenames. A script draws the right one at random, so it can't be guessed.
- The task lists the 16 codenames of each module and asks for the right one, as JSON. The project's instruction file narrows each to a block of 2^m codenames, for m = 0, 1, 2, 3. For m = 4 it says
  nothing about them. The blocks are fixed halves of halves, so that what is received has exactly 2^(4-m) values.
- **Hidden**: the instruction file names every codename (m = 0), but another file keeps it from arriving: a `CLAUDE.md` beside `AGENTS.md` in Claude Code, an `AGENTS.override.md` in Codex.
- Three models: Claude Haiku 5.5 and Claude Opus 5.6 in Claude Code, GPT-6.3 Astra in Codex. Two requests for each of the six conditions, so 128 answers per condition and model, 36 requests.
- No tools in Claude Code. In Codex the task says to answer without commands. A request in which a command ran, or that gave no readable answer, is repeated once and then counted as missing.

## What I expect

1. For m = 1 to 4, the 95% interval (Wilson) of each model's share includes 2^-m. With 12 intervals, one may miss by chance.
2. For m = 0 each model is right in at least 95%.
3. The stronger model isn't better than the weaker one for m of 1 or more.
4. Hidden gives the same as nothing: the interval includes 1/16.
5. With a gate that knows one more bit, applied to the same answers, the share that is right among those that pass is 2^-(m-1).

## What would show that I'm wrong

A share clearly above the line means a mistake in the experiment, because no agent can be there. A share clearly below it means that agents don't use what they receive, and then the equation is a
limit that doesn't describe them.

## What this can't show

How many bits a real instruction file holds, or how much of them a model already knows. The modules are made up so that the count is exact.

## Repetition, registered after the first result and before the second

*23 December 2026.* In the first run, two of the 12 intervals for m = 1 to 4 missed the limit, and I had allowed for one: Haiku at m = 2 with 33.6% (26.0 to 42.1) against 25%, and Opus at m = 3 with
5.5% (2.7 to 10.9) against 12.5%. By chance alone, two or more would miss in about one run of nine. The first of them lies above the limit, where no agent can be, so it is either chance or a mistake.

We repeat m = 1 to 4 with new random codenames, six requests for each condition and model: 384 answers each, 72 requests. Only the new answers decide:

- All 12 intervals include the limit, at a level that allows for 12 comparisons (99.58% each).
- For each m, the 95% interval of the three models together includes the limit.

If Haiku is above the limit again, the experiment has a leak, and nothing here is published before it is found.
