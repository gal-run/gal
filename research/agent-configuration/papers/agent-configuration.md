# Supplement: Everything Behind the Paper

Shay Panuilov · GAL Runtime · shay@gal.run · 27 December 2026 · Version 1.1.0

## Introduction

The paper gives the argument. This supplement gives what stands behind it, in the same order: the theory with its theorems, the form, the comparison with experience, and what follows, with all figures and tables. Then come every question with its answer and the theorems in Lean. After these, the studies are printed in full, with the rules that we wrote down before each of them, and with the proofs.

The two examples with which the paper begins come from the studies. In the documentation, an instruction file, a rule, a skill, a memory and a plugin are five things, and what they carry to the model can be the same sentence. In one agent a *rule* is a text that the model reads, and in another it is a limit on commands ([study 002](../002-what-are-the-parts/)). Of 779 public projects, 279 wrote a prohibition as a text, and only 20 of these also had a control in a shared settings file ([study 014](../014-how-does-it-reach-everyone/)). So the usual view sees five things where there is one, and one thing where there are two. We found no exception among the 1,016 files and fields that two makers document [1, 2].

The paper assumes that an agent learns nothing of its model but its answers. If the number of answers that it looks at has a limit, it can always be written so that it asks one question at a time (Theorem 6). We use the assumption in this form:

> *At each moment an agent asks its model one question, and nothing else about the model has any influence on what the agent does.*

By the question we mean everything that the model receives at this moment, and by the answer everything that it gives back. The mathematics is elementary, and its ingredients are known. What we claim is its use. All 220 theorems are checked by machine.

# Part I. The theory

## 1. What we mean by a property

If we want to say what a configuration is, we first have to be clear about what such a statement means. The files of two projects can look very different and still have the same effect. So it isn't enough to look at files.

All our statements about a configuration are, in the end, statements about what somebody could observe. If I say, for instance, "This project has a rule against reading secrets", I mean something like this: "There is a moment at which the agent asks to read that folder and doesn't get it." If no such moment could ever come, with any model, the statement would mean nothing.

What one can observe of an agent is its *run*: the list of everything that happened, in order. With this we can say what we mean.

> *Two configurations are equal if they give the same run with every model, whatever their files look like. A property of a configuration is whatever all equal configurations have in common.*

So a property shows in what happens, and not in how something is written. That is why we call it *physical*. Whether a rule stands in a file called `SKILL.md` is none, because another file can give the same runs. A *state* is something else: it is what one run has at one moment. A property belongs to all runs of a configuration together, and a state only to one of them.

A *model* is whatever answers. It can be better than any that we know, and it needn't answer the same way twice. We assume only that it keeps nothing from one question to the next, as the models in use don't. If it does remember, as a person does, all earlier questions count as a part of the question.

Physics has decided such questions in this way before. It gave up the idea of absolute rest, because no experiment could show it [3].

## 2. The question and its two ends

Let an agent be anything that turns a model into behaviour. Let $h$ be what happened so far, and let $F(\mathit{model})(h)$ be what the agent does next. We assume no files, no rules and no loop. Our assumption says that for every $h$ there is one input such that two models which answer it in the same way lead to the same behaviour. We call this input $g(h)$.

Now imagine the simplest model that there can be. It gives the same answer $o$ to everything. What the agent does with this model after $h$ we call $c(h, o)$.

Let a real model take its place. It is asked $g(h)$, and it gives some answer $o$. To this one question the simple model gives the same answer. So the agent does the same with both, and this is $c(h, o)$. We have found

$$F(\mathit{model})(h) \;=\; c\bigl(h,\ \mathit{model}(g(h))\bigr).$$

The model stands in the middle. On one side of it is $g$, which makes the question out of what happened so far. On the other side is $c$, which says what follows from each answer. We call $g$ the *guidance* and $c$ the *controls*. We didn't put them into the theory. They came out of it.

**Theorem 1 (one question).** An agent asks its model one question at each moment exactly when it is a pair of guidance and controls. The controls are then determined completely, and the guidance wherever the answer matters.

What the agent does is nearly always an act, and then something answers that isn't the model. We call it the *world* and write $w$. What happened grows by the act $d$ and by what comes back:

$$d \;=\; F(\mathit{model})(h), \qquad h' \;=\; h + (d,\ w(d)).$$

Then the same step begins again with $h'$, and so on until the work is done (Figure 1). So an agent asks two things, the model and the world. Guidance decides what the one is asked, and controls decide what the other is asked. What the model receives is its text and its settings, and the choice between several models is such a setting. An agent that asks several questions takes several steps.

![**Figure 1.** Every harness is this loop. An agent asks the model and the world, and a person writes both questions, in the two blue boxes. The words in brackets are the three words of the file.](figures/loop-wide.svg)

**Theorem 2 (four things and a list).** Guidance, controls, the model and the world decide the whole run, and none of the four can be left out. The world adds no property: if two configurations do the same in one world after every possible past, with every model, they do the same in all. The list of what was asked and what came back is enough to go on from any moment. A clock, chance and other agents need no place of their own, because each is a part of the world ([study 030](../030-what-an-agent-is-made-of/)).

**Theorem 3 (nothing else can be observed).** Two configurations with the same $g$ and the same $c$, wherever a run can come, give the same run with every model. The other way round, if no model can tell two configurations apart, then at every point that a run can reach every answer has the same consequence in both, and the same goes in wherever the answer matters.

One might object that a real program around a model, a *harness* [4], has more than this: files, a memory, tools, helpers, a state that no list shows. But a state is only a summary of the past. If every answer and what came of it are written down, the state can be worked out from them. This leads to the next theorem.

**Theorem 4 (one loop is enough).** Take any program around a model. It may have a state of any kind, such as files, a memory, tools, subagents and the outside world, and any rule for moving on. Then there are two functions $g$ and $c$ with which the loop gives the same run, with every model.

That a machine is known by its behaviour is an old insight about automata [5]. We checked all theorems of this paper with the proof assistant Lean 4 [6]. Appendix B lists them.

**Theorem 5 (two independent properties).** If two configurations have the same $g$ and the same $c$ wherever a run can come, no property of them differs. So every property follows from these two. Neither of the two follows from the other. And if two different files give equal configurations, no property tells which of the files it was.

**What lies below a property?** A property is something that a thing *has*, so nothing of the same kind lies below it. One has to ask how it is made, and then the answer isn't a thing but something that is *done*. In mathematics one ends at an axiom, a statement that one doesn't derive from others. In computer science one ends at a *primitive*, an operation that one doesn't build from others. All computation can be built from making a function and applying it to something [7]. What has to do with a model needs one operation more. Turing described it in 1939: a machine that can put a question to an *oracle*, of which he only said that it can't be a machine [8]. Computer science calls this a *query*:

$$\mathit{query}(x,\ k) \;=\; k(\mathit{model}(x)).$$

It takes a question $x$ and what follows from each answer, $k$. Agents have been described as programs that query an oracle before [9, 10].

**Theorem 6 (the query is the primitive).** Whatever is done with a model by looking at its answers, as long as their number has a limit, can be done with queries alone, one after the other. Two models that give the same answers to what is asked lead to the same result. Without a query, no model makes any difference, and no program that doesn't ask can take the place of one, if a question has two possible answers. A query is determined by its two places: what follows from each answer, and the question wherever the answer matters.

Guidance is what stands in the first place, and controls are what stands in the second. So both can be described by something more fundamental, and nothing else is left to describe.

**Theorem 7 (one operation is enough).** For every agent and every number of steps there is a program made of queries alone that has the same run with every model.

An agent is one operation, repeated. This gives nobody a third thing to set. Who wants to change the operation has to change what stands in one of its two places. This gives whoever configures an agent two primitives.

**Theorem 8 (two primitives of configuring).** Let a step write either one question, what is asked at one moment, or one consequence, what follows from one answer at one moment. Finitely many steps turn a configuration into any other that differs from it in finitely many places. If the model and the world can answer in finitely many ways only, finitely many steps are enough to make it do what any other does, with every model and up to any step that one chooses. Whoever only writes questions never changes a consequence, and whoever only writes consequences never changes a question. So neither can be built from the other.

**Would one end be enough?** Nearly. What goes in at a step can be left there by the step before, and then the guidance only hands it on. The very first input remains, since no step came before it.

**Theorem 9 (one end).** For every agent there is one whose configuration is a first input and controls, and which has the same inputs and the same run with every model. The first input can't be left out. And no guidance can take the place of controls: whatever goes in, everything that the controls permit happens with some model.

This moves the guidance and doesn't remove it, so we go on writing two. The shape is well known. In the theory of programming, an interactive program is a command and, for every response, what follows [11]. Category theory studies such interfaces and the maps between them [12], and an agent's abilities have been described as one [13]. We don't claim the shape. We claim that guidance and controls follow from it, and that nothing else does.

The two examples of the paper are now easy to understand. The five ways to write *We use pnpm here* are all in $g$, and they differ only in the moment at which the sentence goes in. The two ways to write the prohibition lie on different sides of the model: one is in $g$ and the other in $c$. A name such as *rule* or *skill* says nothing about this. And in Figure 1 there is no third box for a future invention, because there is no third place where it could act.

Our first study asked what people write for an agent and what to call it ([study 001](../001-what-is-it-called/)). *Agent configuration*, or *agentic configuration* as in our title, is everything that a person or an organization writes, outside the model's weights and the harness's code, that changes what an agent reads, what it can do or what it may do. The [second study](../002-what-are-the-parts/) sorted the 19 kinds of mechanism that makers document. Each does one or more of nine things to the agent, and reaches it in one of five ways. The loop shows why all of them fit into two boxes.

> **Result 1.** *A configuration is the two ends of a question to the model: what goes in, and what comes of the answer. Every harness, also one that nobody has written yet, is the same loop around them.*

## 3. Where configuration ends, and where context begins

Let $g$ be the guidance and $h$ what happened so far. What the model gets at a step is $x = g(h)$. That is the *context*. So context isn't a third property. It isn't a property at all. It is a *state*: the value of the guidance at this moment, new at every step.

**Table 1.** The words that are often mixed up, and what each is. A *property* belongs to all runs of a configuration together. A *primitive* is something that is done, and that can't be built from other operations. A *state* is what one run has at one moment.

| Word | What it is | In the equation | Kind |
|---|---|---|---|
| Query | one question to the model, with what follows from each answer | $k(\mathit{model}(x))$ | primitive of the agent |
| Writing one question, writing one consequence | the two steps of whoever configures | one place of $g$, one place of $c$ | primitives of configuring |
| Guidance | what is asked, for everything that can have happened | $g$ | property |
| Controls | what follows, for everything that can have happened and every answer | $c$ | property |
| Transcript, or history | everything that was asked so far, with what came back, in order | $h$ | state |
| Context | what the model receives at this step | $x = g(h)$ | state, worked out from the transcript |
| Priming | the first context of a run | $g$ at the start | state |
| Session | a piece of the transcript, from a start to an end that somebody sets | the part of $h$ since the start | state, a part of the transcript |
| Memory | what is kept of the transcript for the next session | $s(h)$ | state, worked out from the transcript |
| Prompt, task | an event that a person made | one entry of $h$ | part of a state |
| Model | whatever answers what the guidance asks | $\mathit{model}$ | none: it is given |
| World | whatever answers what the controls let through: files, the web, a clock, chance, people, other agents | $w$ | none: it is given |
| File, rule, skill, hook, plugin | how a part of $g$ or $c$ is written down | not in it | none: no run shows it |

Guidance is a property only where the answer matters. Where every answer has the same consequence, no run shows what was asked.

A survey of more than a thousand papers on *context engineering* writes the context as a function of instructions, knowledge, tools, memory, state and question, and calls it the task to find the best functions [14]. Its function is our $g$. The instructions and the tools are inside $g$, and memory, state and question are in $h$. People who *prime* a context with a project's knowledge before the work begins [15] choose the first value of $g$.

**Are these all the words?** We didn't want to trust our own list. So we took every field name from ten published schemas: ATIF, Codex, the Agent Client Protocol, the Agents SDK of OpenAI, the Model Context Protocol, Letta, Google's ADK, OpenTelemetry, A2A and LangGraph. They have 2,152 fields with 1,021 different names. Each name got the first kind that fits ([study 030](../030-what-an-agent-is-made-of/)).

**Table 2.** The words of ten systems, sorted.

| Kind | Names | Examples | Where it belongs |
|---|---:|---|---|
| Rule | 304 | `instructions`, `tools`, `approval_policy` | guidance or a control |
| Event | 269 | `tool_call`, `stdout`, `decision` | a query that was made |
| Given | 100 | `os`, `branch`, `context_window` | the model or the world |
| Worked out | 116 | `state`, `memory`, `total_cost_usd` | nowhere, since it can be computed again |
| Label | 232 | `session_id`, `title` | nowhere, since it decides nothing |

No name needed a sixth kind. Two models of different firms sorted, Claude Opus 5.6 with patterns that are published, and GPT-6.3 Astra without knowing what the first had said. They chose the same kind for 64.5% of the names, with a kappa of 0.55, and the second could say "none of these" and never did.

**Everything around an agent is in one of four places:** the configuration, the model, the history or the world. To find the place, ask four questions about a thing:

1. Was it there before the run? What comes later is history.
2. Does the program use it without the model asking? What answers an action is the world.
3. Does changing it change what goes in, or what comes of an answer?
4. Can somebody choose it without building another program or another model?

Configuration is what gets four times yes. An instruction file, a skill, a permission, the choice of the model and the memory that a run finds are configuration. The task, a tool's result and the memory that a run writes are history. The project's code and the web are the world. The same file can be both: `AGENTS.md` is configuration when the program puts it into the context, and world when the model opens it by itself.

The fourth question is a convention, and we can prove that it is one: no run shows whether something is a setting or is built into the program. The others aren't conventions.

**Theorem 10 (context acts, and controls hold).** Guidance has no other way to act than through the context. What holds for every model depends on the controls alone: a rule holds for all models exactly when no sequence of answers leads out of it, and the guidance doesn't appear in this condition. For the model that one has, the guidance can still make the difference.

This gives the subjects that come after this paper their ground. *Context engineering* looks for the guidance that makes one model's runs best. It depends on the model and can only be measured. *Enforcement* asks what holds for every model. It depends on the controls alone, and for the program it can be proved. Configuration is where both are written down.

**Theorem 11 (what a memory has to keep).** Let the next session begin with a memory $s(h)$ in the place of the transcript $h$.

1. If $s(h) = h$, the two sessions are one run, and nothing shows that there was a break.
2. If two transcripts leave the same memory, the next session is the same after both, with every model. So what a memory drops is lost.
3. If guidance and controls do the same with $s(h)$ as with $h$, whatever comes after, the next session goes on as if there had been no break, with every model. If an answer has another consequence with $s(h)$ than with $h$, some model shows it.

So a memory needn't be long. It has to keep what guidance and controls still ask about. The rule $s$ is no third function. A program that keeps something and drops the rest has a state, and by Theorem 4 its $g$ and $c$ contain the rule.

This also settles whether a memory is configuration. For one session, the memory that it finds can stand in the transcript with which it begins or in its configuration, and the run is the same. Over several sessions the memory changes and the configuration doesn't, so there it is a state. The answer depends on where one lets the run begin.

**How much of the first context is yours?** We gave Claude Code and Codex the same made-up project, with an instruction file of the usual size, one skill and a task of one sentence. The project's configuration made up 9.0% of the first context in Claude Code and 13.4% in Codex. Nearly everything else came from the maker, most of it about tools. This is one example and not a rate.

## 4. What a configuration is worth

We now ask what it is worth to have something written down. Imagine a person who chooses left or right by tossing a coin, and tells nobody. The cleverest agent there can be is right half of the time. With two coins, it is right a quarter of the time. Its ability doesn't matter, because the answer isn't there. Many decisions in a project are of this kind: a naming convention, a choice of library, a folder that must stay untouched.

Let such a decision have $2^k$ options that are equally likely, given the task and everything that the model knows. Each option asks for a different result. Let what the agent receives sort them into $2^r$ groups that it can tell apart. Inside a group it receives the same for every option. By our assumption, it then acts in the same way for all of them, and this can be right for one of them at most. So of the $2^k$ cases at most $2^r$ come out right:

$$P \;=\; \frac{2^r}{2^k} \;=\; 2^{-(k-r)}.$$

An agent that leaves something to chance does no better, because an average is never above its best case. If we write $m = k - r$ for the bits that are missing, we have

$$P \;=\; 2^{-m}.$$

> *If $m$ bits of a decision are missing from what an agent receives, it gets this decision right at most with the chance $2^{-m}$.*

What kind of model it is made no difference in this derivation. So we are led to a more general conclusion:

> *The worth of a configuration is measured by what the agent couldn't have known without it.*

**Theorem 12 (the limit).** No agent is right more often than $P$, and some agent reaches it. A later step raises it only if it knows more about the decision than the agent received. With $n$ tries it rises at most $n$ times.

The limit is known in information theory as the guessing probability [16]. If the options aren't equally likely, $m$ is the conditional min-entropy. We don't claim the mathematics. We claim that it is a good measure of a configuration, because it can be put to the test. One only has to make up decisions whose bits one can count, and ask. § 15 does this.

**Three forces.** Text isn't the only way to give an agent a decision. A person can also write it into a control, as with a formatter that sets the quotes. And the agent can find it out while it works, from a file, from a refusal or by asking. The same law counts all three.

**Theorem 13 (bits add up).** Let $t$ bits be told, $f$ found and $e$ enforced. No agent is right more often than $2^{-m}$ with $m = k - (t + f + e)$, and there are cases in which this is reached. Bits that say the same thing count once. A control that can only refuse adds nothing at the first try. Its refusal is an answer, from which the agent can learn for the next.

**Theorem 14 (reach).** What the tools can't do, or the controls don't permit, doesn't happen, however much the agent knows.

So three things act on the result: what an agent knows, what it can do and what it may do. The choice of the model changes $k$, and the number of steps changes $f$. A program around a model has no fifth place to act, since it can only make the input, choose the model, carry out its answer and decide when to stop. Bits don't show one difference: a control can hold for every model, and a text can't.

## 5. From one bit to a company of agents

How small can a configuration get, and how large? We took one rule, *never read a file in the folder secrets*, and followed it down to the machine. Then we went the other way.

![**Figure 2.** The same two functions at every size. The numbers are of one rule on one computer, of 782 public projects, and of a context of a million tokens.](figures/scales-wide.svg)

**Down.** As a sentence the rule has 9 tokens. A model with $10^{11}$ parameters does about $1.8 \times 10^{12}$ operations to read them, at two for each parameter and token [17]. As a control it is a comparison of texts. Compiled, it took our processor 223 instructions and 5.9 nanoseconds to refuse the file. That is eight billion times less. The makers don't publish the size of their models, so the number of parameters is our assumption. With a hundredth of it, the factor is still 80 million.

The smallest control there is has five instructions, and only one of them compares:

```
endbr64
xor    %eax,%eax
cmp    $0x1,%edi
sete   %al
ret
```

**Theorem 15 (the bottom).** Two configurations differ exactly when they differ at one place: another input at one moment, or another outcome for one answer at one moment. For a rule that permits or refuses, this is one bit.

So the bottom is a bit, and not machine code. Below machine code there are transistors and electrons. They change what a decision costs, and not what it is. The physical cost has a floor of its own. To erase one bit takes at least $2.9 \times 10^{-21}$ joules at room temperature [18], which has been measured [19].

**How many are there?** Let a model have $O$ possible answers, and let a run have $n$ steps. The model is asked at $T = 1 + O + \dots + O^{n-1}$ different points. At each, the guidance picks one of $X$ inputs, and the controls pick one of $S$ outcomes for every answer.

**Theorem 16 (the number of configurations).** There are exactly

$$X^{T} \cdot S^{\,O \cdot T}$$

configurations. A file of $b$ bits says at most $2^{b}$ of them, in every format.

We also built every configuration for six small cases, ran every model on each and counted those that differ in some run. The count was the formula each time, 1,728 in the largest. The number is also $(X \cdot S^{O})^{T}$, which is one choice at each point: a question with its consequences. With real sizes it can't be pictured. For a context of a million tokens, answers of 100 tokens and ten steps, the number of bits that it takes to *name* one configuration has 5,305 digits itself. Nearly all of them can never be written down. And what can be written is still more than enough: a file of 50 bytes has more possible contents than the observable universe can have made operations since it began, about $10^{120}$ [20].

So the use cases of agents aren't a list that somebody can complete. There are as many as people can describe. What we can give is the line around them, in the next section.

**How much fits?** In our 782 public projects the largest instruction file had 7,047 characters at the median, which compress to 25,424 bits. A context of a million tokens holds at most 17.6 million bits, about 700 times as much. To erase it all would cost at least $5 \times 10^{-14}$ joules. One median text prompt of a large service takes 864 joules [21], which is $10^{16}$ times more. At the pace of recent years, with a doubling of efficiency every 2.29 years [22], computers would need about 123 years to get there. So physics doesn't limit what a configuration can hold, for a very long time. One physical cost stays. When an agent has to ask, the question must travel, and to the other side of the Earth and back takes at least 133 milliseconds. What it was told, or what a control enforces, needs no question.

**Out.** Many agents can work side by side, call one another and answer to other agents. Is that something new?

**Theorem 17 (many agents are one).** Take any number of agents, each with its own guidance, controls and model, and any rule for whose turn it is. There is one agent whose run is the same, step by step. Its context also says whose turn it is, and its model answers as the model of that one does.

So everything in this paper that holds for one agent holds for a team of them, for a company, and for everything that runs in it. Nobody needs another language for a fleet. More agents do give two things. They give more tries: with $k$ tries the best chance is at most $k \cdot 2^{-m}$, and it helps only if somebody can tell which try is right. With 10 bits missing, a thousand agents reach at most 98%, and telling one of them the 10 bits costs a sentence. And they give more hands, for work that can be split. A chain of $D$ steps, in which each needs the one before, takes at least $D$ steps with any number of agents. What more agents never give is knowledge that nobody has.

> **Result 2.** Configuration has the same two parts at every size. The smallest is one bit, and at the top nothing new appears.

## 6. What can be promised, and what can't

**Theorem 18 (what never happens).** If from every good moment there is an outcome that keeps it good, there are controls that keep every run good, with every model and every guidance. If some good moment has no such outcome, no controls can do it from there.

A refusal is nearly always such an outcome. So *this never happens* can be promised for everything that the agent itself would have to do. For programs this is known: a monitor that watches what a program did can enforce exactly the so-called safety properties [23].

**Theorem 19 (what can't be promised).** Take any configuration. If at every moment there is an answer with which the task stays unfinished, there is a model with which it is never finished.

A configuration can make success likely. It can't guarantee it for every model.

People wish for more than these two. We collected what the best configuration would do for somebody and asked which wishes can come true at all ([study 019](../019-what-is-possible/)). One elementary law answers most of them: something can be recovered exactly when what was kept still tells the cases apart.

**Table 3.** What people may want of a configuration, and whether it is possible.

| Wish | Possible? |
|---|---|
| Something never happens | Yes, exactly when it can always be refused |
| The task gets done, whatever the model | No |
| The agent does what you didn't say | Only by chance, at most $2^{-m}$ |
| To write once and share it with every agent | Exactly when no two agents read the same place and should get different text. Always, when all should get the same |
| To see clearly what an agent received | Never from the files alone. Always with a receipt from the agent itself |
| To change it, and to go back | When the old state is kept |
| To move to another agent and lose nothing | Only when the new agent can receive everything that the old one did. No tool can repair this. It can say what is lost |
| To be certain that a change helped | Not before every task was tried. One can make it likely |
| To leave out what isn't needed | For the changes that one names first |
| To keep a tool simple | It has to keep three things: what was meant, what arrived and what was there before |
| A form that can say everything | No form can (Theorem 21). An item can name a program for the rest |
| To know what a program in a rule does without running it | Not in general [24]. So a program is the way out, and not the usual way |

Two limits lie around the configuration and not in it. An agent can only do what its tools can do. And a control only covers what goes through the loop: if somebody else deletes the file, no rule of the agent helps.

# Part II. The form

## 7. One form for everything

If all configuration is two functions of the past, one form can hold it. An *item* says when it applies, on which action, and what happens then:

- `when`: what has happened? After an event, just now, after so many events, or when a program says yes.
- `on`: which action, and whose? Without this part, the item acts before the model answers.
- `then`: one of five words.

**Table 4.** The five words, and what each does in the two places.

| Word | Before the model answers | On an action |
|---|---|---|
| `say` | a text goes in | a text goes back with the result |
| `set` | settings of the model | settings of whoever performs it |
| `replace` | changes what goes in | changes the action |
| `perform` | a program runs now | a program performs it |
| `decide` | does the loop go on? | does it happen? allow, ask or deny |

A project, a plugin, a company and a person each have a list of items, called a *layer*. A configuration is a list of layers, the highest rank first. Table 5 shows how today's parts look in it. No list of single actions can say the last row, because it looks back.

**Table 5.** What people write today, as items.

| Today | when | on | then |
|---|---|---|---|
| `AGENTS.md` | always | | `say` its text |
| a path rule | after reading `test/*` | | `say` its text |
| a permission | always | read `secrets/*` | `decide` deny |
| a formatting hook | always | write | `perform` it |
| a tool server | always | what it offers | `perform` it |
| compaction | after many events | | `replace` text |
| a step limit | after many events | | `decide` deny |
| a rule that looks back | after reading `customers/*` | send | `decide` ask |

In a file, it looks like this. `[[guidance]]` and `[[control]]` name the half, `when` and `then` are left out because their words can't be confused, and the last line shows that nothing was cut off (§ 9):

```toml
[[guidance]]
say = "Use pnpm."

[[guidance]]
after = { effect = "read", target = "test/*" }
say = "The tests are slow. Run one at a time."

[[control]]
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[[control]]
after = { effect = "read", target = "customers/*" }
on = { effect = "send" }
decide = "ask"

[[control]]
on = { effect = "search" }
perform = "web-search"

[end]
```

Nobody has to rewrite an `AGENTS.md` or a skill for this. Each is already an item: a text, and when to say it.

What can such a form do, for good? Four more statements are proved.

**Theorem 20 (enough for every finite agent).** For every agent with finitely many events and steps there is a list of items that says exactly what goes in and what comes of each answer. Without `when`, or without `on`, some rules can't be said.

**Theorem 21 (no form is enough for everything).** With endlessly many possible actions, every form misses some rule. This holds for each form that will ever be proposed. It has one remedy: an item can name a program that decides.

**Theorem 22 (safe with new words).** A reader that doesn't know some words of a configuration can be built so that it never allows more than one that knows them all. An action that nobody has thought of is refused until the highest layer names it.

**Theorem 23 (safe with strangers).** An added item in a lower layer can restrict the agent and can't free it. The order of the items doesn't matter.

Theorems 22 and 23 hold under rules that a harness has to keep: the strictest decision wins, only the highest layer can allow, and what a reader doesn't understand counts as a no. They answer how a form can last. It can't foresee every property, but it can stay safe when one appears.

We wrote the loop, its two functions and the form in Python, in [one file](../024-one-form-for-every-file/form/form.py) of 161 lines with the standard library only. 43 tests run one example of each kind of file through it, and attack it.

## 8. Two real agents

A form is easy to praise and hard to test, so we looked for a field that doesn't fit. We listed every documented file and field of Claude Code, wrote down the rules for sorting them, and asked of each: does it change what the agent does, and if so, which word says it? A field that needs a word of its own would have refuted the idea.

Our first version of the form failed. Of the 221 fields of Claude Code that change the agent, 43 couldn't be said. There were only three reasons: rules about somebody other than the model, things that start by themselves, and changes of what goes in. After the repair the form had five words where it had six before.

Then we kept its parts and words fixed and turned to Codex, which another company makes. **All 328 of its fields that change the agent fit, and no part or word was added** (Table 6). We did correct one condition in that time: `just` had missed what the harness itself does. A review found it, and no field of Codex had asked for it. Four things looked as if they needed something new: a second model that approves actions, a token budget with a reminder, a goal that keeps the agent going, and a command in the background. Each of them runs in our tests with the same words.

**Table 6.** The documented files and fields of two agents, read on 23 December 2026.

| | Claude Code | Codex | Both |
|---|---:|---:|---:|
| **All** | 407 | 609 | 1,016 |
| Which files count, and in which rank | 51 | 69 | 120 |
| How the program runs, signs in or is paid | 49 | 137 | 186 |
| Only what a person sees | 64 | 57 | 121 |
| A name, a comment, or nothing any more | 22 | 18 | 40 |
| **What the agent does** | 221 | 328 | 549 |
| said with `decide` | 95 | 200 | 295 |
| said with `perform` | 63 | 60 | 123 |
| said with `say` | 34 | 23 | 57 |
| said with `set` | 13 | 20 | 33 |
| said with `replace` | 11 | 21 | 32 |
| only a condition, `when` | 5 | 4 | 9 |

A second model sorted all fields again from the name and the first words of the documentation. On whether a field changes the agent, it agreed in 91.2% of the cases for Claude Code (Cohen's κ 0.82) and in 88.0% for Codex (κ 0.76). It put 24 and 46 other fields into this class. We looked at each, and none needs a further word.

More than half of the fields that change an agent, 295 of 549, decide whether something happens. Only 57 are texts. Counted by fields, configuration is more about what may happen than about what an agent is told.

**What works today.** No agent reads this form by itself. But one file can serve both agents today. `gal apply` writes each agent's own files from it, as far as they go. What they have no words for, a small program does, which the agent starts at every action. The real Claude Code and the real Codex followed every item that we gave them in this way, and when something went wrong on purpose, they refused. What an agent can't follow, the program names. A tool server, for instance, isn't carried to Codex yet ([study 026](../026-where-does-configuration-end/)).

One detail shows why agents have to be tested and not only read about. Since version 0.176, Codex tells its model the names of skills and not their descriptions, unless a setting changes it. We gave it a task that belonged to one of six skills, eight times each. When the skill's name said the task, Codex used it in 8 of 8 tries with and without the description. When the name didn't, it used it in 8 of 8 tries with the description and in 2 of 8 without.

> **Result 3.** Three parts and five words hold all 549 documented fields with which two makers let people change an agent.

## 9. The file

The form says what an item means. It still has to be written down. We asked whether a file format exists that can hold it, or whether one has to be invented ([study 025](../025-which-file-holds-the-form/)).

**All formats.** The list by which GitHub recognizes files has 869 languages [25]. We added eight configuration languages that it doesn't have and put all 877 through five questions (Table 7).

**Table 7.** Five questions, and how many formats leave at each.

| Question | Leave here | For example |
|---|---:|---|
| Is it for data or settings in general? | 830 | programs, pages, drawings |
| Can it hold names, lists, texts and numbers inside each other? | 13 | INI, XML, Markdown |
| Does reading it always end, without running anything? | 10 | CUE, Dhall, Nix |
| Can people write comments? | 2 | JSON, TOON |
| Is it described, with a maintained reader in four languages? | 17 | JSON5, HCL |
| **Left** | **5** | **TOML, YAML, JSON with Comments, KDL, Amazon Ion** |

**What a slip does.** We wrote eight configurations in each format and made every small slip in them: a character deleted, doubled or swapped, a line deleted, doubled or moved, and the file cut at any place. Then we asked whether something was allowed now that had been refused before, without anybody noticing. In plain TOML, 55 of 10,470 slips did that. Most were cuts: the first half of a TOML file is a good TOML file, and the rules in the other half are gone. We proved that this is so in every format in which items can simply follow one another, and that a mark at the end shows every cut. With a last line, `[end]`, TOML had 1 such slip in 10,726, and the others were too close to tell apart. When the file also names its two halves, `[[guidance]]` and `[[control]]`, there was none in 10,290, because a rule that lost its `on` is seen.

**Why TOML.** Of 1,300 real instruction texts, 1,297 fit into TOML and YAML without a changed character, 1,289 into KDL, 1,016 into Amazon Ion and 114 into JSON. YAML has another weakness. Of our eight files, written as people write YAML, five readers agree on none. TOML was described by Tom Preston-Werner in 2013 [26], and Codex uses it for its settings.

So the file is TOML 1.0, with the two halves and the last line. The form is called *GAL*, for *governing agentic layer*, and its files end in `.gal`. The texts themselves stay where they are, in Markdown. Three models wrote 121 of 123 items right in this file, after a page of explanation. An earlier benchmark had found that models write TOML badly [27]. These don't.

**Theorem 24 (the format is no matter).** A configuration can be moved from any format that can hold it to any other and back, and it is the same configuration. Sorting its items into two halves loses nothing either.

This answers which standard we pursue. It is the meaning: two halves, two questions and five words. TOML is the best place that we found for it today, and not a part of it.

**What happened, in the same form.** A rule can look back, so something has to be kept of what happened. A query has the words of a pattern, and so a third word is enough:

```toml
[[query]]
by = "model"
effect = "read"
target = "customers/a.csv"
allowed = true
```

Copy `effect` and `target` into a rule, and it is a rule about this step.

Where should it lie? We put four ways through 19 use cases, with real files, real git and programs that write at the same time ([study 030](../030-what-an-agent-is-made-of/)).

**Table 8.** Four ways to keep the rules and what happened.

| Way | Cases that hold, of 19 | What fails |
|---|---:|---|
| everything in one file | 13 | an editor drops steps, the agent's notes lie beside its rules, passwords get into git, conflicts in a team, a closed folder, no word for cost |
| **two files, both `.gal`** | **18** | no word for cost |
| two files, JSON lines for what happened | 18 | no word for cost |
| two files, ATIF for what happened | 18 | a rule knows none of its words |

Three ways are equal, and the rule for this case was written down before: the one with fewer forms to read wins. ATIF is made for "benchmark evaluation, debugging, visualization, Supervised Fine-Tuning (SFT), and Reinforcement Learning (RL)" [28]. It can hold everything that our rules ask for, which we hadn't expected.

**The result depends on one choice.** In a first run ATIF had won, because other tools can read it. We then added the cases on enforcement and on contexts, and stopped counting this one. Both changes were made with the first results in sight. Whoever counts it gets ATIF.

**Does it slow the agent down?** Not with its length. Four small facts for each rule are enough to go on. When they are kept, a step takes 2.0 ms after 10,000 steps and 1.9 ms after 100,000. Before that it was 6.5 ms and 51.2 ms. When a rule changes, everything is read again, once: 9.2 ms after 10,000 steps.

**Could the file be better still?** The limits say where to look ([study 027](../027-what-is-possible-at-every-scale/)). A slip and a wish can be the same text, because somebody may really want to guard `secret/*`. So no format can refuse all slips. But the project can tell: does anything fit what the item names? Our reader now asks this. Of the 463 slips that misspell a name and loosen a rule, 446 get a warning, and 198 of 198 in four files that it had never seen. We also tried to make the file shorter, because only 23% of its characters are content. With a pattern as one text, `on = "read secrets/*"`, the files were 21% shorter. But 17 of 8,255 slips now loosened a rule unseen, and models wrote only 112 of 123 items right. The characters that look like waste are the ones that make a slip visible. And length costs nothing at work, because the model gets only the texts that the file says, and never the file.

**Would one of our own be faster?** Hardly. A binary copy of the same items, which needs no reading of text, loads in 6 microseconds, and the TOML file in 33 to 48 ([study 027](../027-what-is-possible-at-every-scale/)). The time is lost at the door between the agent and the rule. A hook starts a new program for each action. Our first one was written in Python and took 24 milliseconds, and the one that we ship takes 1.8. A function in a program that runs already takes 4 microseconds for the same decision, and in machine code 5 nanoseconds. So an agent that reads the file itself would be some hundred times faster than our hook, with the same file.

**Does it need a compiler?** A compiler works out something in advance. In this form there is nothing to work out before the run: no variables, no functions, no includes. It needs a *reader* that checks the file, a small program that *follows* the items, and a *translator* only where an agent has no place for such a program. We tried the second in Claude Code, with a hook of about 60 lines that translates nothing ([study 026](../026-where-does-configuration-end/)). In 3 of 3 projects the agent did what each of four words said, `say`, `replace`, `perform` and `decide`, and in 0 of 3 without the hook. The fifth, `set`, can't be reached from a hook, and `gal apply` writes it into the agent's own settings.

> **Result 4.** No new file format is needed. What had to be found is the meaning, and TOML with one more line can hold it safely.

# Part III. Comparison with experience

## 10. From a written file to an agent that acts

Whether the theory helps anybody is a question that only experience can answer. A team keeps its rules in `AGENTS.md`, an open format that many agents read [29]. One developer adds a `CLAUDE.md` with two lines about their own setup. From then on, Claude Code reads the two lines and no longer reads `AGENTS.md`. It gives no warning. The rules are still in the project, still reviewed and still kept up to date. They are written, but not read.

Files like these are now common. Studies have described their content [30, 31, 32], the mechanisms around them [33], their mistakes [34] and how they age [35]. Others have measured whether they help [36, 37] and whether models follow them [38, 39]. We ask what comes before all of this: does the text arrive?

The loop has a step that is easy to overlook. The guidance has to reach the model, and the program around it decides whether it does. For one step of work on a task $t$ with the configuration $c$ we write

$$\mathit{result}(c,t) \;=\; \mathit{control}_{c}\bigl(\,\mathit{model}(\mathit{received}(c),\,t)\,\bigr).$$

The configuration appears twice, once for each half. Inside is the guidance: the text that the model receives. Outside are the controls: what the harness permits, whatever the model proposes. This gives three separate questions. Does the text arrive (*received*)? Does the model act on it (*model*)? Does a rule hold against the model (*control*)? This part answers the first. Figure 3 shows where it stands between the others. The equation shows one step of work. An agent repeats it, and what a step brings about can be part of what the next one receives.

![**Figure 3.** From a written file to an agent that acts on it. Part III measures the two steps in the middle. Percentages are of the 656 projects with an `AGENTS.md`.](figures/steps-wide.svg)

The equation defines the parts. It doesn't predict what a model will do. Four consequences hold for every agent and every model.

**Theorem 25 (arrival comes first).** If two configurations are received as the same text, every model proposes the same for both. What doesn't arrive can't matter inside.

**Theorem 26 (files don't tell).** If two agents receive different text from the same project, no check that sees only the project's files is right about both. A check that also knows something about the agent, such as its name and version, can be right about all agents exactly when agents that look the same to it receive the same.

**Theorem 27 (a receipt is enough).** A record of what an agent received answers the question for every agent, including later versions.

**Theorem 28 (loss in a move).** The files can be rearranged for another agent without loss exactly when that agent can receive everything that the first one received. No migration tool can change that.

The proofs are short. Their use is to say which kind of evidence can answer which question. We therefore read what agents send, and use documentation only as a hypothesis.

## 11. Questions and method

Does it arrive in practice? We ask five questions:

- **RQ1.** What do coding agents say they read?
- **RQ2.** What do they receive from the same files?
- **RQ3.** How often is text lost in real projects?
- **RQ4.** Does the loss matter, and do people report it?
- **RQ5.** Can it be detected without asking a model?

**Table 9.** The data behind each question. All were collected in December 2026.

| Question | Unit | Size | How it was measured |
|---|---|---|---|
| RQ1 | agents × kinds of file | 27 × 8 | two AI coders read the makers' documentation, with adjudication |
| RQ2 | agents × file layouts × folders | 6 × 128 × 4 | the first request or the shipped loader of each agent |
| RQ3 | public projects | 782 | the input that Claude Code and Codex prepare for their model |
| RQ4 | answers of three models | 10,368 | made-up decisions with a known number of missing bits |
| RQ4 | real instructions | 694 | two models guess the hidden text |
| RQ4 | paired tasks | 86 | the project's tests and a required answer format |
| RQ4 | problem reports from 16 trackers | 320 | random sample per tracker, sorted by topic |
| RQ5 | files × agents | 1,728 | our program's answer against the real agent |
| RQ5 | planted faults | 12 | three diagnostic programs on the same projects |

**Agents.** The panel of 27 was fixed in our first study by a written rule and doesn't represent market share. RQ3 and RQ5 use Claude Code 2.1.357 and Codex CLI 0.179.0.

**Projects.** We drew two samples from GitHub's public search. Both exclude forks and archived projects and require a change since 1 December 2026. *Popular* is the 1,000 projects with the most stars. *Ordinary* takes 100 random creation days between 2015 and 2026 and up to ten projects with 100 to 999 stars for each day, 907 in total. Of these 1,907 projects, 782 have text in at least one of the instruction files that we read (542 popular, 240 ordinary).

**Reading what is sent.** For each project we made a folder with only its instruction files and started both agents there. Claude Code sent its request to a server on our own computer instead of the maker's. Codex printed the input that it would send. No model was asked, no account was used, and nothing else from the projects was copied, so none of their code or settings could run. A file *arrives whole* if at least 95% of its lines and its last line are in the input, whether they come from that file or from a copy of it. If fewer than 10% of the lines that no other file has are in the input, it doesn't arrive. Anything between arrives in part. The names of the projects stay private.

**Statistics.** Shares carry 95% Wilson intervals [40]. For the reports, each tracker has the same weight and the intervals come from resampling.

## 12. What agents say they read

![**Figure 4.** What 27 agents document about files that were made for another agent. *Copies it once* means that a command brings the content over, and later changes don't follow.](figures/reads.svg)

Figure 4 shows eight kinds of configuration. Two are close to shared by all: 21 of 27 agents read `AGENTS.md` and five more read it with limits, and 24 read the Agent Skills format as written [41]. Everything else splits the panel. Seven agents read `CLAUDE.md` directly and eight with limits. No agent reads another's list of tool servers in place, and 13 can copy it. For hooks, the documentation of 15 agents doesn't say.

*With limits* hides the cases that matter most here. Claude Code reads `AGENTS.md` only if the project and the folders above it have no `CLAUDE.md` [42]. Codex stops after 32 KiB of project instructions unless the user raises the limit [43]. Both rules are documented. Neither is visible from the project.

> **Result 5.** The formats are shared, but the reading rules aren't. 26 of 27 agents read `AGENTS.md`, and they differ in when they read it and how much.

## 13. What agents receive from the same files

We gave the same made-up project to six agents: Codex CLI 0.177.4, Pi 1.10.0, OpenHands SDK 1.71.1, Kimi CLI 1.52.0, Mistral Vibe 3.2.3 and Gemini CLI Core 0.73.0, the last set up to read `AGENTS.md`. Seven places in the project could hold an instruction file. We tried all 128 combinations and started each agent in four folders. Every file contained its own marker, so the input shows which files arrived and in what order.

![**Figure 5.** The same files, six agents. (a) One project with two files, started in the folder that holds the second. (b) For 3,840 moves, the least change to the files that keeps everything the first agent received.](figures/clients.svg)

Two files are enough to separate the agents into four groups (Figure 5a). Pi received both, OpenHands one, Codex the other, and the remaining three received neither. All six had started without an error.

We then asked what a team loses when it changes agents. There are 30 ordered pairs of agents and 128 layouts, which gives 3,840 moves. Copying the files unchanged preserves everything in 1,352 of them (35%). Renaming files within their folder raises that to 2,413 (63%), and leaving some out to 2,847 (74%). For the other 993 (26%) none of these changes is enough. This is the situation of Theorem 28, within the changes that we allowed.

> **Result 6.** Six agents gave four different readings of the same two files. Copying the files to another agent preserved every reading in about a third of the moves.

## 14. What is lost in real projects

Made-up projects show what can happen. To see what does happen, we started Claude Code and Codex on the instruction files of 782 real projects. 656 of them have an `AGENTS.md` with text. 738 have at least one of `AGENTS.md`, `CLAUDE.md` and `.claude/CLAUDE.md`.

![**Figure 6.** What two agents receive from real projects. The first two rows cover the projects with an `AGENTS.md`, the last two all projects with one of the three files.](figures/projects-wide.svg)

**Hidden by another file.** In 69 of 656 projects (10.5%), `AGENTS.md` doesn't fully reach Claude Code: 65 times not at all, and four times in part. A `CLAUDE.md` takes its place. In 41 of the 69, that `CLAUDE.md` mentions `AGENTS.md` in a sentence. The writer knew about the other file. A sentence, unlike an import, only gives the model a name. The model may open the file later, but at the start its text isn't there.

**Cut off.** In 28 of 656 projects (4.3%), Codex drops the end of `AGENTS.md` because of its limit. Long files grow at the end, so the newest rules can be the first to go. Three of these projects watch the size: two say in the file that they raised the limit on their own computers, and one fails its build above 40,000 characters. All three files are cut. The two have even outgrown the raised limits.

**Never looked for.** 82 of 738 projects (11.1%) have only a `CLAUDE.md`. Codex receives none of it. In the other direction we found no such case: Claude Code received at least part of the instructions in all 738 projects.

**Table 10.** The three losses by sample: the percentage of projects, with its 95% interval.

| Loss | Popular | Ordinary | All |
|---|---:|---:|---:|
| Hidden | 10.3 (7.9–13.4) | 11.1 (7.3–16.3) | 10.5 (8.4–13.1) |
| Cut off | 4.3 (2.8–6.5) | 4.2 (2.1–8.1) | 4.3 (3.0–6.1) |
| Never looked for | 8.1 (6.0–10.8) | 17.7 (13.4–23.2) | 11.1 (9.0–13.6) |
| Any of the three | 21.5 (18.1–25.3) | 30.3 (24.7–36.5) | 24.3 (21.3–27.5) |

Taken together, a team that uses both agents loses some of its instructions in 179 of 738 projects (24.3%). The three causes don't overlap in our sample. The first two are about as common in popular as in ordinary projects (Table 10). The third is more common in ordinary ones.

**What the agents say.** We repeated each kind of loss in a made-up project and looked for a message. Codex reports a cut: it prints how many bytes of `AGENTS.md` it loaded and asks to shorten the file. For the other two kinds we found none. Claude Code doesn't mention an `AGENTS.md` that a `CLAUDE.md` hides, neither when run by a script nor on its screen, and its list of memory files shows only `CLAUDE.md`. Codex doesn't mention a `CLAUDE.md` that it passes over. These two kinds make up 151 of the 179 projects.

Not every loss is a mistake. A project may be written for one agent on purpose, and a short `CLAUDE.md` may be meant to replace the longer file. The files don't tell us which.

> **Result 7.** In about one of four projects with instructions for agents, a team that uses both Claude Code and Codex works with less than what was written. In five of six of these cases neither agent mentions it.

## 15. Does it matter?

**The limit, measured.** Do real agents reach the limit of § 4, and does a better model pass it? We made up 64 modules per request, each with 16 possible names, and drew the right one at random. The project's instruction file left 1, 2, 4, 8 or all 16 names open, so 0 to 4 bits were missing. The task listed all names and asked for the right one. We asked Claude Haiku 5.5 and Claude Opus 5.6 in Claude Code, and GPT-6.3 Astra in Codex, all without tools.

![**Figure 7.** The share of right answers when 1 to 4 bits don't arrive, with 95% intervals for all three models together. The black steps are $P = 2^{-m}$. Each model gave 384 answers per point.](figures/limit.svg)

The three models lie at the limit (Figure 7). Together they were right in 52.2% of the answers with one bit missing, 24.7% with two, 11.5% with three and 7.4% with four, where the limit is 50, 25, 12.5 and 6.25%. With nothing missing they made no error in 384 answers. Opus wasn't better than Haiku. When the complete file was written but hidden by another file, as in § 14, the models were right in 21 of 384 answers. That is the result of having written nothing.

These numbers come from a repetition. In a first run of 128 answers per point, two of 12 intervals missed the limit, one above and one below, and our registered rule allowed for one. We registered a repetition with new names and a rule that allows for 12 comparisons, and let it decide. All 12 intervals then contained the limit.

**The forces, measured.** We repeated this with two missing bits and gave the models one more bit in different ways, with 384 answers of each model for each way ([study 021](../021-which-forces-act/)). With the text alone, where the limit is 25%, Opus was right in 25.0% and Astra in 25.8% of the answers. A control that put one bit into the result raised this to 48.4% and 50.8%. Hearing which answers were wrong and trying again gave 50.8% and 49.7%, and one yes-or-no question of their own gave 49.7% and 51.8%. The limit of all three is 50%. So a bit counts the same, whether it is told, found or enforced. Haiku lay below the limit, with 19.5%, 41.1%, 45.3% and 35.4%. In one request it ignored the file, and it asked questions that were worth less than a bit. No model was above the limit.

**Bits in real instructions.** The names above are made up. What does a real instruction hold? From the files of our 782 projects we took 694 decisions with a closed choice, such as the package manager, the indentation or the line length. We hid the text and asked two models to guess it ([study 022](../022-how-many-bits-does-an-instruction-hold/)). With the project's name and the names in its top folder, Opus 5.6 was right in 92.2% and Astra in 87.3%. So 0.12 and 0.20 bits were left for the text to say, on average. Most such lines repeat what the model would have guessed. The few that it gets wrong are the ones worth writing, and those that must arrive. That may be one reason why a loss goes unnoticed. Open decisions, such as a design, have no list of choices, and we couldn't count their bits.

**A software task.** Two studies found that instruction files don't generally raise the share of solved tasks [36, 37]. The limit offers a reason: a file that repeats what a model can find in the code adds no bits. It also says when a file should help, namely when it states a convention that nobody can guess. We tested such a rule. From SWE-bench Verified [44] we took 92 issues in nine projects. The answer to each had to use one of two formats, one bit, and the task named both without saying which one the project accepts. In one condition a sentence in the project's `AGENTS.md` gave the answer. In the other the file was empty. The agent was Codex CLI 0.177.4 with GPT-6.3 Astra and no tools. An interruption of the computer left 86 complete pairs.

**Table 11.** The effect of one delivered sentence, out of 86 paired tasks.

| Outcome | With it | Without | Only with | Only without |
|---|---:|---:|---:|---:|
| Right format | 86 | 40 | 46 | 0 |
| Passes the tests | 68 | 67 | 3 | 2 |
| Both: accepted | 68 | 30 | 40 | 2 |

The quality of the code was the same: 68 and 67 changes passed the tests (Table 11). What changed was how many could be accepted, from 30 to 68. Without the sentence the format was right in 40 of 86 cases (46.5%), near the 50% that the limit allows. In 24 of the 40 tasks won, the edit itself was identical. The convention is artificial and the size of the effect follows from its design. The experiment shows a mechanism and not how often it occurs. If a project depends on a fact that a model can't guess, a file that doesn't arrive costs as much as one that was never written.

![**Figure 8.** What 87 reports about configuration are about, with 95% intervals. Problems of arrival, or of knowing what is in effect, are in blue. The number of reports is on the right.](figures/reports.svg)

**Reports.** We drew 20 reports at random from each of the public trackers of 16 agents, among those that mention a configuration word. 87 of the 320 concern configuration (Figure 8). The largest group, 30.2% (16.4 to 45.7), says that a file, hook, skill or setting was not loaded or was cut off. Next come rules that aren't enforced, with 20.0% (9.3 to 32.0). The intervals overlap, so the order isn't certain. Another 6.5% ask what is in effect at all. These are the cases that somebody noticed. A silent loss that nobody notices leaves no report.

> **Result 8.** Every missing bit halves the chance of the wanted result, and a stronger model doesn't change that. In software tasks one sentence that arrived more than doubled the accepted changes. Files that aren't loaded are the most frequent problem in our sample of reports.

## 16. Can it be detected?

By Theorem 26, a check needs to know the agent. We built one from the documentation: `gal scan` reads a project and says, for each agent, which files arrive whole, in part or not at all. It applies each agent's rules for names, order, imports, links and limits, and never asks a model.

**Documentation wasn't enough.** We first compared the program with the two real agents on 17 made-up projects. It was wrong in 6 of 30 answers. One cause was the rule from § 10: Claude Code 2.1.357 also skips `AGENTS.md` when a `CLAUDE.md` lies in a folder *above* the project. After the corrections all 42 answers of a larger set agreed.

**Real projects.** On the 782 projects, the program and the agents agree in 1,719 of 1,728 cases (99.5%). This isn't an independent test, because the same projects showed us further errors: 17 answers differed before the last corrections. In eight of the nine that remain, a few lines occur in two files, and the program and our measure disagree on *in part* and *not at all*. In the last, `AGENTS.md` is almost completely repeated in `CLAUDE.md`.

![**Figure 9.** Twelve projects with one planted fault each, and which program reports it.](figures/faults.svg)

**The makers' own programs.** Both makers ship a diagnostic command. We planted 12 faults, one per project, and ran `claude doctor`, `codex doctor` and our program (Figure 9). `claude doctor` found two of the eight faults that affect Claude Code. `codex doctor` found two of the six that affect Codex. Both find files that can't be parsed. Neither says anything when a correct file never arrives. Our program found 11 of 12 and missed a misspelled setting, which `codex doctor` reported. It also raised one false alarm on two projects without a fault, which we have since corrected. We chose the faults and knew what our program looks for, so this comparison shows what is left out and not how often it matters.

> **Result 9.** The loss is predictable from the files and the agent's version, without a model. Rules taken from documentation have to be tested against the real agent. The makers' programs don't report files that never arrive.

# Part IV. What follows

## 17. What gets old

Models get better. Will there be anything left to configure? With $m$ bits of a decision missing, no agent gets it right more often than $2^{-m}$ (§ 4). A better model can change this in one way only: it already knows some of the bits.

We measured how fast that happens. From public projects we took 694 decisions that their instruction files record, each a closed choice such as the package manager. Five versions of Claude Opus had to choose, from the project's name, its main language and the names of the files in its top folder. Then they chose between made-up options with two bits missing. Figure 10 shows both.

![**Figure 10.** The same 694 real decisions for five versions of a model, and 192 made-up ones for each (384 for the newest). Bars are 95% intervals for the real decisions and 99% for the made-up ones. The grey line is the limit, 25%.](figures/ages.svg)

On the real decisions, every version was better than the one before, from 80.0% to 92.2%. On the same decisions, 101 were right only with the newest version and 16 only with the oldest (exact McNemar test, $p = 2.9 \times 10^{-16}$). On the made-up ones, all five stayed at the limit.

So guidance has two kinds of content. The first is what a good engineer would do anyway. Each version of the model knows more of it, and writing it down helps less. The second is what only you can know: which of two names is yours, what you decided, and what may never happen. No model can guess that better than chance, now or later.

> **Result 10.** The better the model, the less there is to tell it. What stays is what only you know, and it costs the same as on the first day when it is missing.

## 18. What replaces one line

The equation counts everything in bits: what a model knows, and what somebody has written. So a better model and a written line should be exchangeable. And agents that check each other's work should add little, because they receive what the first one received. We think that many people expect otherwise: the next model will know my project, and a second agent will find what the first one missed. We wrote down the rules of a test and what we expected before any answer was collected ([study 028](../028-a-better-model-more-agents-or-one-line/)). It uses the 694 decisions of § 17.

**A better model.** Claude Haiku 5.5 is the smallest current model of its maker. Alone it got 563 decisions right. Opus 5.6, the best of the models that we asked, got 640. Then Haiku received one line for each decision that it had got wrong, such as `P07: pnpm`. These were 131 lines, whose answers have 632 characters together. With them it got 666 right, 96.0% against 92.2%. And the way from Opus 4.5 to Opus 5.6, over five versions, is worth 101 such lines on these decisions, about one for every four projects.

**More agents.** Opus 5.6 got 54 decisions wrong. We showed these answers to four reviewers, mixed with 108 of its right ones, and said that some were wrong. The reviewers were Opus itself, Claude Sonnet 5.6, Haiku and GPT-6.3 Astra. At least half of the four accepted 46 of the 54 mistakes (85.2%, 95% interval 73.4% to 92.3%). If one objection is enough, the four together found 57.4% of the mistakes, and rejected 25.9% of the right answers with them. Haiku with the written line found 53 of 54 and rejected no right one (Figure 11).

![**Figure 11.** What replaces one written line? Left: right answers on 694 real decisions, with 95% intervals. Right: how many of the 54 mistakes of Opus 5.6 a review found, and how many right answers it rejected with them.](figures/line-wide.svg)

So reviewers aren't useless. Opus rejected 18 of its own mistakes, because an agent knows more than it uses in one answer. But they find only what one of them knows. The lines aren't free either: somebody has to know what is missing. One can find it by asking the model without the file and writing down what it got wrong.

> **Result 11.** On these decisions, one written line did more than a better model and more than four reviewers.

## 19. Is one model better than another?

An agent does what its model and its configuration do together. Two statements follow, and both are proved ([study 029](../029-is-one-model-better-than-another/)).

**Theorem 29 (model and configuration are equivalent).** For every agent and every other model there is a configuration with which the other model does the same. If the other model repeats what it is told, guidance is enough. So nothing that one can observe of an agent belongs to its model alone.

**Theorem 30 (the order of two models).** Let two models get the decisions $A$ and $B$ right, let a file state the decisions $S$, and let both receive it, so that they get $A \cup S$ and $B \cup S$ right. No file puts the second ahead exactly if $B$ lies within $A$. Otherwise there is one, and the shortest has $|A| - |B| + 1$ lines. Of any number of models, each that isn't contained in another is the first with some file that all receive.

That sources of information have only a partial order is Blackwell's theorem [45], and rankings of models are known to change with the prompt [46]. We gave two models *the same* file, on the 694 decisions of § 17. A file had one line for everything that a model had got wrong in earlier rounds.

![**Figure 12.** How many of 694 real decisions Opus 5.6 is ahead of two other models, when both read the same file.](figures/order-wide.svg)

**The lead depends on the file.** Opus 5.6 was 73 decisions ahead of Haiku 5.5 without a file, 4 with the 163 lines that were written for Haiku, and 82 with the 59 lines that were written for Opus. Over the older Opus 4.5 it was 93 ahead without a file, and 6 with the 170 lines for Opus 4.5 (Figure 12).

**The order didn't clearly turn round.** We had expected the lower model to pass Opus 5.6 with its own file. It didn't (exact McNemar tests, $p = 0.48$ and $0.26$). The theorem assumes that a line disturbs nothing else, and the lines cost the lower models 11 and 16 decisions that they had got right in every round before. In a last test, Haiku and Opus 4.5 got both files. With the file for Haiku, Haiku was ahead ($p = 0.0003$). With the file for Opus 4.5, that model was ahead in both rounds, but not clearly ($p = 0.11$). Our rule asked for both.

**Does a lower model know anything of its own?** In the real decisions it does. Haiku was right twice in 8 decisions that Opus 5.6 got wrong twice, and Opus 4.5 in 10, which is more than chance explains ($p = 0.00008$ and smaller). In 500 public programming tasks [44] we found no such case in ten pairs of models. One run of each can't answer the question: the lower of two different models alone solved at most 32 tasks, and the lower of two runs of the same model up to 33.

> **Result 12.** How far one model is ahead of another depends on the file that both of them read. That the file can also reverse their order is proved for models that lines don't disturb, and wasn't shown for real ones.

## 20. Discussion

**For people who write these files.** Write only what you decided and nobody could work out: everything else adds no bits and takes space. Keep one text and connect the others to it. If a `CLAUDE.md` is needed beside `AGENTS.md`, import the file with a line that says `@AGENTS.md`, or make one a link to the other. A sentence that mentions the file isn't enough. Keep the shared file below 32 KiB, or raise Codex's limit in the project's settings. That one line brought the whole file in all 27 projects where we tried it. Codex heeds it only in a project that its user trusts, so put the rules that matter first.

**For makers of agents.** The remedy is a receipt: a command that lists, without asking a model, each instruction file that was found, whether it was sent whole, and what took the place of what. By Theorem 27 this settles the question for every version, and it needs no agreement between makers. Codex shows the way: it warns when it cuts a file, and prints its input with a debugging command. A warning when one instruction file hides another would address the most frequent loss that we saw in Claude Code.

**For researchers.** A study that finds no effect of an instruction file can have three explanations: the text wasn't there, it told the model nothing new, or the model ignored it. Reporting the agent's version and a check of the input settles the first. Asking the same questions without the file measures the second. The same holds for counting files in repositories. A file in a repository is evidence that somebody wrote it, and not that an agent read it.

**When models get better.** A better model needs fewer bits, because it can work out more (§ 17). It never needs none, as long as people decide something freely. We therefore expect instruction files to become shorter and their arrival to matter more, since what remains in them is what can't be guessed.

**For companies.** Rules that many projects share need one home. It can be a signed set that each computer takes, or a copy that is pushed into every repository. We tried the first on a machine that starts empty, as a CI job does (question 26 of [study 014](../014-how-does-it-reach-everyone/)). Signed rules reach every computer that joined and every machine that a setup step prepares, with one change in one place. The makers' clouds read the files in a repository, and some also their own administrator's settings. Whether they read what a setup step writes, we haven't tried. The measurement also showed why arrival has to be checked: our released program gave a new machine no rule and reported success.

**For standards.** A shared format isn't enough for shared behaviour. What has to be shared is the meaning: two halves, two questions and five words, and the four rules behind Theorems 22 and 23. `AGENTS.md` succeeded as a name and a format. What is missing is the reading rule: which file wins, how files add up, what happens at the limit, and what is reported.

**For work on contexts and on enforcement.** Both start from the same loop. Which guidance is best for a model is a question of measurement, and the missing bits are its unit. Whether a rule holds is a question for the controls alone, and Theorem 18 says for which rules it can be answered with yes.

## 21. What this doesn't show

**The theory.** The proofs are about the loop, its two functions and the rules of the form. Tests connect them to our program, and measurements connect them to real agents. If a real program lets the model get around a control, its $c$ isn't the one that was written. We show that one loop describes any number of agents, and not that one program could do their work as fast. The number of configurations is for runs of a fixed length.

**The form.** It can say everything that a finite agent does. The list may still be long, and nobody outside our team has used it. We sorted fields by their documentation, and the tests run one example for each kind of file and not all 549 fields. We went through two agents. An earlier study found the same 19 kinds of files over 27 agents, so we expect no surprise, but we haven't looked.

**The file.** The eight configurations with the slips are ours, and only single slips were made. Somebody who means harm can write a good file. Whether people find it easy wasn't asked.

**The scale.** Instructions were counted on one processor with one compiler, and the size of the model is assumed. The first context is one example.

**Thirty years.** The five versions of a model come from one maker. A newer model may also have seen more of these public projects. That is one way to know more, and we can't tell it from others.

**What we measured.** We read the input at the start of a session, in the project's root folder. Files in subfolders, which some agents load later, aren't counted. A model may still open a file that is only named. Our measure compares lines, so a rewritten text would count as lost. We looked for messages at the start of a session and in one list, and a program may say more elsewhere.

**The forces.** That a program around a model has four places to act is proved for our definition of a run. That a real harness is such a program is an argument. In the experiment a script played the control. The answers in one request aren't independent, and Haiku's 50 errors came from a single one. The real instructions all had a closed choice and came from public projects, which a model may remember.

**Whether a loss is a fault.** Some projects support one agent on purpose. Our 24.3% therefore describes what a team with both agents would meet, and doesn't count mistakes. We don't know how many teams use both.

**Samples.** Both samples come from public projects on GitHub with at least 100 stars. Private projects may differ. The numbers hold for two agents, in one version each, on Linux with default settings, and versions change every few days. We copied no settings, and a project can raise Codex's limit there. None of the 28 projects does.

**The limit.** Our test used decisions that were made up so that the bits could be counted. For real instructions we counted single lines with a closed choice, and not a whole file. In real work an agent can be far below the limit, because it misreads, forgets or ignores what it received.

**AI as a reader.** Two AI coders read the documentation, and an AI sorted the reports and wrote the comparison program. Agreement between the coders was moderate for some codes (Cohen's κ 0.695 for the codes behind Figure 4). Coders built on similar models can share an error.

**Our interest.** We develop the program in § 16. The faults in Figure 9 are our choice. The data and scripts are public so that others can choose differently.

## 22. Related work

De Macedo defines a harness by conditions that are necessary and sufficient, in words [4]. Barbaste and others read the source code of eleven harnesses, find seven parts that all share, and give a minimal one of 90 lines [47]. Our Theorem 4 says why such a small one can exist. Jia and others describe the context of agents formally, to compare designs [48]. Tirmazi and others prove what is lost when a context is shortened [49], which is one word of our form, `replace`. The loop of thinking and acting goes back to ReAct [50].

The controls have an older theory. Schneider showed which security rules a monitor can enforce by watching what a program did so far [23]. Ligatti and others added monitors that can also suppress and insert actions [51]. Our `decide`, `replace` and `perform` do this to a model's actions, and `when` is the past that such a monitor keeps.

Our own earlier draft of a standard ([study 007](../007-the-foundation/README.md)) had one kind of item for guidance and one for controls. The form of this paper keeps its effects, such as reading a file, and its layers, and needs one shape of item for both.

We searched for a proof that all harnesses are one loop with two functions, and for a measurement of how the value of instructions changes between versions. We found neither. A search can miss things.

**What instruction files contain.** Chatlatanagulchai et al. describe 2,303 files from 1,925 repositories [30] and earlier 253 `CLAUDE.md` files [31]. Mohsenimofidi et al. study adoption in 466 projects [32]. Galster et al. identify eight mechanisms in 2,853 repositories and describe `AGENTS.md` as a standard that works across tools [33]. We add that sharing the file name doesn't imply sharing the text that is received.

**Whether they help and whether they are followed.** Gloaguen et al. find no general gain in solved tasks and over 20% higher cost [36]. Khatri finds no measurable change in correctness [37]. Voria et al. report that adherence splits between instructions that are always followed and some that never are [38]. McMillan finds no detectable effect of a file's size or structure on adherence [39]. Xu and Wu show that agents follow an outdated file against the code [52]. These studies concern the text once it is in the input. Ours concerns the step before.

**Quality of configuration.** Dos Santos et al. define six configuration smells [34], Treude and Baltes find outdated references in 23.0% of 356 repositories [35], and Kapner et al. scan 3,171 repositories for security exposures [53]. A file can pass all of these checks and still not be read.

**What agents send.** Closest to our method, Paixão et al. capture the first request of 1,886 releases of five agents to study the instructions that the *makers* add [54]. We capture it to study what becomes of the instructions that the *project* adds.

**Configuration of other systems.** Misconfiguration has been studied for decades. Yin et al. analyze errors in commercial and open-source systems [55], and Xu et al. argue that systems should react to them visibly instead of blaming users [56]. Others study how many settings people can handle [57] and how configuration evolves [58]. Tang et al. describe how one company manages configuration as code, with review and tests before release [59]. Quessada-Vial proposes a reference model for governing the configuration of agents [60]. The silent loss that we describe is a case of what Xu et al. criticize, in a new kind of system.

**Formats for agents.** An Internet-Draft of October 2026 describes a YAML file with texts for the model and constraints for the program around it, and says that a text isn't enforcement [61]. This is the nearest to our two halves that we know. It names two kinds of controls, and has none for programs, tools, settings or the past. Another draft describes a whole agent [62].

**Languages for configuration.** CUE, Dhall, Jsonnet, Nix and Pkl can check or compute a configuration. They are programs, or need one to be read, which is why they left our list at the third question. What they check, such as types and limits, is useful beside our form. What none of them says is what an item means for an agent.

## 23. Conclusion

The paper says what follows for people who write configuration. Here we say how the theory can fail.

Anybody can put the theory to the test, and there are two ways in which it can fail. Make up a decision, count its bits, tell an agent some of them, and ask. If agents are right more often than $2^{-m}$ allows, beyond what chance explains, then either something reached them that nobody had counted, or our assumption is wrong. Or take any agent, and look for a documented field that changes what it does and that none of the five words can say. One such field is enough to show that our form is too small. The first hasn't happened to us. The second did, with the first version of the form (§ 8), and not since.

A theory should also say what will be seen before anybody has seen it. We write down four things on 23 December 2026.

1. The next version of Claude Opus after 5.6 will guess more of what people write down. Of our 694 real decisions it will get 93.4% right, or at least a share between 90.8% and 95.3% ([study 023](../023-physical-properties/)).
2. On made-up decisions of which two bits are missing, the same model will stay at the limit of 25%, as the five before it did.
3. Whatever Claude Code and Codex add to their documentation in 2027, every new field that changes the agent can be said with the same five words.
4. When the same model and Opus 4.5 both read the file that was written for Opus 4.5, the new model will keep less than a quarter of the lead that it has without a file ([study 029](../029-is-one-model-better-than-another/)).

If the first is wrong, our account of what gets old is wrong. If the second is wrong, the theory is. If the third is wrong, the form is too small. If the fourth is wrong, the lead of a model belongs to it more than we say.

## People, data and use of AI

**People.** Shay Panuilov asked the questions, chose the direction and is responsible for the paper and for this supplement. AI agents, Claude by Anthropic and Codex by OpenAI, wrote the code, collected the data and drafted the text. Both companies make agents that are studied here.

**Thanks.** This work stands on what others keep open. We thank the authors of Lean and Mathlib, with which the theorems were checked, and the maintainers of the public projects whose files we read.

**Data.** The paper is the result of the research *A Query Is All You Need: The Physical Properties and Primitives of Agentic Configurations*, which has 29 studies, numbered 001 to 030. There is no study 013. It was a question about our own program, and study 017 answers it. All studies are printed in Part V, the rules that we wrote down before we measured in Part VI, and the proofs in Part VII. The scripts, codebooks and counts are in the [public repository](../). Each study since 008 was registered before it was measured, and each since 014 comes with a script that checks its numbers. `gal scan` is [open source](../../../products/gal/). The list of project names with their losses isn't published.

## References

1. Anthropic. Claude Code documentation. [code.claude.com/docs](https://code.claude.com/docs/en/settings-reference), read 23 December 2026.
2. OpenAI. Codex documentation. [learn.chatgpt.com/docs](https://learn.chatgpt.com/docs/config-file/config-reference), read 23 December 2026.
3. A. Einstein. Zur Elektrodynamik bewegter Körper. *Annalen der Physik*, 17:891–921, 1905. [doi:10.1002/andp.19053221004](https://doi.org/10.1002/andp.19053221004).
4. S. Oliveira de Macedo. What makes a harness a harness: Necessary and sufficient conditions for an agent harness. [arXiv:2606.10106](https://arxiv.org/abs/2606.10106), 2026.
5. J. J. M. M. Rutten. Universal coalgebra: A theory of systems. *Theoretical Computer Science*, 249(1):3–80, 2000. [doi:10.1016/S0304-3975(00)00056-6](https://doi.org/10.1016/S0304-3975%2800%2900056-6).
6. L. de Moura and S. Ullrich. The Lean 4 theorem prover and programming language. In *CADE*, 2021. [doi:10.1007/978-3-030-79876-5_37](https://doi.org/10.1007/978-3-030-79876-5_37).
7. A. Church. An unsolvable problem of elementary number theory. American Journal of Mathematics 58(2), pages 345–363. [doi:10.2307/2371045](https://doi.org/10.2307/2371045), 1936.
8. A. M. Turing. Systems of logic based on ordinals. *Proceedings of the London Mathematical Society*, s2-45:161–228, 1939. [doi:10.1112/plms/s2-45.1.161](https://doi.org/10.1112/plms/s2-45.1.161).
9. K. Liu, F. Ou, Y. Luo and J. Lei. We query, therefore we compute: On oracle computation beyond the machine, with an application to agents. [arXiv:2610.09243](https://arxiv.org/abs/2610.09243), 2026.
10. J. Wang. Computing with agentic oracles. [arXiv:2608.01464](https://arxiv.org/abs/2608.01464), 2026.
11. P. Hancock and A. Setzer. Interactive programs in dependent type theory. Computer Science Logic, LNCS 1862, pages 317–331. [doi:10.1007/3-540-44622-2_21](https://doi.org/10.1007/3-540-44622-2_21), 2000.
12. N. Niu and D. I. Spivak. Polynomial functors: A mathematical theory of interaction. [arXiv:2312.00990](https://arxiv.org/abs/2312.00990), 2023.
13. B. Banu. Biological motifs for agentic control. [arXiv:2607.04240](https://arxiv.org/abs/2607.04240), 2026.
14. L. Mei, J. Yao, Y. Ge, Y. Wang, B. Bi, Y. Cai, J. Liu, M. Li, Z. Li, D. Zhang, C. Zhou, J. Mao, T. Xia, J. Guo and S. Liu. A survey of context engineering for large language models. [arXiv:2507.13334](https://arxiv.org/abs/2507.13334), 2025.
15. R. Garg. Knowledge priming. [martinfowler.com](https://www.martinfowler.com/articles/reduce-friction-ai/knowledge-priming.html), 2026.
16. R. König, R. Renner and C. Schaffner. The operational meaning of min- and max-entropy. *IEEE Transactions on Information Theory*, 55(9):4337–4347, 2009. [doi:10.1109/TIT.2009.2025545](https://doi.org/10.1109/TIT.2009.2025545).
17. J. Kaplan, S. McCandlish, T. Henighan, T. B. Brown, B. Chess, R. Child, S. Gray, A. Radford, J. Wu and D. Amodei. Scaling laws for neural language models. [arXiv:2001.08361](https://arxiv.org/abs/2001.08361), 2020.
18. R. Landauer. Irreversibility and heat generation in the computing process. *IBM Journal of Research and Development*, 5(3):183–191, 1961. [doi:10.1147/rd.53.0183](https://doi.org/10.1147/rd.53.0183).
19. A. Bérut, A. Petrosyan and S. Ciliberto. Information and thermodynamics: Experimental verification of Landauer's erasure principle. [arXiv:1503.06537](https://arxiv.org/abs/1503.06537), 2015.
20. S. Lloyd. Computational capacity of the universe. *Physical Review Letters*, 88:237901, 2002. [arXiv:quant-ph/0110141](https://arxiv.org/abs/quant-ph/0110141).
21. C. Elsworth, K. Huang, D. Patterson, I. Schneider, R. Sedivy, S. Goodman, B. Townsend, P. Ranganathan, J. Dean, A. Vahdat, B. Gomes and J. Manyika. Measuring the environmental impact of delivering AI at Google scale. [arXiv:2508.15734](https://arxiv.org/abs/2508.15734), 2025.
22. A. Prieto, B. Prieto, J. J. Escobar and T. Lampert. Evolution of computing energy efficiency: Koomey's law revisited. *Cluster Computing*, 28(1), 2024. [doi:10.1007/s10586-024-04767-y](https://doi.org/10.1007/s10586-024-04767-y).
23. F. B. Schneider. Enforceable security policies. *ACM Transactions on Information and System Security*, 3(1):30–50, 2000. [doi:10.1145/353323.353382](https://doi.org/10.1145/353323.353382).
24. H. G. Rice. Classes of recursively enumerable sets and their decision problems. *Transactions of the American Mathematical Society*, 74:358–366, 1953. [doi:10.1090/S0002-9947-1953-0053041-6](https://doi.org/10.1090/S0002-9947-1953-0053041-6).
25. GitHub. Linguist: the list of languages. [github.com/github-linguist/linguist](https://github.com/github-linguist/linguist), version of 9 December 2026.
26. T. Preston-Werner, P. Gedam and others. TOML: Tom's Obvious Minimal Language, version 1.0.0. [toml.io](https://toml.io/en/v1.0.0), 2021.
27. J. Yang, D. Jiang, L. He, S. Siu, Y. Zhang, D. Liao, Z. Li, H. Zeng, Y. Jia, H. Wang and others. StructEval: Benchmarking LLMs' capabilities to generate structural outputs. [arXiv:2505.20139](https://arxiv.org/abs/2505.20139), 2025.
28. M. Bleigh. RFC 0004: Agent Trajectory Interchange Format v2.0 (ATIF). Harbor, a draft of November 2026. [github.com/harbor-framework/harbor](https://github.com/harbor-framework/harbor/blob/40e942491c/rfcs/0004-trajectory-format-v2.md).
29. AGENTS.md. An open format for guiding coding agents. [agents.md](https://agents.md), read December 2026.
30. W. Chatlatanagulchai, H. Li, Y. Kashiwa, B. Reid, K. Thonglek, P. Leelaprute, A. Rungsawang, B. Manaskasemsak, B. Adams, A. E. Hassan and H. Iida. Agent READMEs: An empirical study of context files for agentic coding. [arXiv:2511.12884](https://arxiv.org/abs/2511.12884), 2025.
31. W. Chatlatanagulchai, K. Thonglek, B. Reid, Y. Kashiwa, P. Leelaprute, A. Rungsawang, B. Manaskasemsak and H. Iida. On the use of agentic coding manifests: An empirical study of Claude Code. [arXiv:2509.14744](https://arxiv.org/abs/2509.14744), 2025.
32. S. Mohsenimofidi, M. Galster, C. Treude and S. Baltes. Context engineering for AI agents in open-source software. [arXiv:2510.21413](https://arxiv.org/abs/2510.21413), 2025.
33. M. Galster, S. Mohsenimofidi, J. L. Lulla, M. A. Abubakar, C. Treude and S. Baltes. Harness engineering for agentic AI coding tools: An exploratory study. [arXiv:2602.14690](https://arxiv.org/abs/2602.14690), 2026.
34. H. V. F. dos Santos, V. Costa, J. E. Montandon, L. L. Silva and M. T. Valente. Configuration smells in AGENTS.md files: Common mistakes in configuring coding agents. [arXiv:2606.15828](https://arxiv.org/abs/2606.15828), 2026.
35. C. Treude and S. Baltes. Context rot in AI-assisted software development: Repurposing documentation consistency for AI configuration artifacts. [arXiv:2606.09090](https://arxiv.org/abs/2606.09090), 2026.
36. T. Gloaguen, N. Mündler-Sasahara, M. N. Müller, V. Raychev and M. Vechev. Evaluating AGENTS.md: Are repository-level context files helpful for coding agents? [arXiv:2602.11988](https://arxiv.org/abs/2602.11988), 2026.
37. P. Khatri. Do context files help coding agents? A two-agent ablation study on real repositories. [arXiv:2607.27250](https://arxiv.org/abs/2607.27250), 2026.
38. G. Voria, Y. Kashiwa, G. Catolino and F. Palomba. Do they do as they are told? Investigating coding agents' adherence to explicit instructions in context files. [arXiv:2611.13709](https://arxiv.org/abs/2611.13709), 2026.
39. D. McMillan. Instruction adherence in coding agent configuration files: A factorial study of four file-structure variables. [arXiv:2605.10039](https://arxiv.org/abs/2605.10039), 2026.
40. E. B. Wilson. Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, 22(158):209–212, 1927.
41. Agent Skills. Specification. [agentskills.io](https://agentskills.io/specification), read December 2026.
42. Anthropic. Claude Code documentation: How Claude remembers your project. [code.claude.com](https://code.claude.com/docs/en/memory), read December 2026.
43. OpenAI. Codex documentation: Custom instructions with AGENTS.md. [learn.chatgpt.com](https://learn.chatgpt.com/docs/agent-configuration/agents-md), read December 2026.
44. SWE-bench. Experiments: the records of the runs. [github.com/swe-bench/experiments](https://github.com/swe-bench/experiments), version of 3 September 2026.
45. D. Blackwell. Equivalent comparisons of experiments. *Annals of Mathematical Statistics*, 24:265–272, 1953. [doi:10.1214/aoms/1177729032](https://doi.org/10.1214/aoms/1177729032).
46. A. R. A. Menendez, Y. Liu and X. Dai. Prompt-dependent ranking of large language models with uncertainty quantification. [arXiv:2603.03336](https://arxiv.org/abs/2603.03336), 2026.
47. P. Barbaste, T. Darrigol, G. Vu and T. Wiltberger. Harness engineering: Anatomy, architecture, and evolution of coding agents. A source-code study of eleven systems. [arXiv:2609.00006](https://arxiv.org/abs/2609.00006), 2026.
48. H. Jia, K. Kawaharazuka and K. Okada. Toward formalizing LLM-based agent designs through structural context modeling and semantic dynamics analysis. [arXiv:2602.08276](https://arxiv.org/abs/2602.08276), 2026.
49. H. Tirmazi, S. Markelon, A. Bishop and M. Mitzenmacher. Context compaction theory. [arXiv:2608.01326](https://arxiv.org/abs/2608.01326), 2026.
50. S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. Narasimhan and Y. Cao. ReAct: Synergizing reasoning and acting in language models. [arXiv:2210.03629](https://arxiv.org/abs/2210.03629), 2022.
51. J. Ligatti, L. Bauer and D. Walker. Edit automata: Enforcement mechanisms for run-time security policies. *International Journal of Information Security*, 4(1–2):2–16, 2005. [doi:10.1007/s10207-004-0046-8](https://doi.org/10.1007/s10207-004-0046-8).
52. X. Xu and W. Wu. Stale instruction files override the code in coding agents: A one-sentence fix. [arXiv:2610.30571](https://arxiv.org/abs/2610.30571), 2026.
53. B. Kapner, C. Soceanu, A. Petrunin and H. Gartner. Scanning the harness: Configuration exposures in AI coding-agent supply chains. [arXiv:2609.07360](https://arxiv.org/abs/2609.07360), 2026.
54. F. de Sant'Anna Paixão, D. Tavares, E. Almeida and I. Ahmed. Hidden in plain sight: An empirical study about the instruction stacks of coding agents. [arXiv:2610.37332](https://arxiv.org/abs/2610.37332), 2026.
55. Z. Yin, X. Ma, J. Zheng, Y. Zhou, L. N. Bairavasundaram and S. Pasupathy. An empirical study on configuration errors in commercial and open source systems. In *SOSP*, pages 159–172, 2011. [doi:10.1145/2043556.2043572](https://doi.org/10.1145/2043556.2043572).
56. T. Xu, J. Zhang, P. Huang, J. Zheng, T. Sheng, D. Yuan, Y. Zhou and S. Pasupathy. Do not blame users for misconfigurations. In *SOSP*, pages 244–259, 2013. [doi:10.1145/2517349.2522727](https://doi.org/10.1145/2517349.2522727).
57. T. Xu, L. Jin, X. Fan, Y. Zhou, S. Pasupathy and R. Talwadker. Hey, you have given me too many knobs! Understanding and dealing with over-designed configuration in system software. In *ESEC/FSE*, pages 307–319, 2015. [doi:10.1145/2786805.2786852](https://doi.org/10.1145/2786805.2786852).
58. Y. Zhang, H. He, O. Legunsen, S. Li, W. Dong and T. Xu. An evolutionary study of configuration design and implementation in cloud systems. [arXiv:2102.07052](https://arxiv.org/abs/2102.07052), 2021.
59. C. Tang, T. Kooburat, P. Venkatachalam, A. Chander, Z. Wen, A. Narayanan, P. Dowell and R. Karl. Holistic configuration management at Facebook. In *SOSP*, pages 328–343, 2015. [doi:10.1145/2815400.2815401](https://doi.org/10.1145/2815400.2815401).
60. A. Quessada-Vial. Agentic configuration management (ACM): A reference configuration model for governed agentic systems. [arXiv:2608.11166](https://arxiv.org/abs/2608.11166), 2026.
61. S. Agarwal. Agent Context Interchange Protocol. [Internet-Draft draft-agarwal-acip-00](https://www.ietf.org/archive/id/draft-agarwal-acip-00.html), October 2026.
62. Autonomous Agent Interchange Format (AAIF). [Internet-Draft draft-schemacommons-aaif-00](https://www.ietf.org/archive/id/draft-schemacommons-aaif-00.html), June 2026.

## Appendix A. Every question, and its answer

This research followed questions. Most came from the person who directs it, and the others from the work. Here are all that concern agent configuration, each with a short answer. A link leads to the study. Only questions about our own business are left out.

### The short answers

An agent is a model with a program around it. The model answers, and the program does something with the answer. Then it asks the model again. That is all, and it goes around until the work is done.

You can change two things. You can change **what the model is told**, and you can change **what happens with its answer**. We call the first *guidance* and the second *controls*. Every file that people write for an agent today does one of the two. We proved that there is no third.

This has consequences that everybody can use. A model can't know what you decided and didn't say, however clever it is. So write down what only you know, and leave out what a good engineer would guess. A text is a wish, and a control is a wall. So what must never happen belongs into a control. And a text only helps if it reaches the model, which it often doesn't.

**Table 12.** The questions of this paper, and the short answers.

| Question | Short answer | Where |
|---|---|---|
| What is agent configuration? | Two functions: what goes into the model, and what comes of its answer | § 2 |
| What is a property here, and what a primitive? | A property is what a configuration has, in all its runs. There are two: guidance and controls. A primitive is what is done, and it can't be built from anything else. There are three: the query, and for whoever configures, writing one question and writing one consequence | §§ 1, 2 |
| And transcript, context, session, memory? | States: what one run has at one moment. Only the transcript stands by itself. The other three are worked out from it | § 3 |
| Is there anything deeper than guidance and controls? | Yes, one operation: the query to the model. Guidance is what is asked, and controls are what follows from each answer. There is no third | §§ 2, 5 |
| Is context a part of it? | No. Context is what the guidance makes of the history at each step. Priming is the first context | § 3 |
| Is there an equation? | $P = 2^{-m}$. The best chance halves with every bit that is missing | § 4 |
| Is machine code the bottom? | No, one bit is. Machine code is a way to carry it out | § 5 |
| What about many agents? | Together they are one agent. Nothing new appears | § 5 |
| How many configurations are there? | We know the exact number. Almost none of them can be written down | § 5 |
| What can be promised? | That something never happens, if it can always be refused. Not that a task gets done | § 6 |
| Can one form replace all the files? | Yes: guidance and control, *when* and *on*, and five words | §§ 7, 8 |
| Is a new file format needed? | No. TOML does it, with a last line that shows a cut | § 9 |
| Is a compiler needed? | No. A reader, a small program that follows the items, and a translator where an agent has no place for one | § 9 |
| Can we use it today? | Yes, with Claude Code and Codex. A program carries it to them, since no agent reads it by itself yet | §§ 8, 9 |
| Does configuration arrive? | Not in about one of four projects with two agents, and mostly nobody is told | §§ 11 to 16 |
| Is one model better than another? | It depends on the file that both of them read, unless one of them gets everything right that the other does | § 19 |
| What will be left when models are better? | What only you know. It costs the same as on the first day when it is missing | § 17 |

### A.1 What it is

**Table 13.** What agent configuration is.

| Question | Answer |
|---|---|
| [What should it be called?](../001-what-is-it-called/) | *Agent configuration*. Of nine names, it covers both halves, belongs to no maker and is the one that research uses. More makers say *customization*: 11 of 27, against 5. |
| Is it *agent* or *agentic* configuration? | Both mean the same here. Of the 372 papers that [study 001](../001-what-is-it-called/) collected, 185 write *agent configuration* and 13 *agentic configuration*. Our title says *agentic*, because it is about agents that act. What acts is the agent, and not its configuration. |
| [What are its parts?](../002-what-are-the-parts/) | Nine effects on the agent and five triggers. What makers call a rule, a skill or a hook is a combination of these. |
| [Where do *guidance* and *control* come from?](../001-what-is-it-called/) | The first study found the two halves by reading what makers document. [Study 023](../023-physical-properties/) proved that there is no third. In this paper, both follow from one assumption (§ 2). |
| [Is a plugin the same as agent configuration?](../001-what-is-it-called/) | No. A plugin is a package that brings several parts at once. The open standard for plugins covers skills and tool servers, and no hooks or permission rules. So such a plugin can be a part of a configuration, and never all of it. |
| [Which agents were looked at?](../001-what-is-it-called/) | 27: every one in a public index of coding agents, the ten most used on one large service, and those of our first reading. Two of them, Claude Code and Codex, were studied field by field. |
| [What happens when several parts apply?](../003-how-do-the-parts-compose/) | Either the strictest wins, or the highest in rank. In the first case an added item can only make a rule stricter. In the second it can weaken it. Texts are joined, and the model settles their conflicts. |
| [What moves to another agent?](../004-what-is-portable/) | What has a standard: instruction files, skills and tool servers. Hooks and permission rules don't move. |
| [Who sets the standards?](../005-who-standardizes-what/) | The Agentic AI Foundation keeps `AGENTS.md`, Agent Skills and MCP, and 26 of 27 agents support each. For hooks and permission rules there are only proposals. None of the 27 supports one. |
| [Is one standard for everything needed?](../006-what-must-a-standard-guarantee/) | Not inside one agent. For a rule that is written once and holds in every agent, yes. It has to name effects, such as reading a file, and not tools. |
| [Is there such a standard?](../007-the-foundation/) | Not yet. We wrote a draft, with code that turns one configuration into rules for Claude Code and for Codex. |
| [How do the files change?](../011-configuration-evolution/) | They grow: 62 of 77 histories ended with a longer file. At the median, 79% of the first version's lines were still there. |
| [When can a file go?](../012-minimal-configuration/) | When no agent tells the difference, now or after a change that one is prepared for. A file that nobody reads today can be the one that is needed tomorrow. |
| [Which forces act on the result?](../021-which-forces-act/) | Three: what the agent knows, what it can do and what it may do. What it knows is told, found or enforced, and the bits add up. |
| [How much does one instruction hold?](../022-how-many-bits-does-an-instruction-hold/) | About 0.1 to 0.2 bits if it has a closed choice, for two of today's models. The most valuable lines are those that a model gets wrong without them. |
| [Is there something deeper than guidance and controls?](../023-physical-properties/) | Yes, one thing: the question to the model. From the assumption that an agent asks one question at a time, guidance and controls follow, and they are its two ends. A third property can't be observed. Inside the two lies the bit. |
| [What lies below a property?](../023-physical-properties/) | Nothing of the same kind. A property is had, and a primitive is done. In computer science a primitive is an operation that isn't built from others. In mathematics its counterpart is an axiom. Our axiom is that an agent learns nothing of its model but its answers, and our primitive is the *query*. Every agent can be written with it alone. |
| [Is there an architecture of query, guidance and controls?](../023-physical-properties/) | Yes. The history goes into the guidance, the guidance makes the query, the controls take the answer, and what follows joins the history. Every program around a model can be written like this. |
| Will all agents come to the same architecture and format? | *J.* They have the architecture already, which is proved. That their makers agree on one file doesn't follow from any theorem. |
| [Is asking a known term, or did we invent it?](../023-physical-properties/) | It is known. Turing described a machine that asks an oracle in 1939, and computer science calls it a query. We proved that whatever is done with a model by looking at a limited number of answers is made of queries, and that the query can't be left out. |
| [Can a better model or more agents replace what I write?](../028-a-better-model-more-agents-or-one-line/) | Not on real decisions about tools and style. The smallest model with 131 short lines did better than the best one that we asked without them. At least half of four reviewers accepted 85.2% of that one's mistakes. |
| [Are guidance and controls both in the equation?](../021-which-forces-act/) | Yes. In $m = k - (t + f + e)$ guidance is what is told, $t$, and controls are what is enforced, $e$. What the agent finds out itself is $f$. |
| [Is there one equation for all of it, like $E = mc^2$?](../020-what-is-a-configuration-worth/) | $P = 2^{-m}$. It assumes nothing about the agent, so it also holds for those that nobody has built yet. |
| [Is that physics?](../023-physical-properties/) | In two ways. A property is what can be observed. And bits are physical: to erase one costs energy, and to ask for one costs time. We claim no new physics. |
| [Is context a property of configuration?](../026-where-does-configuration-end/) | No. It is a state: a value that the guidance computes from the transcript, new at every step. |
| [Are query, guidance, controls, transcript, context, session and memory all properties or primitives?](../026-where-does-configuration-end/) | No. The query is a primitive, guidance and controls are properties, and the other four are states. Beside these there is only what answers, the model. All that the theory needs stands in one equation: the model, the query, $g$, $c$ and $h$. |
| [What does a memory have to keep?](../026-where-does-configuration-end/) | What guidance and controls still ask about. Then the next session goes on as if there had been no break. What it drops is lost, with every model. |
| [Is priming a part of it?](../026-where-does-configuration-end/) | Priming is the first context. The text that primes is configuration, and the context that it makes is a value. |
| [Is context a variable?](../026-where-does-configuration-end/) | Yes. Configuration is the rule, and context is the variable. |
| [How can one tell what is configuration and what isn't?](../026-where-does-configuration-end/) | With four questions: was it there before the run, does the program use it without the model asking, does it change what goes in or what comes out, and can somebody choose it? |
| [How do governance, configuration and enforcement belong together?](../G001-from-risk-decision-to-enforcement/) | Governance decides which risk is acceptable. Configuration is where the decision is written down. Enforcement makes it hold while the agent works. |
| Is this what is called *Software 3.0*, programs in plain English? | *J.* Half of it. Guidance is a text that a model carries out, as [Karpathy](https://www.youtube.com/watch?v=LCEmiRjPEtQ) described it in 2025. A control has to mean the same to every reader, so it needs exact words. |
| What changes when people see configuration in this way? | *J.* A sentence is no longer mistaken for a lock. A new idea of a maker gets a place, and not a new kind of file. And of every line one can ask whether it arrives. |
| Is it backed by mathematics, and does the mathematics pass? | Yes. Lean 4 has checked all 220 theorems, some of them with its library Mathlib, and none has a gap. They prove the theory. Whether real agents behave like it has to be measured. |

### A.2 One form for everything

**Table 14.** The format of agent configuration.

| Question | Answer |
|---|---|
| [What is the format that everyone can follow?](../024-one-form-for-every-file/) | Two halves, guidance and control. Two questions, *when* and *on*. Five words: `say`, `set`, `replace`, `perform`, `decide`. |
| [Does it take the place of skills, plugins, subagents, settings and tool servers?](../024-one-form-for-every-file/) | It can say what each of them does. A skill is a text with a moment, a plugin is a layer, and a tool server is a name and who performs it. |
| [Can it hold every property that an agent may have in the future?](../023-physical-properties/) | No form can say everything, which is proved. This one stays safe when something new appears: what a reader doesn't know counts as a no. And an item can name a program. |
| [Can we use it today?](../026-where-does-configuration-end/) | Yes, with Claude Code and Codex. `gal apply` writes one file into both, and says what an agent can't follow. No agent reads the form by itself. |
| [Could a folder such as `.claude` hold only this?](../026-where-does-configuration-end/) | Its maker would have to read the form. Until then the files of today are written from it. |
| [What becomes of Markdown files?](../025-which-file-holds-the-form/) | They stay. `AGENTS.md` and a skill are already items: a text, and when to say it. |
| [Who invented TOML, and is it the standard that we pursue?](../025-which-file-holds-the-form/) | Tom Preston-Werner, in 2013. It is the file that we chose and not the standard. The standard is the meaning. |
| [Do we need a new file format?](../025-which-file-holds-the-form/) | No. Of 877 formats five pass our questions, and TOML does the job with one more line. |
| [Are you sure that we don't need one of our own, close to the machine?](../027-what-is-possible-at-every-scale/) | Yes, for the file. A perfect one could save 42 microseconds for a file of the usual size, and a model needs seconds. What had to be invented is the meaning, and that is ours. |
| [How should it be better, then?](../027-what-is-possible-at-every-scale/) | The agent should read the file itself. Our hook starts a program for each action, which takes about 2 milliseconds. Inside a running program the same decision takes 4 microseconds. |
| [Is there a format below the query?](../027-what-is-possible-at-every-scale/) | Only inside one model. An instruction can be compressed into that model's numbers. This can be made from the file and can't take its place. |
| [What should the format be called?](../025-which-file-holds-the-form/) | *GAL*, for *governing agentic layer*. Its files end in `.gal`. A program for microarrays uses this ending too, and in the folder where agents look nobody does. |
| [Has anybody else a format with both halves?](../005-who-standardizes-what/) | One draft of October 2026 comes close. It keeps texts apart from what is enforced, and has two kinds of controls. It has no hooks, tools or conditions on the past. |
| [Are guidance and controls the architecture of the file?](../025-which-file-holds-the-form/) | Yes. Naming the two halves in the file also shows slips that nobody would see otherwise. |
| [Does it need a compiler?](../026-where-does-configuration-end/) | No. It needs a reader, something that follows the items, and a translator where an agent offers no place. |
| [Can context, transcript and memory go into the format, so that it is dynamic in every state?](../026-where-does-configuration-end/) | Yes. An item can look back at what happened, and a memory is an item that says what is in a file. The file stays the same, and the state changes. We proved that a small state is enough to know what each item says next. |
| [Then why are they separate files?](../030-what-an-agent-is-made-of/) | In one file an agent that may keep notes could rewrite its own rules, an editor would drop steps, and a password in a command would be shared with the project. The form is the same in both files. |
| [Which words are there besides these seven, and how few are enough?](../030-what-an-agent-is-made-of/) | We sorted 1,021 names of ten systems. Three words are enough: guidance, control and query. What the seven had left out is the world. |
| [Should what happened be kept in a format that others have, such as ATIF?](../030-what-an-agent-is-made-of/) | It could be. ATIF is made for evaluation and training, and holds what a rule asks for. A rule knows none of its words, so our own form needs one form less. |
| [Is that fast enough in a long session?](../030-what-an-agent-is-made-of/) | Yes. A step takes about 2 ms, up to the 100,000 steps that we tried, because four facts for each rule are kept. |
| [Can it be convenient and fast?](../026-where-does-configuration-end/) | One step takes 1.4 ms at the start of a session and 6.5 ms after 10,000 events. Kept in TOML, the history would take about 15 times as long to read, so it has the words of the form in JSON lines. |
| [Does it need a language of its own, close to machine code, safe in its use of memory and checked by mathematics?](../026-where-does-configuration-end/) | No new one. The form is a small language already. Our reader is written in Rust without unsafe code of its own. The rules were written a second time as a program in Lean and proved there, and the two gave the same answers in 3,000 cases, and in 1,000 more with actions of several parts. The source in Rust isn't proved. |
| [What is the simplest harness that can carry all of it?](../024-one-form-for-every-file/) | The loop itself. Ours has 161 lines, with the two functions and the form in it. |
| [How close is the form to what is possible?](../027-what-is-possible-at-every-scale/) | No single slip of 10,290 loosened a rule unseen, and a file is read in 40 microseconds. Whether people find it comfortable hasn't been asked. |
| [Is the file as short and as simple as it can be?](../027-what-is-possible-at-every-scale/) | A shorter one failed. It let slips through, and models wrote it worse. |

### A.3 How far it goes

**Table 15.** The scale and the limits.

| Question | Answer |
|---|---|
| [What would the best configuration do for somebody?](../019-what-is-possible/) | Arrive, hold, be clear, be easy to change and to take back, be shared with everyone, move to another agent, and be short. Table 3 says which of these wishes can come true. |
| [Is machine code the bottom?](../027-what-is-possible-at-every-scale/) | No. The bottom is one bit: one outcome for one action at one moment. Machine code is one way to carry it out. |
| [What about scaling up or out?](../027-what-is-possible-at-every-scale/) | Any number of agents equals one agent. The two halves are enough at every size. |
| [How many configurations are possible?](../027-what-is-possible-at-every-scale/) | $X^{T} \cdot S^{\,O \cdot T}$. For real sizes the number can't be pictured, and nearly all of them can't be written down. |
| [How many use cases are there?](../027-what-is-possible-at-every-scale/) | As many as people can describe. What can be given is the line around them (Table 3). |
| [Which limits does it have?](../027-what-is-possible-at-every-scale/) | What isn't known can only be guessed. What can't be refused can't be ruled out. Success can't be promised for every model. A context holds a limited number of bits, and no form says everything. |
| [How much does an average instruction file hold?](../023-physical-properties/) | About 25,000 bits after compression, where a context of a million tokens has room for 17.6 million. |
| [What will it be in thirty years?](../023-physical-properties/) | The same two functions. Models will need to be told less. What only a person knows will still have to be said. |
| [Would it explain agents that nobody has built yet?](../023-physical-properties/) | The proofs assume only that the model keeps nothing from one question to the next, so they hold for whatever answers. They don't say what it will do. |
| [Is this used by the largest makers already?](../018-better-than-the-labs/) | They have the parts, each under its own names. We found no maker with one form for all of them, and no proof that one is enough. |

### A.4 Practical questions

While this work was under way we collected 25 practical questions, and on 27 December 2026 a 26th. We registered each before measuring and answered them in [study 014](../014-how-does-it-reach-everyone/). Several answers concern whether a rule holds, which we leave to later work.

**Table 16.** Practical questions about agent configuration and what we found. *J* marks a judgement.

| Question | Answer |
|---|---|
| **Who needs it, and how it reaches them** | |
| Does configuration need its own Git hosting? | No. The same commit gave the same report from a clone, a plain folder and without a network. |
| Do a company's managed settings conflict with files in the project? | They can. One setting switches the project's rules off. They can also carry the same rule. |
| Is distribution needed with one provider? | Hardly. Its own settings and plugins do it. |
| With several providers? | Yes. One maker's managed settings did nothing for another's agent. |
| One change pushed into many repositories, or signed company rules? | Signed rules, for computers that joined and machines that a setup step prepares. Not tried in the makers' clouds. |
| Should a tool have managed settings of its own? | No. It should write into those of each maker. |
| Is there more to it than one company's need? | *J.* Copying files is easy to imitate. Tested answers per agent and version take continued work. |
| What problem do people have? | Not loaded, then not enforced (Figure 8). |
| Who has it most? | Teams with several agents. In 24.3% of projects, two agents together lose something. |
| Do people prefer to run it themselves? | Both sell. At five listed companies the hosted version earns 31 to 72% of revenue. |
| What do compliance rules ask? | A written baseline, approved changes, a check of what is set, and records. None that we read names coding agents. |
| Which features are missing? | A check that files, hooks and skills load. |
| Should guidance and controls be studied further? | In use, yes. 279 of 779 projects write a ban as text, and 20 of those have a control in a shared settings file. |
| Would makers gain from this split? | *J.* Fewer people would mistake advice for a lock. |
| Is an easy way to connect needed? | *J.* One command that needs no account. |
| Does it help with a single agent? | Yes. With Claude Code alone, 10.5% of projects with an `AGENTS.md` lose text. |
| Should it come as skills? | One short skill. 24 of 27 agents read the format as written. |
| As a plugin in the makers' marketplaces? | For the skill and the command. Rules have to be in a settings file. |
| [Is memory configuration?](../026-where-does-configuration-end/) | The rule that puts it in is guidance. What it holds is a state, and the model often writes it, so nobody approved it. For a single session it makes no difference whether one counts what it finds as configuration. |
| Are policies configuration? | A policy is a decision. The rule that carries it out is configuration. |
| How does a sandbox such as OpenShell relate? | It lists what an agent may open. A rule names what it may not. They fit together. |
| Does a rule hold everywhere the agent runs? | It did in a subagent. Files on a computer don't reach a maker's cloud. |
| Who may change it? | Usually nobody in particular. Of 243 projects with an owners file, 28 name an owner for an agent file. |
| How is a change tested first? | By comparing two scans. Its effect on work takes many tasks, 86 pairs in Table 11. |
| What does it cost? | The largest instruction file takes about 1,800 tokens at the median and 6,000 at the 90th percentile. |
| Does it age when the model changes? | In part. Over five versions of a model, what it could guess by itself rose from 80.0% to 92.2%. What only you know didn't get easier to guess (§ 17). |
| What if the service that delivers it is down, or a customer leaves? | A file in the project stays. A hosted service must also hand over the history. |

### A.5 Why our program is built as it is

**Table 17.** The choices behind `gal scan` and `gal send`.

| Question | Answer |
|---|---|
| [Which commands does it need?](../015-how-should-a-person-meet-it/) | Three. `gal scan` shows what arrives and how to fix the rest. `gal send` shows it to a team. `gal apply` writes one file into every agent, and came later, when the form was found. |
| [Why these names?](../017-which-words-and-colours/) | The 27 agents share no word for either. No single typing slip turns one command into another, which is proved. |
| [Why a command?](../016-what-should-it-be-built-with/) | *J.* It reads the files where they are, runs in a pipeline and serves every agent. A web page can't read them, and an extension serves one editor. |
| [Why Rust?](../016-what-should-it-be-built-with/) | One file of 0.6 MB reads 5,000 files in 9.4 ms. Go takes 12.3 ms, and JavaScript 37.8 ms with a file of 126 MB. Both would do. |
| [Does the service need a database?](../016-what-should-it-be-built-with/) | Not for a team. With files, the list of 1,000 projects takes 41 ms while 16 people ask at once, and 200 hard stops lost no report. |
| [Why Go for the service?](../016-what-should-it-be-built-with/) | It meets every need that we fixed before measuring, and one computer builds it for Linux, macOS and Windows. |
| One service, or many small ones? | Not studied. There is one small service, and nothing that we measured asks for a second. |
| Which sign-in should it have? | Not studied. The service asks for one shared word, and a team puts its own sign-in in front of the web page. |
| [Why Next.js for the web app?](../016-what-should-it-be-built-with/) | It meets the needs. A Go template shows the same page with a twentieth of the memory, so this part would be the first to rebuild. |
| [Why these colours?](../017-which-words-and-colours/) | Coloured words were hard to read in 8 of 8 terminals, so only a dot is coloured. In the web app, *yes*, *partly* and *no* were too alike for people with a colour blindness, and two of them changed. |
| [Is it better than the makers' programs?](../018-better-than-the-labs/) | At finding text that never arrives (§ 16). We looked at eight other jobs. None passed our test for building it. |

### A.6 What we don't know

**Table 18.** Questions that this research leaves open.

| Question | What is missing |
|---|---|
| Do people find the form easy to write and to read? | Nobody outside has used it. Three models have. |
| Do the other 25 agents fit, field by field? | We know that they have the same 19 kinds of mechanism. We haven't gone through their fields. |
| How much better does an agent work with a whole instruction file? | We measured single lines and one sentence. Others found no general gain in solved tasks [36]. |
| Will an agent read the form by itself? | Only its maker can decide that. |
| Which guidance makes one model work best? | This is the subject of work on contexts, and has to be measured for each model. |
| Does a rule hold in every place where a real agent runs? | This is the subject of enforcement, which follows this paper. |

## Appendix B. The theorems in Lean

Part VII prints every proof. They use the standard axioms of Lean, and nothing is left open. Table 19 says which formal statement stands behind which theorem of this paper.

**Table 19.** The theorems of this paper, their names in Lean, and what they assume.

| Here | In Lean | Study | What it assumes |
|---|---|---|---|
| Theorem 1 | `one_question_has_two_ends`, `the_controls_are_determined`, `the_guidance_is_determined`, `two_questions_are_not_one` | 023 | at each moment, one input so that only the answer to it counts |
| Theorem 3, first part | `nothing_else_can_be_seen` | 023 | nothing about the model |
| Theorem 3, second part | `effects_can_be_seen`, `inputs_can_be_seen`, `same_configuration_iff` | 023 | for the input: two answers with different consequences exist at that point |
| Theorem 5 | `every_property_follows_from_the_two`, `neither_follows_from_the_other`, `how_it_is_written_is_no_property` | 023 | nothing about the model |
| Theorem 4 | `every_harness_is_this_one` | 023 | the history keeps each answer and what came of it. Chance and the outside world are in the program's state |
| Theorem 2 | `World.lean`, all | 030 | the world answers the same way when everything that was done is the same |
| Theorem 6 | `Query.lean`, all | 023 | finitely many answers are looked at |
| Theorem 7 | `query_is_enough`, `without_query_no_model_counts` | 023 | the history keeps each event |
| Theorem 8 | `the_two_changes_are_enough`, `finitely_many_changes_for_work_that_ends`, `questions_change_no_consequence`, `consequences_change_no_question` | 023 | finitely many places, or finitely many answers and steps |
| Theorem 9 | `guidance_can_be_left_by_the_step_before`, `the_first_input_is_needed`, `no_guidance_removes_an_outcome` | 023 | nothing |
| Theorem 10 | `guidance_acts_through_context`, `enforced_iff`, `guidance_enforces_nothing`, `guidance_can_help` | 026 | nothing about the model |
| Theorem 11 | `to_go_on_is_one_run`, `what_a_memory_drops_is_lost`, `a_memory_is_enough`, `or_some_model_shows_it`, `a_memory_can_be_configuration` | 026 | nothing about the model |
| Theorem 12 | `Limit.lean`, all | 020 | a finite set of equally likely options, and a version for unequal ones |
| Theorems 13, 14 | `Forces.lean`, all | 021 | the same |
| Theorem 15 | `the_smallest_difference`, `controls_are_bits` | 027 | nothing |
| Theorem 16 | `how_many`, `places_are_counted`, `most_cannot_be_written`, `written_at_most`, `one_choice_at_each_moment` | 023, 027 | runs of a fixed length |
| Theorem 17 | `many_agents_are_one`, `a_chain_takes_its_length` | 027 | one agent acts at a time, in any order |
| Theorem 18 | `what_can_be_refused_can_be_enforced`, `what_cannot_be_refused_cannot` | 027 | the program carries out its controls |
| Theorem 29 | `another_model_can_do_the_same`, `no_property_belongs_to_the_model`, `lines_are_enough`, `one_configuration_tells_them_apart` | 029 | for the lines: a model that repeats what it is told |
| Theorem 30 | `absolute_iff`, `at_least_the_lead_and_one`, `the_lead_and_one_is_enough`, `each_can_be_first`, `worth_of_a_line` | 029 | a model gets right what it is told, and a line disturbs nothing else |
| Theorem 19 | `nobody_can_promise_success` | 027 | at every moment some answer doesn't finish the task |
| Theorem 20 | `guidance_can_be_written`, `controls_can_be_written`, `when_is_needed`, `on_is_needed` | 023 | finitely many events, answers and steps |
| Theorem 21 | `no_format_says_everything` | 023 | the texts of the form can be listed, which is true of every text format |
| The program that follows the form (§ 9) | `Follow.lean`, all | 026 | nothing about how a pattern is matched to a name |
| Theorem 22 | `an_old_reader_is_never_looser`, `the_new_is_refused` | 023 | the three rules named in § 7 |
| Theorem 23 | `a_lower_layer_never_loosens`, `order_is_no_matter` | 023 | the same |
| Theorem 24 | `moving_loses_nothing`, `the_file_is_no_matter`, `two_halves_lose_nothing` | 025 | the format can hold every item |
| Theorems 25 to 28 | `Possible.lean` | 019 | nothing about the agent |
| § 5, what fits | `what_fits` | 023 | a text of $N$ tokens out of $V$ settles at most $N \log_2 V$ free yes-or-no decisions |

**Arrival.** A project is a value of a type $P$, and an agent is a function from $P$ to what it receives, of type $R$. Theorems 25 to 28 follow from one elementary law. Let $k$ be what is kept and $w$ what is wanted, both functions of the same thing $x$. Then

$$\begin{array}{c}\exists f.\;\forall x.\; f(k(x)) = w(x)\\[2pt] \iff\; \forall x\,y.\; k(x)=k(y) \Rightarrow w(x)=w(y).\end{array}$$

What is wanted can be recovered from what was kept exactly when what was kept tells its cases apart. Theorem 26 takes the project and what is known about the agent as $k$, and the received text as $w$. Theorem 27 takes the received text as both. Theorem 28 is the mirror image: a function $m$ with $b(m(p)) = a(p)$ for all $p$ exists exactly when every value of $a$ is also a value of $b$. Theorem 25 is substitution in the equation of § 10.

The same law answers other questions about configuration. One project can serve all agents exactly when no two of them read the same place and should get different text. An edit can be undone from its result exactly when it never makes two projects equal, and always if the old state is kept. The [file with the proofs](../019-what-is-possible/formal/Possible.lean) has 21 theorems. The [limit](../020-what-is-a-configuration-worth/formal/Limit.lean) has six more: for a finite set of decisions, an agent is right about at most as many of them as there are different things that it can receive. Theorems 13 and 14 are among the 13 theorems on [the forces](../021-which-forces-act/formal/Forces.lean). No file has placeholders or added axioms.
