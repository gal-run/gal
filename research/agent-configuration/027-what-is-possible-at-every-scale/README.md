# 027. How far can agent configuration be scaled, and what are its limits?

*Answered 23 December 2026. The rules and expectations were written down first: [PROTOCOL.md](PROTOCOL.md) and the amendments [1](AMENDMENT-1.md), [2](AMENDMENT-2.md), [3](AMENDMENT-3.md) and [4](AMENDMENT-4.md). Check everything with [check.sh](check.sh).*

## In short

1. **The bottom is one bit, and not machine code.** The smallest difference between two configurations is one outcome for one action at one moment. Machine code is only one way to carry it out.
2. **At the top nothing new appears.** Any number of agents, with any models, equals one agent with one configuration. So what is true of one is true of a company full of them.
3. **We know exactly how many configurations there are,** and almost none of them can ever be written down.
4. **We know what can be promised.** "This never happens" can be promised exactly when it can always be refused. "This will get done" can't be promised for every model, by any configuration.
5. **The file of [study 025](../025-which-file-holds-the-form/) stays as it is.** A shorter way of writing failed our test. What can still be won lies in comparing the file with the project, and the reader does that now.

## The theory on one page

*h* is what happened so far, *g* is the guidance, *c* the controls and *m* the model.

| | Expression | In words |
|---|---|---|
| What it is | configuration = (*g*, *c*) | what goes in, and what comes of the answer |
| One step | *h'* = *c*(*h*, *m*(*g*(*h*))) + *h* | the loop of every harness |
| Smallest part | one value of *g* or *c* at one place | for a rule that permits or refuses: one bit |
| How many | *X*^*T* · *S*^(*O* · *T*), with *T* = 1 + *O* + … + *O*^(*n*−1) | *X* inputs, *O* answers, *S* outcomes, *n* steps |
| How many can be written | 2^*b* | in a file of *b* bits |
| What it is worth | *P* = 2^(−*m*) | the best chance with *m* bits missing |
| Many agents | all together = one agent | with whose turn it is as part of its context |
| Many tries | at most *k* · 2^(−*m*) | with *k* tries, if somebody can tell which one is right |

## Down: from a sentence to one bit

We took one rule, *never read a file in the folder secrets*, and followed it down.

| Scale | The rule there | What one use costs |
|---|---|---|
| Words | a sentence of 9 tokens in the context | about 1.8 × 10^12 operations each time a model reads it, if the model has 10^11 parameters |
| Item | three lines in the file | |
| Program | a comparison of texts | |
| Machine code | 223 instructions, executed one after the other | 5.9 nanoseconds |
| One bit | is this action number 1? 5 instructions, of which one compares | 1.5 nanoseconds |
| Physics | one bit | at least 2.9 × 10^−21 joules to erase it |

This is the whole of the smallest control, as our compiler wrote it:

```
endbr64
xor    %eax,%eax
cmp    $0x1,%edi
sete   %al
ret
```

**Is that the bottom?** For the meaning, yes. We proved that two configurations differ exactly when they differ at one place: another input at one moment, or another outcome for one action at one moment. For a rule that permits or refuses, that is one bit, and there is no half of a bit to decide. Under the machine code there are transistors and electrons. They change what a decision costs, and not what it is.

**What the scale shows.** The same rule costs about eight billion times more operations as a sentence than as a control. The makers don't publish the size of their models, so 10^11 is our assumption. With a model a hundred times smaller it would still be 80 million times. The more important difference isn't the price: the control holds for every model, and the sentence is only a wish. So what must never happen belongs into a control, for both reasons. What only a mind can follow, such as *write for people*, has no machine code and stays a sentence.

## How many configurations are there?

Count the moments at which a model is asked. With *O* possible answers and *n* steps there are *T* = 1 + *O* + … + *O*^(*n*−1) of them. At each one the guidance chooses one of *X* inputs, and the controls choose one of *S* outcomes for each answer. So there are *X*^*T* · *S*^(*O* · *T*). As soon as a model has two possible answers, no two of them are the same to every model. We proved the formula, and we built every configuration for six small cases, ran every model on each, and counted. All six agree, the largest with 1,728.

With real sizes the number is beyond every picture. Take a context of a million tokens, answers of 100 tokens and ten steps. Just to *name* one configuration takes a number of bits that itself has 5,305 digits.

**How many can be written?** A file of *b* bits can say 2^*b* different things and no more, in every format. That is almost nothing beside the number above, and still more than anybody can use. A file of 50 bytes has more possible contents than all the operations that the observable universe can have made since it began, about [10^120](https://arxiv.org/abs/quant-ph/0110141).

**So what are the use cases?** Not a list that can be completed. A use case is a wish about what an agent does, and there are as many as people can describe. What we can say is where each one falls: something that goes in, something that comes of an answer, or something that no configuration can do. The next table draws that line.

## The limits

| What one may want | Possible? | Limit |
|---|---|---|
| Something never happens | **Yes**, exactly when from every good moment there is an outcome that keeps it good, such as a refusal | proved. For programs this is known as a [safety property](https://doi.org/10.1145/353323.353382) |
| The task gets done, whatever the model | **No**, if at every moment there is an answer that doesn't do it | proved. A configuration can make it likely |
| The agent does what you didn't say | Only by chance: at most 2^(−*m*) | proved in [study 020](../020-what-is-a-configuration-worth/) |
| Everything is told at once | At most 17.6 million bits in a context of a million tokens | *N* · log2 *V*, [study 023](../023-physical-properties/) |
| Every possible rule can be written | **No**, in no format | proved in study 023 |
| A rule about the past | Yes. *k* conditions on the past and *a* patterns of actions tell at most 2^*k* · 2^*a* cases apart | proved |
| It is known what a program in a rule does, without running it | **No**, not in general | [Rice, 1953](https://doi.org/10.1090/S0002-9947-1953-0053041-6) |
| An answer from the other side of the Earth | Not under 133 milliseconds | the speed of light, study 023 |

Two limits aren't about configuration but about its surroundings. An agent can only do what its tools can do, and a control only covers what goes through the loop. If somebody else deletes the file, no rule of the agent helps.

## Out and up: many agents

**All of them together are one agent.** Take any number of agents, each with its own guidance, controls and model, and any rule for whose turn it is. Then there is one agent whose run is the same, step by step. Its context also says whose turn it is. This is proved, and nothing is assumed about the models. A subagent, a team of agents, a company and everything that runs in it are the same loop, seen from further away. So the same two halves and five words are enough at every size, and nobody needs another language for a fleet.

What does more give?

- **More tries.** With 10 bits missing, one agent is right at most once in 1,024 times. A thousand agents reach at most 98%, and only if somebody can tell which of them is right. Each missing bit doubles the number that is needed. Telling them the 10 bits costs a sentence.
- **More hands.** Work that can be split goes faster. Work in which each step needs the one before takes as many moments as it has steps, with any number of agents. This is proved.
- **More talk.** If each talks to each, 10 agents have 45 connections and 1,000 have 499,500. A shared configuration needs one for each agent.

What more agents never give is knowledge that nobody has.

## What follows for the file

**Loss can't be zero, and we know why.** A slip and a wish can be the same text. Somebody may really want to guard `secret/*`. If a reader takes the change when it is meant, it takes it when it is a slip. So a good format shows the slips that nobody could mean, and leaves the others to somebody who knows the project.

**So the reader asks the project.** Is there anybody, any action, any place or any program that fits what the item names? If not, it warns. Study 025 found 463 slips of 10,290 that misspell a name and loosen a rule in a file that is right in every format.

| Slips that misspell a name and loosen a rule | All | Get a warning |
|---|---:|---:|
| in the eight files of study 025 | 463 | 446 (96.3%) |
| in four files that this check had never seen | 198 | 198 (100%) |

No right file gets a warning. Of the 17 that stay hidden, 14 misspell the result of an action, such as `fialed*`, and 3 turn a limit of 500 into more than 5,000. The check is `fits_nothing` in [folder.py](../024-one-form-for-every-file/form/folder.py). It warns and doesn't refuse, because a file may come later.

**Shorter isn't better.** In our file 23% of the characters are content, more than in any other format we compared. The choices in the structure of an item need about 10 bits, and the characters around the content are 55. So we tried to write a pattern as one text, `on = "read secrets/*"`:

| | As it is | Shorter |
|---|---:|---:|
| Characters in eight files | 2,507 | 1,992 |
| Slips that loosen a rule without notice | **0** of 10,290 | 17 of 8,255 |
| Items that three models wrote right | **121** of 123 | 112 of 123 |

It fails two of the four conditions that we had registered. `sub: delete` loses its colon and becomes a rule about somebody who doesn't exist. What looks like waste in the file is what makes a slip visible. And a longer file costs nothing at work, because the model never gets the file, only the texts that it says.

**Speed isn't a limit.** To read a file with five items takes 40 microseconds, with a thousand items 6 milliseconds, in Python. A decision among five rules takes 5 nanoseconds as machine code, and among a thousand 1 microsecond. A model needs seconds for an answer.

**Would a format of our own, close to the machine, be better?** We measured what the best possible one could save. We loaded the same items from a binary copy, which needs no reading of text.

| | TOML file | Binary copy | Saved |
|---|---:|---:|---:|
| the eight files of study 025 | 33 to 48 microseconds | 6 microseconds | at most 42 microseconds |
| a thousand items | 5.9 milliseconds | 0.2 milliseconds | 5.7 milliseconds |

That is once for each reading of the file. A model that answers in one second needs over 23,000 times as long as the most that a small file could save. So there is almost nothing to win in the file. And a binary file can't be read by people, compared or repaired, which is what the file is for.

The time is lost somewhere else, at the *door* between the agent and the rule. We let the same five rules decide about one action in four ways:

| The rule is | One action |
|---|---:|
| a new Python process, as with our hook of study 026 | 24 milliseconds |
| a new process of a compiled program | 0.4 milliseconds |
| a function in a Python program that runs already | 4 microseconds |
| a function in machine code | 5 nanoseconds |

So the direct connection to the machine is worth having, and it doesn't need a format. It needs an agent that reads the file itself, or a hook that is a small compiled program.

**And below the query?** Under the text that a model receives lie the numbers into which it turns the text. Instructions have been [compressed](https://arxiv.org/abs/2304.08467) into such numbers, up to 26 times shorter. This needs access to the inside of a model, belongs to that one model, and can't be read by people. It can be made from the file, as a compiled program is made from its source. It can't take the place of the file.

**Two words would be enough, and five are better.** A program for the guidance and a program for the controls can say everything. But nobody can tell in general what a program does without running it. `say`, `set`, `replace` and `decide` with a plain value can be read, compared and checked. So a program is the way out for what the other words can't say, and not the usual way.

| What we want of a file | What the limit allows | Where it stands |
|---|---|---|
| No loss | never zero | no slip of 10,290 loosens a rule unseen, except wrong names. Most of those get a warning |
| Speed | far below a model's answer | 40 microseconds to read |
| Simplicity | two words | two halves, two questions, five words |
| Shortness | about 10 bits for an item, and its content | 55 characters around the content. We keep them, because they show slips |
| Comfort | not a question for mathematics | models write it well. People haven't been asked |

## What is proved

[formal/Limits.lean](formal/Limits.lean), without gaps and with the standard axioms of Lean:

| Theorem | In words |
|---|---|
| `the_smallest_difference`, `controls_are_bits` | the bottom is one value at one place, one bit for a rule |
| `how_many`, `places_are_counted` | the number of configurations |
| `most_cannot_be_written`, `written_at_most` | a file of *b* bits says at most 2^*b* of them |
| `cases_apart` | how many cases *k* conditions and *a* patterns tell apart |
| `many_agents_are_one` | any number of agents equals one |
| `a_chain_takes_its_length` | more agents don't shorten a chain |
| `what_can_be_refused_can_be_enforced`, `what_cannot_be_refused_cannot` | what can be promised |
| `nobody_can_promise_success` | what can't |
| `a_slip_and_a_wish`, `no_slip_unseen_no_small_step` | why loss can't be zero |

## The expectations

- **A2, fewer than 1,000 instructions:** yes, 223.
- **A3, more than a million times as many operations:** yes, 8 × 10^9, with the assumed size.
- **B1, brute force agrees with the formula:** yes, in six of six cases.
- **E2, more than half of our characters aren't content:** yes, 77%.
- **The short pattern:** no. It is 21% shorter and fails on slips and on models.
- **F1, a binary copy loads at least ten times as fast:** no for the eight small files, 5.6 to 7.7 times. Yes for a thousand items, 32 times.
- **F2, it saves less than a thousandth of a one-second answer:** yes, at most 42 microseconds.
- **F3, the start of a process costs more than a thousand times the decision:** yes, more than 90,000 times for a compiled program, and more than five million times for Python.
- **The comparison with the project:** it failed first, with 410 of 463 (88.6%) where 90% was registered. We had forgotten to tell the reader who can act. The second version passed on the same files and on four that it had never seen.

**What did the theory change?** One thing in the reader, the comparison. It also ended the search for a shorter form, and it says that a fleet of agents needs no form of its own.

## What this doesn't show

- The formula counts configurations for runs of a fixed length. Without an end there are endlessly many.
- *Many agents are one* says that the same theory holds. It doesn't say that one real program could do the work as fast.
- Instructions were counted on one processor with one compiler. Another gives other numbers of the same size.
- The operations of a model are a calculation, 2 for each parameter and token ([Kaplan and others](https://arxiv.org/abs/2001.08361)), for the first reading. Makers store what was read before, which makes it cheaper.
- A promise that something never happens holds if the real program carries out its controls. Whether it does is a question for enforcement.
