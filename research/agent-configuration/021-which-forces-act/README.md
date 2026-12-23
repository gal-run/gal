# 021. Which forces act on an agent?

**Three: what it knows, what it can do and what it may do.** Knowledge can come from the text, from the agent's own work or from a control, and all three count in the same unit, the bit. No amount of it replaces
a tool that is missing.

[Protocol](PROTOCOL.md) · [Proofs](formal/Forces.lean) · [Answers](data/answers.json) · `bash check.sh`

## The question

The founder asked whether guidance and controls are both in the equation, whether more forces act, and whether we went to a small enough scale. They found a gap. P = 2^(-m) of
[study 020](../020-what-is-a-configuration-worth/) counted only the text that the model receives, and that study said that no later step raises it. This is true for a step that doesn't know what you want. A
control can know it, because you wrote it.

## The answer

    P = 2^(-m)        m = needed - (told + found + enforced)        and P = 0 out of reach

| Force | Half of [study 001](../001-what-is-it-called/) | What it does | Example |
|---|---|---|---|
| **told** | guidance | bits in the text that the model receives | "Use pnpm." |
| **found** | tools and controls | bits that the agent gets while it works | a file it opens, a refusal, your answer to its question |
| **enforced** | controls | bits that a control puts into the result | a formatter that sets the quotes |
| **reach** | tools and controls | what can happen at all | no network, no message sent |

[Lean checked](formal/Forces.lean) for every agent and every control:

- The bits add up, and no agent is above the limit. There are cases in which all three add up in full. Bits that say the same thing count once.
- A control that can only say no adds nothing at the first try. Its refusal is an answer, and the agent can learn from it for the next try.
- What is out of reach doesn't happen, however much the agent knows. And within reach the limit of knowledge stays.
- A program around a model can act in four places: what goes in, which model, what comes of its answer, and for how long. Two configurations that agree on the four give the same run, and none of the four is spare.

A control has one property that bits don't show. It can hold for every model, and a text can't ([study 019](../019-what-is-possible/)).

## Real agents

64 made-up modules, 16 possible names each. The instruction file left four of them open, so two bits were missing. Then one more bit was given in different ways. 384 answers for each model and row.

| Way | What the agent had | The limit | Haiku 5.5 | Opus 5.6 | GPT-6.3 Astra | All three (95% interval) |
|---|---|---:|---:|---:|---:|---:|
| **told** | only the text, 2 of 4 bits | 25% | 19.5% | 25.0% | 25.8% | 23.4% (21.1 to 26.0) |
| **enforced** | a control puts one more bit into the result | 50% | 41.1% | 48.4% | 50.8% | 46.8% (43.9 to 49.7) |
| **says no** | the same control can only refuse, one try | 25% | 19.5% | 25.0% | 25.8% | 23.4% (21.1 to 26.0) |
| **refused** | it refuses, and the agent tries again | 50% | 45.3% | 50.8% | 49.7% | 48.6% (45.7 to 51.5) |
| **asks** | the agent asks one yes-or-no question first | 50% | 35.4% | 49.7% | 51.8% | 45.7% (42.8 to 48.5) |

**Nobody is above the limit.** Opus and Astra lie on it in all five rows: a bit is a bit, whether it is told, found or enforced.

**Haiku lies below it, and one can see why.** In one of its six requests, 50 of 64 answers were names that the file had ruled out. The other five had none. And it asked poor questions. Opus and Astra always
asked about two of the four names, which is worth a full bit. Haiku asked about all four in three requests, where the answer is always yes and worth nothing, and about one name in the other three. So a stronger model can't pass the limit, but it wastes less.

## Against the protocol

- Expectation 1 held: no interval lies above the limit.
- **Expectation 2 failed in one row.** For *enforced*, the interval of Haiku and that of the three models together lie below 50%. The row uses the same answers as *told*, with the 50 that ignored the file.
  They come from one request, so the 384 answers aren't independent, and the intervals are narrower than they should be.
- Expectation 3 held for Opus and Astra and not for Haiku. I had said that I was less sure of it.
- One theorem was added after the registration: that all three forces can add up in full.

## What this doesn't show

- **That there are only three forces** is argued and not proved. The proof says that a program around a model has four places to act. That every kind of configuration of [study 002](../002-what-are-the-parts/) acts
  in one of them follows from what a harness is, and nobody has coded the 19 kinds against it.
- The control, the refusals and the answers came from our script and not from a harness. The models are real.
- The names are made up, so that the count is exact. [Study 022](../022-how-many-bits-does-an-instruction-hold/) counts the bits of real instructions.

## Repeat it

`bash check.sh` counts the stored answers again and checks the proofs. `python3 study/ask.py data/new.json` asks the models: 72 requests in Claude Code and Codex, signed in.
