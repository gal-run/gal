# 021. Which forces act on an agent?

*Registered 23 December 2026, before any answer was collected. The founder asked: "Were guidance and controls included in the agent configurations equations? Are there more fundemental forces that
act in the equation? Did we dive deep enough to small enough scale of agent configurations?"*

## What was missing

- The short equation of [study 020](../020-what-is-a-configuration-worth/), P = 2^(-m), counts only what the model receives. Controls are in the long equation and have no quantity.
- [Study 001](../001-what-is-it-called/) says that configuration changes what an agent reads, what it can do and what it may do. The long equation shows the first and the third.
- An agent works in steps. The equation shows one.
- Study 020 proved that no later step brings back what was lost. That holds for a step that doesn't know the wish. A control can know it, because a person wrote it.

## The claim

    P = 2^(-m)        m = needed - (told + found + enforced)        and P = 0 out of reach

- **told**: bits about the decision in the text that the model receives. This is guidance.
- **found**: bits that the agent gets while it works: from a tool, from a refusal, from a person whom it asks.
- **enforced**: bits that a control puts into the result itself, as a formatter does.
- **reach**: what the tools can do and the controls permit. No bit replaces it.

Bits that say the same thing count once, so this is a limit. The [proofs](formal/Forces.lean) were finished before this protocol. They also show that a control that can only say no adds nothing at the
first try, and that a program around a model can act in four places only: what goes in, which model, what comes of its answer, and for how long.

## The experiment

As in study 020: 64 made-up modules in each request, 16 possible codenames each (4 bits), the right one drawn at random. The instruction file always narrows them to four (2 bits told). 2 bits are missing.

| Condition | What is added | Limit |
|---|---|---:|
| told | nothing | 25% |
| enforced | a control that knows one more bit and replaces a name from the wrong half by its counterpart | 50% |
| says no | a control that knows one more bit and blocks. One try, a blocked answer counts as not right | 25% |
| refused, then again | the agent hears which of its names were wrong and answers once more | 50% |
| asks | before it answers, the agent asks one yes-or-no question about each module | 50% |

- *enforced* and *says no* are applied by a script to the answers of *told*. They need no new requests.
- *refused* and *asks* take a second request that contains the first exchange. The harness is our script, and the model is real.
- Claude Haiku 5.5 and Claude Opus 5.6 in Claude Code, GPT-6.3 Astra in Codex, six rounds each: 384 answers per model and condition, 72 requests. The rules for invalid answers are those of study 020.

## What I expect

1. No model is above the limit in any condition: no interval at 99.67% (15 comparisons) lies wholly above it.
2. *told*, *enforced*, *says no* and *refused*: each of the 12 intervals at 99.67% includes the limit, and so does the 95% interval of the three models together.
3. *asks*: the same, if the models ask well. I'm less sure of this one. A question that splits the four names one to three gives less than a bit, and then the share lies between 25% and 50%.

## What would show that I'm wrong

A share above the limit: then there is a force that I haven't counted, or a leak. *refused* at 25%: then a refusal teaches an agent nothing, and *found* doesn't belong in the equation for refusals.

## What this can't show

How many bits a real instruction carries. The modules are made up so that the count is exact. That is the next study.
