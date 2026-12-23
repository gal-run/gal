# 023. What are the physical properties of agent configuration?

*Answered 23 December 2026. The rules and expectations were written down before the measurements: [PROTOCOL.md](PROTOCOL.md). Check everything with [check.sh](check.sh).*

## In short

1. **A configuration has exactly two properties: what goes into the model, and what comes of its answer.** Nothing else about it can be observed, whatever the model. The names, the formats and the places of its files are only ways of writing it down. Both are the ends of one thing, a question to the model.
2. **Every harness is one loop with two functions.** Guidance is the first function, and controls are the second. This holds for every program around a model, also for those that nobody has written yet.
3. **An item with three parts can say what every finite agent does: when, on what, then what.** No format can say everything, but one can be built so that new words never make an old agent looser.
4. **The better the model, the less there is to tell it, and a missing decision still costs the same.** Over five versions of Claude Opus, the share of real project decisions that the model guesses right rose at every step, from 80.0% to 92.2%. On made-up decisions with two bits missing, all five stayed at the limit of 25%.
5. **Physics is no obstacle for a very long time.** Today's energy for one prompt is about 10^16 times the least that physics asks for erasing a full context of a million tokens.

## What *physical* means

Two things and nothing more: a property is what can be observed, and bits are physical, so that erasing one costs energy and asking for one costs time. We claim no new physics and no new mathematics. That two machines are the same when their behaviour is the same is known
theory, and what we add is its use for configurations.

## A. Which properties define it

[Properties.lean](formal/Properties.lean), with nothing assumed about the model:

| Theorem | In words |
|---|---|
| `effects_can_be_seen`, `inputs_can_be_seen` | what comes of an answer can always be observed, and what goes in wherever the answer matters |
| `nothing_else_can_be_seen` | two configurations with the same two functions give the same run with every model |
| `same_configuration_iff` | both together: where every answer matters, a configuration *is* these two functions |
| `every_harness_is_this_one` | any program with any state around a model equals the loop with the right two functions |
| `what_fits` | a text of N tokens out of V settles at most N log2 V free yes-or-no decisions |

**Is there something more fundamental than these two?** This was asked on the evening of 23 December, after the results above. Yes: the question to the model. [One.lean](formal/One.lean) doesn't start from guidance and controls. An agent is anything there that makes
behaviour out of a model, and the only assumption is that at each moment nothing about the model counts but its answer to one input.

| Theorem | In words |
|---|---|
| `one_question_has_two_ends` | an agent asks one question at each moment exactly when it is a pair of guidance and controls |
| `the_controls_are_determined`, `the_guidance_is_determined` | the question fixes both: the controls completely, and the guidance wherever the answer matters |
| `two_questions_are_not_one` | an agent that needs two answers at once isn't one step. It is two |
| `one_choice_at_each_moment` | a configuration is one function, which gives each moment a question with all its consequences. There are (X · S^O)^T of them |
| `guidance_can_be_left_by_the_step_before`, `the_first_input_is_needed` | everything but the first input can be moved into the controls: each step leaves what goes in next |
| `no_guidance_removes_an_outcome` | controls can't be moved into the guidance |
| `query_is_enough`, `without_query_no_model_counts` | every agent can be written, for any number of steps, with one operation, the *query*: a question, with what follows from each answer |

**What lies below a property?** In mathematics an axiom, and in computer science a primitive: an operation that isn't built from others. Our primitive is `query(question, what follows)`. The word isn't ours, and neither is the thing. In 1939
[Turing](https://doi.org/10.1112/plms/s2-45.1.161) described a machine that can put a question to an *oracle*, and computer science calls this an oracle query. Agents have been described in this way [several](https://arxiv.org/abs/2610.09243) [times](https://arxiv.org/abs/2608.01464) this year.
That a model is only known by its answers is our axiom now. It is weaker than the one above, which follows from it. [Query.lean](formal/Query.lean) shows why the query is the bottom:

| Theorem | In words |
|---|---|
| `everything_with_a_model_is_queries` | it is enough: whatever is done with a model by looking at finitely many of its answers can be done with queries alone, one after the other |
| `only_the_answers_count` | two models that give the same answers to what is asked lead to the same result |
| `without_a_query_no_model_counts`, `a_query_is_not_built_from_others` | it can't be left out, and it can't be made of operations that don't ask |
| `the_second_place_is_determined`, `the_first_place_is_determined` | it has two places: the question, wherever the answer matters, and what follows from each answer |

**What is a property, and what is a primitive?** Asked on the same evening, when the paper got its title. Until then we used *property* for whatever makes a difference to a run, and a primitive does that too. Now the two are kept apart, and a third kind beside them ([Primitives.lean](formal/Primitives.lean)):

- A **property** is what a configuration has: whatever all equal configurations have in common. Two configurations are equal if they give the same run with every model.
- A **primitive** is what is done, and can't be built from other operations.
- A **state** is what one run has at one moment. [Study 026](../026-where-does-configuration-end/) shows that transcript, context, session and memory are states.

| Theorem | In words |
|---|---|
| `every_property_follows_from_the_two`, `neither_follows_from_the_other` | there are two independent properties, guidance and controls. All others follow from them |
| `how_it_is_written_is_no_property` | the name, the format and the place of a file aren't properties, as soon as another file gives an equal configuration |
| `the_two_changes_are_enough`, `finitely_many_changes_for_work_that_ends` | whoever configures has two primitives, to write one question and to write one consequence. They are enough |
| `questions_change_no_consequence`, `consequences_change_no_question` | neither of the two can be built from the other |

Guidance stands in the first place, and controls in the second. This doesn't give anybody a third thing to set. That a program which asks is a tree of questions is known, and so is the shape, an [interactive program](https://doi.org/10.1007/3-540-44622-2_21) with
[polynomial functors](https://arxiv.org/abs/2312.00990) as its general theory. They have been used for [the abilities of agents](https://arxiv.org/abs/2607.04240) and for [harnesses](https://arxiv.org/abs/2605.12239). What we add is that guidance and controls are the two places.

## B. The simplest harness, and one form for every item

We wrote the loop and its two functions, with Python's standard library only. A configuration is a list of layers, and a layer is a list of items: `when`, `on`, `then`. The nine effects of [study 002](../002-what-are-the-parts/) all ran in it, each as a test:
instructions, path rules, skills, tools, MCP servers, permissions, hooks, sandboxes, settings, subagents and plugins are the same kind of item. [Study 024](../024-one-form-for-every-file/) then tried that first version with all 407 fields of a real agent, found three
things that it couldn't say, and repaired it. The repaired one is in [024/form](../024-one-form-for-every-file/form/), and the first one is in the history of this repository.

[Format.lean](formal/Format.lean) proves what such a form can and can't do:

| Theorem | In words |
|---|---|
| `guidance_can_be_written`, `controls_can_be_written` | for every agent with finitely many events and steps there are items that say exactly what it does |
| `when_is_needed`, `on_is_needed` | without one of these two parts there are rules that can't be said, such as "no network after a secret was read" |
| `no_format_says_everything` | with endlessly many possible actions, every format misses some rule. So an item can also name a program |
| `an_old_reader_is_never_looser` | an agent that doesn't know some words of a configuration never allows more than one that knows them all |
| `a_lower_layer_never_loosens` | a project, a plugin or a stranger can restrict an agent and can't free it |
| `the_new_is_refused` | an action that nobody has thought of is refused until the highest layer names it |
| `order_is_no_matter` | the order of the items doesn't change what is allowed |

The proofs are about the rules, not about the Python text. The tests of 024 connect the two.

## C. What it can contain

[data/scale.json](data/scale.json), from 782 projects of study 014:

| | |
|---|---|
| the largest instruction file of a project, median | 7,047 characters |
| its content after compression, median | 25,424 bits, 44% of its size |
| the most that a million tokens can hold | 17.6 million bits |
| the least energy to erase that much at 300 K (Landauer) | 5.06e-14 J |
| one median text prompt of Gemini, as Google published it | 864 J |
| the distance | 1.7e+16 times, or 54 doublings |
| years to cover it, if computers go on improving as they did | 123 to 140 |
| 30 years of it | 3,000 to 8,800 times better |

So for 30 years the limit isn't what a context can hold or what it costs to hold it. One physical cost does stay: something that the agent has to ask for takes at least the way there and back, up to 133 ms over the surface of the Earth. What it is told or what a control enforces costs no question.

Sources: [Bérut et al., Nature 483](https://arxiv.org/abs/1503.06537v1) for the energy of a bit, [arXiv:2508.15734](https://arxiv.org/abs/2508.15734) for the prompt, [2.29 years](https://link.springer.com/article/10.1007/s10586-024-04767-y) and
[2.6 years](https://en.wikipedia.org/wiki/Koomey%27s_law) for a doubling.

## D. What changes when models get better

[data/age.json](data/age.json). Right answers, with 95% intervals for the real decisions and 99% for the made-up ones:

| Model | 694 real decisions of 423 projects | bits left | made-up decisions, limit 25% |
|---|---:|---:|---:|
| Opus 4.5 | 80.0% (76.8 to 82.8) | 0.32 | 30.7% (22.9 to 39.8) |
| Opus 4.8 | 82.7% (79.7 to 85.3) | 0.27 | 27.6% (20.1 to 36.6) |
| Opus 5 | 86.3% (83.6 to 88.7) | 0.21 | 28.6% (21.1 to 37.7) |
| Opus 5.5 | 88.5% (85.9 to 90.6) | 0.18 | 28.1% (20.6 to 37.1) |
| Opus 5.6 | 92.2% (90.0 to 94.0) | 0.12 | 25.0% (19.8 to 31.1) |

On the same decisions, 101 were right only with 5.6 and 16 only with 4.5 (exact McNemar test, p = 2.9e-16). All three expectations of part C of the protocol held.

**So guidance has two kinds of content, and they age differently.** What a good engineer would guess loses its value with every version. What only you can know keeps it: which of two names is yours, what you decided, what may never happen. No model of the future can guess that better than chance.

## E. What we expect next

Written down on 23 December 2026, before anybody could see it. [predict.py](study/predict.py) draws a straight line through the five versions, on the scale of log odds and with one step for each version.

- The first version of Claude Opus after 5.6 gets 93.4% of the same 694 real decisions right (95% interval 90.8% to 95.3%).
- On made-up decisions with two bits missing, it stays at the limit of 25%.

If its share is below the interval, what one writes down doesn't get old as we say. If it is above the limit on made-up decisions, beyond chance, the theory is wrong. Five points are few, and nobody knows how large the next step will be.

## Has somebody shown this before?

We searched on 23 December and read the nearest papers. De Macedo defines a harness by [four necessary and sufficient conditions](https://arxiv.org/abs/2606.10106), in words. [A study of eleven systems](https://arxiv.org/abs/2609.00006) gives a minimal harness of 90 lines,
as an example. [Structural context modeling](https://arxiv.org/abs/2602.08276) describes the inputs and outputs of agents formally, for comparing designs. [Context Compaction Theory](https://arxiv.org/abs/2608.01326) proves limits for shortening a context. We found nobody who proves
that every harness equals one loop with two functions, or who measures how the value of instructions changes from version to version. A search can miss things.

## What this doesn't show

- Five versions of one maker's model aren't thirty years, and trends of the past needn't go on.
- A newer model may be right because it has seen more of these public projects. That is one way of knowing more, and we can't tell it from the others.
- The compressed size is an upper limit for the content of a file, not its value.
- That items *can* say everything a finite agent does doesn't mean that such a list is short or pleasant to write.
