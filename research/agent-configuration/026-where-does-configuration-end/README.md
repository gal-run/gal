# 026. Where does configuration end, and where does context begin?

*Answered 23 December 2026. The rules and expectations were written down first: [PROTOCOL.md](PROTOCOL.md) and [AMENDMENT-1.md](AMENDMENT-1.md). Check everything with [check.sh](check.sh).*

## In short

1. **Context isn't a part of a configuration. It is what the configuration makes of the history, new at every step.** Configuration is the function, and context is its value: `context = guidance(history)`.
2. **Priming is the first of these values:** what the context holds before anything has happened.
3. **Everything around an agent is in one of four places:** the configuration, the model, the world and the history. This gives a test for what configuration is.
4. **The form needs no compiler.** One small program let Claude Code follow the items as they are: in 3 of 3 runs it did all five things that we tried.
5. **What holds whatever the model does depends only on the controls.** That is the ground for enforcement. What this model does depends on the context too, and that is the ground for context engineering.

## One step of an agent

    x = g(h)            what goes in         g: guidance
    o = m(x)            what the model answers
    h' = c(h, o) + h    what comes of it     c: controls, with the world behind them

*h* is the history, the list of everything that has happened. [Study 023](../023-physical-properties/) proved that every program around a model equals this loop.

| Word | In the loop | Changes in a run? |
|---|---|---|
| **configuration** | the pair (*g*, *c*) | no |
| **context** | *x*, all that the model gets at this step | at every step |
| **priming** | *x* at the first step | it is one value |
| **history** | *h* | grows |
| **memory** | what is kept of the history for a later run | between runs |
| **prompt, task** | an event in *h*, made by a person | |

So the answer to "is it a variable?" is yes: context is a variable, and configuration is the rule that computes it.

A [survey of context engineering](https://arxiv.org/abs/2507.13334) comes to the same place from the other side. It writes the context as *C = A(instructions, knowledge, tools, memory, state, question)* and calls it the task to find the best functions. Its *A* is our *g*: the instructions and tools are inside *g*, and memory, state and question are in *h*.

## What is proved

[formal/Context.lean](formal/Context.lean), with nothing assumed about the model. These proofs are short. Their use is that the words fit together.

| | Theorem | In words |
|---|---|---|
| P1 | `context_is_a_value` | who knows the configuration and the history knows the context |
| P2 | `one_configuration_many_contexts`, `one_context_many_configurations` | neither tells the other |
| P3 | `priming_is_enough`, `only_then`, `same_priming_other_guidance` | the first context shows all of the guidance exactly when nothing in it waits for an event |
| P4 | `guidance_acts_through_context` | guidance has no other way to act |
| P5 | `the_line_is_a_convention` | whether something is a setting or built into the program can't be seen in any run |
| P6 | `to_go_on_is_one_run`, `a_memory_can_be_configuration` | what a run left behind can be given to the next one as history or as configuration, with the same result |
| N1 | `enforced_iff`, `enforcement_needs_only_controls` | a rule holds for all models exactly when no answers lead out of it. The guidance isn't in this condition |
| N2 | `guidance_enforces_nothing` | if some answers break a rule, no text can enforce it |
| N3 | `guidance_can_help` | for the model that you have, the text can make the difference |

## What is configuration, and what isn't?

Four questions, in this order:

1. **Was it there before the run?** What comes later is history.
2. **Does the program use it without the model asking?** What answers an action is the world.
3. **Does changing it change what goes in, or what comes of an answer?** Formally: is there a history where another value gives another *g* or *c*?
4. **Can somebody choose it without building another program or another model?** By P5 this is a convention, and we say so.

Configuration is what gets four times yes.

The protocol had only three. The second question was missing, and the first thing that I put through the test showed it: the project's own code was there before the run, changes what a reading gives, and can be chosen. It would have been configuration. So `AGENTS.md` can be both. It is configuration when the program puts it into the context, and it is a part of the world when the model opens it by itself.

| Thing | Configuration? | Why |
|---|---|---|
| instruction file, rule, output style | yes | guidance |
| skill, saved prompt, `/prime` command | yes | guidance that waits for an event. To call it is an event |
| choice of the model, effort | yes | a setting of what goes in |
| permission, sandbox, hook, limit on the steps | yes | controls |
| the entry of a tool server | yes | it says that there is a tool, and who performs it |
| memory, as the run finds it | yes | it was there before |
| what the run adds to memory | no | history. For the next run it is configuration |
| the prompt, the task | no | history |
| the context, the priming | no | a value of the guidance |
| the result of a tool, an answer of a person | no | history |
| the project's code, the web, the tool server's program | no | the world |
| the weights of the model | no | the model |
| the system prompt that the maker built in | no | the program. One that you add is configuration |
| the colours of the screen, the sign-in, the payment | no | they change neither what goes in nor what comes out |
| a policy of the company | not yet | a decision. The rule that carries it out is configuration |

It fits the count of [study 024](../024-one-form-for-every-file/). All 549 fields that change the agent pass. Three of them are places for memory that the agent can write to, and for these the answer is the first line of the test: what was there at the start. The 120 fields that say which files count pass too, because they change what goes in. In the form they are the list of layers.

## How much of the context is configuration?

[study/first_context.py](study/first_context.py) gave both agents the same made-up project with an instruction file of the usual size, 7,047 characters, one skill and a task of one sentence. No model was asked.

| Characters in the first context | Claude Code 2.1.357 | Codex 0.179.0 |
|---|---:|---:|
| from the maker, about its tools | 53,298 | 17,426 |
| from the maker, everything else | 18,803 | 28,481 |
| from the project's configuration | 7,118 | 7,118 |
| the task | 79 | 79 |
| all | 79,298 | 53,104 |
| **share of the project's configuration** | **9.0%** | **13.4%** |

It is an example and not a rate. It shows that even the first context is mostly not yours, and later steps add only history.

## Does the form need a compiler?

A compiler turns something that has to be computed first into something that can be followed. So we looked for something to compute.

- **C1. Nothing to compute before the run, with one exception by design.** The form has no variables, functions or includes. A value can name a program, and its result depends on the history. So no compiler could compute it earlier.
- **C2. Every word has a place in both agents today.** Fields in the documentation, from study 024:

| | `say` | `set` | `replace` | `perform` | `decide` |
|---|---:|---:|---:|---:|---:|
| Claude Code | 34 | 13 | 11 | 63 | 95 |
| Codex | 23 | 20 | 21 | 60 | 200 |

- **C3. A program inside the agent can follow the items directly.** [study/hook.py](study/hook.py) has about 60 lines. Claude Code calls it when a session starts and before and after each action. It takes every answer from the functions of study 024 and translates nothing. With Claude Haiku 5.5, in three new projects with new random words:

| | with the program | without it |
|---|---:|---:|
| `say`: the model knows the project's codename | 3 of 3 | 0 of 3 |
| `say` with `after`: it learns a word when it has read a test | 3 of 3 | 0 of 3 |
| `decide`: it can't read `secrets/` | 3 of 3 | 0 of 3 |
| `replace`: the file says *final* where the model wrote *draft* | 3 of 3 | 0 of 3 |
| `perform`: a program runs after the file was written | 3 of 3 | 0 of 3 |
| `decide` with `events`: the work ends after two actions | 3 of 3 | |

- **C4. A check before the run is still needed.** The reader refuses a file that was cut or has a part missing, and `left_out` names words that it doesn't know. Neither sees these: a rule that another one always overrides, a program that isn't there, and two texts that contradict each other. The first two can be found without a model.

So the form needs three things: a **reader** that checks the file, something that **follows** it, and, only where an agent has no place for such a program, a **translator** that also returns what it couldn't translate. By proposition 4 of the first paper no translator can do more than the agent allows.

## Context, transcript, session and memory in one form

*Added on 23 December 2026 with [amendment 2](AMENDMENT-2.md), while the form went into the product.*

**What each of them is.** None of the four is a property of a configuration. They are *states*: what one run has at one moment.

| Word | What it is | Worked out from |
|---|---|---|
| transcript | everything that happened so far, in order | nothing else |
| context | what the model receives at this step | the transcript, by the guidance |
| session | a piece of the transcript, from a start to an end that somebody sets | the transcript |
| memory | what is kept of the transcript for the next session | the transcript, by a rule |

| Theorem | In words |
|---|---|
| `a_transcript_is_a_state`, `a_context_is_a_state` | with one configuration, two models can give two of them |
| `what_a_memory_drops_is_lost` | if two pasts leave the same memory, the next session is the same after both, with every model |
| `a_memory_is_enough`, `or_some_model_shows_it` | if guidance and controls do the same with the memory as with the transcript, whatever comes after, nobody can tell that there was a break. Otherwise a model can show it |

**Can they go into the form?** Yes, and they have its words. An event and a pattern are written alike: a rule is an event with some parts left open. An item can look back at the transcript with `after`, `just` and `events`, and a memory is an item that says what is in a file.
Rules and transcript stay in separate files. The rules are shared, and a transcript is private. The agent may write its notes, and with everything in one file it could write its own rules. [Study 030](../030-what-an-agent-is-made-of/) tested this and 18 more use cases.

**Does a program for both agents follow all of it?** The product's `gal follow` does, with the real Claude Code 2.1.357 and Codex 0.179.0 and a script in the place of the model. Every kind of item worked, and in both agents the second session knew what the first had written into `MEMORY.md`. Claude Code and Codex keep a transcript of their own.
They let a program add to the context and not rewrite it.

**Is it fast?** One step of the program, and reading the history in two formats, as the median of 40 runs on a Linux computer:

| Events so far | One step | History as JSON lines | History as TOML |
|---:|---:|---:|---:|
| 0 | 1.4 ms | 0.0 ms | 0.0 ms |
| 1,000 | 2.0 ms | 0.1 ms | 1.6 ms |
| 10,000 | 6.5 ms | 1.3 ms | 19.5 ms |
| 100,000 | 51.2 ms | 12.7 ms | 230.9 ms |

With 10,000 events the reader for TOML takes 15 times as long as one for JSON lines, so the history was stored as lines at first. These are the times of that program. [Study 030](../030-what-an-agent-is-made-of/) then found a better way: a small reader for the form itself is as fast as JSON lines, and the four facts below are kept, so a step takes 1.9 ms at every length up to 100,000 steps.

**How much of the past does a session carry?** Little. What an item says next can be worked out from four small facts about it: whether its `after` was met, whether its `just` is met now, whether the last action still goes on, and how many steps there were. An item that asks a program is the exception. So the file is the rule book of a state machine: the file stays the same, and the state changes.

**Is the program what was proved?** [Follow.lean](formal/Follow.lean) is the rules written a second time, as a program in Lean, and these theorems are about that program:

| Theorem | In words |
|---|---|
| `the_next_state`, `the_state_is_enough` | the small state is enough, and the next one depends only on it and the new event |
| `one_refusal_is_enough` | one refusal is enough, whatever the other items say |
| `another_item_never_loosens`, `order_is_no_matter` | another item never makes anything looser, and the order doesn't matter |
| `a_strange_word_never_loosens` | a word that the reader doesn't know never makes anything looser |

It gives the same answers as `form.py` in the 3,000 cases of study 024, and the same as the product in 2,000 further cases, with actions of several parts and with rules about the text of an action. We also built 131 faults into copies of the product, and its tests noticed all of them ([study/broken.py](study/broken.py)). A review of every line then found eight more things that were wrong, and [Amendment 3](AMENDMENT-3.md) names each one with its correction. Six searches for ways around a rule, and a first use as a stranger would make it, found ninety more things ([Amendment 4](AMENDMENT-4.md)). Since then a real shell judges how the product reads a line: of 15,045 random lines that did what a rule forbids, it let none through ([study/shells.py](study/shells.py)). Later it learned to refuse less in doubt, and to say why. Three more ways around a rule came out then, and none of 6,379 further lines got through ([Amendment 5](AMENDMENT-5.md)).

**What this doesn't show.** The product's source, in Rust, isn't proved. It is compared with a proved program, case by case. How a pattern is matched to a name isn't proved either. Our part has no unsafe code, and this doesn't say it for the libraries that it uses.

**Is a new language needed?** No. The form is a small language already: three parts and five words. [Study 027](../027-what-is-possible-at-every-scale/) followed one rule of it down to machine code.

## The ground for what comes next

| | Configuration | Context engineering | Enforcement |
|---|---|---|---|
| Asks | what was written, and does it arrive? | which *g* is best for this model? | what holds for every model? |
| Formally | the pair (*g*, *c*) | the *g* that makes the runs of *m* best, with \|*g*(*h*)\| at most the size of the window | *S* holds on every path of *c* |
| Depends on the model | no | yes | no |
| Can be proved | yes | only measured | yes, for the program. That a real one is like it has to be tested |

**Missing bits** connect them. A decision with *k* bits is got right with a chance of at most 2^(−*m*), with *m* = *k* − (told + found + enforced). Context engineering works on *told* and *found*, enforcement on *enforced*, and configuration is where both are written down.

## The expectations

- **P1 to P6:** proved. N1 to N3 too.
- **C1, nothing to be evaluated:** almost. A value can name a program.
- **C2, less than half have a place in Codex:** wrong. All five have.
- **C3, `say`, `decide` and `replace` work:** yes, and `perform` too.
- **The test for configuration:** the registered one was too wide. The question about the world repaired it.

## What this doesn't show

- The definitions are ours. A proof shows that they fit together, and not that others use the words like this. Some people call the `/prime` command itself priming.
- The table of things is a judgement, by one AI. Others may put a thing elsewhere, and then the four questions say where we disagree.
- The hook was tried with one agent, one model and one small project. It can't `set` anything and can't perform a tool's work. Starting it takes time at every action. A command or a search can touch any place, and the hook can't see which. So when a configuration restricts something, it asks the person about each of them. Our first version let them through, and a review of the code found that. Whether it holds against a model that looks for a way around it is a question for enforcement.
- The first tests were with Claude Code only. Codex's hooks came with amendment 2.
