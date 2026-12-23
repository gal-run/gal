# 020. What is a configuration worth?

**P = 2^(-m).** The best chance that an agent does what you want halves with every bit that is missing: what it needed to know, less what arrived. Three models sit on that line. The strongest
does no better than the smallest.

[Protocol](PROTOCOL.md) · [Proofs](formal/Limit.lean) · [Answers](data/answers-again.json) · [Simulation](simulation/) · `bash check.sh`

## The locked room

Somebody tosses a coin to choose left or right and tells nobody. The cleverest mind there can be is right half of the time. With two coins, a quarter. Being clever doesn't help, because the
answer isn't in the room.

## The equation

    P = 2^(-m)        m = needed - received

- **needed**: the bits of a decision that can't be worked out from the task or from what the model knows. One of 16 equally likely options needs 4 bits.
- **received**: the bits about that decision in what the agent received.
- **P**: the best chance, over all agents, that the result is the one that was wanted.

It is a limit for every agent, also for those that don't exist yet, because it assumes nothing about them. [Lean checked](formal/Limit.lean) that no agent is above it, that some agent reaches it,
that no later step brings back what was lost unless it knows the wish itself ([study 021](../021-which-forces-act/) counts what a control can know), that `n` tries raise it at most `n` times, and that a version holds for options that aren't equally likely.

## Real agents

64 made-up modules, 16 possible names for each, drawn at random. The project's instruction file left 2, 4, 8 or all 16 of them open. Each model gave 384 answers for each, without tools.

| Missing bits | The limit | Haiku 5.5 | Opus 5.6 | GPT-6.3 Astra | All three (95% interval) |
|---:|---:|---:|---:|---:|---:|
| 1 | 50% | 52.6% | 50.8% | 53.1% | 52.2% (49.3 to 55.0) |
| 2 | 25% | 22.7% | 25.8% | 25.5% | 24.7% (22.3 to 27.2) |
| 3 | 12.5% | 11.5% | 13.8% | 9.4% | 11.5% (9.8 to 13.5) |
| 4 | 6.25% | 6.0% | 7.6% | 8.6% | 7.4% (6.0 to 9.0) |

With no missing bit, all three were right in 128 of 128. When the same complete file was written and another file kept it from arriving, they were right in 8, 6 and 7 of 128: as if it had
never been written.

**A gate** that knows one more bit was applied to the same answers. Of what it let through, the share that was right was 100%, 47.7%, 23.8% and 14.3%, against 2^-(m - 1) = 100%, 50%, 25% and 12.5%.
So a control doesn't make the agent know more. It makes what comes out more trustworthy, by the same count.

## What it explains

- **Why instruction files often don't help.** Two studies found no general gain in solved tasks. A file that repeats what a model can find in the code adds no bits, so it can't move the limit.
- **Why one sentence can.** In [question 010](../010-configuration-effectiveness/), a rule that nobody could guess, one bit, raised accepted changes from 30 to 68 of 86.
- **What to write.** Only what you decided and nobody could work out.
- **What stays when models get better.** They need fewer bits from us, because they know more. They never need none, as long as there is something that we decide freely.

## Against the protocol

- Expectations 2 and 4 held in the first run. So did 3: the stronger model was never better by more than chance.
- **Expectation 1 failed in the first run.** Two of 12 intervals missed the limit, and we had allowed for one. Haiku was above it at 2 missing bits (33.6%), and Opus below it at 3 (5.5%). We registered a
  repetition with new names before running it, and let only the new answers decide. All 12 intervals and the four of the three models together then include the limit.
- Expectation 5 was registered without a rule for deciding. The first run's gate at 3 missing bits let Opus through at 12.3% (6.1 to 23.2) against 25%. In the repetition all 12 of these intervals
  and the four totals include the limit.

## What this doesn't show

- **The mathematics isn't new.** It is the guessing probability of information theory, and for unequal options `m` is the conditional min-entropy. New is the use for agent configuration, and the test.
- **It is a limit, and not a forecast.** In real work an agent can be far below it, because it misreads, forgets or ignores what it received. Here the task was as easy as it could be.
- **It counts no real instruction.** [Study 022](../022-how-many-bits-does-an-instruction-hold/) does, for those with a closed choice.
- The names are made up. In real projects a model can often guess a convention, and then fewer bits are needed.

## Repeat it

`bash check.sh` counts the stored answers again and checks the proofs. `python3 study/ask.py data/answers-again.json again` asks the models. It takes 72 requests in Claude Code and Codex, signed in.
