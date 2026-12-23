# Every Harness Is One Loop: The Physical Properties of Agent Configuration

GAL Research · 23 December 2026

## Abstract

People configure coding agents with instruction files, rules, skills, commands, hooks, permissions, sandboxes, tool servers, subagents, plugins and settings. Claude Code documents 407 such files and fields, and Codex 609. We ask how many different things they are, and we use the rule of physics: only what can make a difference to an observation is a property. The answer is two. What goes into the model is one, and what comes of its answer is the other. We prove that nothing else about a configuration can be observed, whatever the model, and that every program around a model equals one loop with these two functions. We then derive one form for all configuration. An item has three parts, *when*, *on* and *then*, and five words. We tried to break it with the documentation of both agents. 549 of the 1,016 fields change what an agent does, and all of them fit. Its parts and words were fixed before we read Codex. Last, we measure how configuration ages. Over five versions of one model, the share of real project decisions that it guesses right rose from 80.0% to 92.2%. Decisions that only a person knows stayed at chance. So what a good engineer would guess loses its value with every version, and what only you can know keeps it.

## 1. Introduction

Whoever wants a coding agent to work in a certain way has many places to write it down. There are files with instructions, rules for some folders, skills, commands, hooks, permissions, a sandbox, tool servers, subagents, plugins and settings. Every maker has its own list, and the lists grow. The documentation of Claude Code names 407 kinds of files and fields [1], and that of Codex 609 [2]. Each new idea gets a new file.

It is easy to believe that this variety is in the nature of the thing. This paper shows that it isn't. We take one step back and ask what a configuration can do at all. The question has an exact answer, and it is small.

We make four contributions:

- a proof that a configuration has exactly two properties that can be observed, and that every harness, the program around a model [3], is one loop with two functions (Section 2);
- one form for everything that people write today, with proofs of what such a form can and can't do (Section 3);
- a test of that form on all 1,016 documented files and fields of two agents from different makers (Section 4);
- a measurement of which configuration gets old when models improve, over five versions (Section 5).

The mathematics is elementary, and its ingredients are known. We claim its use: it says what agent configuration is, and it says so for agents that don't exist yet.

## 2. Two properties and no more

**What a property is.** The files of two projects can look very different and still have the same effect. So we don't start from files. We call something a property of a configuration if it can make a difference to something that one can observe. What one can observe of an agent is its *run*: the list of everything that happened.

**The loop.** Let $h$ be what happened so far. An agent repeats one step:

$$o = \mathit{model}\bigl(\,g(h)\,\bigr), \qquad h' = h + c(h,\,o).$$

The function $g$ makes the model's input from what happened so far. The input is all that the model gets, its text and its settings. The choice between several models is such a setting. The model gives an answer $o$. The function $c$ says what comes of that answer, which is one more event. We call $g$ the *guidance* and $c$ the *controls* (Figure 1).

![**Figure 1.** Every harness is this loop. A person can configure the two blue boxes and nothing else. The words below them are what makers call the parts today.](figures/loop-wide.svg)

**Theorem 1 (nothing else can be observed).** Two configurations with the same $g$ and the same $c$, wherever a run can come, give the same run with every model. The other way round, if no model can tell two configurations apart, then every answer has the same consequence in both, and the same goes in wherever the answer matters.

A *model* is whatever answers. We assume nothing about it. It can be better than any we know, it can be a person, and it needn't answer the same way twice.

**Theorem 2 (one loop is enough).** Take any program around a model. It may have a state of any kind, such as files, a memory, tools, subagents and the outside world, and any rule for moving on. Then there are two functions $g$ and $c$ with which the loop gives the same run, with every model.

The idea of the proof is that a state is nothing but a summary of the past. If every answer and what came of it are written down, the state can be worked out from them. So a harness needs no other memory than its history. That a machine is known by its behaviour is an old insight about automata [4]. We checked both theorems, and all others in this paper, with the proof assistant Lean 4 [5]. Appendix A lists them.

**What follows.** The names, the formats and the places of configuration files aren't properties. A rule, a skill and a command are all texts that go in, and they differ only in the moment. A permission, a hook and a sandbox are all decisions about an action, and they differ only in who decides. In Figure 1 there is no third box for a future invention, because there is no third place where it could act.

> **Result 1.** A configuration is two functions: what goes into the model, and what comes of its answer. Every harness, also one that nobody has written yet, is the same loop around them.

## 3. One form for everything

If all configuration is two functions of the past, one form can hold it. An *item* says when it applies, on which action, and what happens then:

- `when`: what has happened? After an event, just now, after so many events, or when a program says yes.
- `on`: which action, and whose? Without this part, the item acts before the model answers.
- `then`: one of five words.

**Table 1.** The five words, and what each does in the two places.

| Word | Before the model answers | On an action |
|---|---|---|
| `say` | a text goes in | a text goes back with the result |
| `set` | settings of the model | settings of whoever performs it |
| `replace` | changes what goes in | changes the action |
| `perform` | a program runs now | a program performs it |
| `decide` | does the loop go on? | does it happen? allow, ask or deny |

A project, a plugin, a company and a person each have a list of items, called a *layer*. A configuration is a list of layers, the highest rank first. Table 2 shows how today's parts look in it. No list of single actions can say the last row, because it looks back.

**Table 2.** What people write today, as items.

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

In a file, it looks like this:

```toml
[[item]]
then.say = "Use pnpm."

[[item]]
when.after = { effect = "read", target = "test/*" }
then.say = "The tests are slow. Run one at a time."

[[item]]
on = { effect = "read", target = "secrets/*" }
then.decide = "deny"

[[item]]
when.after = { effect = "read", target = "customers/*" }
on = { effect = "send" }
then.decide = "ask"

[[item]]
on = { effect = "search" }
then.perform = "web-search"
```

Nobody has to rewrite an `AGENTS.md` or a skill for this. Each is already an item: a text, and when to say it.

What can such a form do, for good? Four more statements are proved.

**Theorem 3 (enough for every finite agent).** For every agent with finitely many events and steps there is a list of items that says exactly what goes in and what comes of each answer. Without `when`, or without `on`, some rules can't be said.

**Theorem 4 (no form is enough for everything).** With endlessly many possible actions, every form misses some rule. This holds for each form that will ever be proposed. It has one remedy: an item can name a program that decides.

**Theorem 5 (safe with new words).** A reader that doesn't know some words of a configuration can be built so that it never allows more than one that knows them all. An action that nobody has thought of is refused until the highest layer names it.

**Theorem 6 (safe with strangers).** An added item in a lower layer can restrict the agent and can't free it. The order of the items doesn't matter.

Theorems 5 and 6 hold under rules that a harness has to keep: the strictest decision wins, only the highest layer can allow, and what a reader doesn't understand counts as a no. They answer how a form can last. It can't foresee every property, but it can stay safe when one appears.

We wrote the loop, its two functions and the form in Python, in [one file](../024-one-form-for-every-file/form/form.py) of 161 lines with the standard library only. 41 tests run one example of each kind of file through it, and attack it.

## 4. Two real agents

A form is easy to praise and hard to test, so we looked for a field that doesn't fit. We listed every documented file and field of Claude Code, wrote down the rules for sorting them, and asked of each: does it change what the agent does, and if so, which word says it? A field that needs a word of its own would have refuted the idea.

Our first version of the form failed. Of the 221 fields of Claude Code that change the agent, 43 couldn't be said. There were only three reasons: rules about somebody other than the model, things that start by themselves, and changes of what goes in. After the repair the form had five words where it had six before.

Then we kept its parts and words fixed and turned to Codex, which another company makes. **All 328 of its fields that change the agent fit, and no part or word was added** (Table 3). We did correct one condition in that time: `just` had missed what the harness itself does. A review found it, and no field of Codex had asked for it. Four things looked as if they needed something new: a second model that approves actions, a token budget with a reminder, a goal that keeps the agent going, and a command in the background. Each of them runs in our tests with the same words.

**Table 3.** The documented files and fields of two agents, read on 23 December 2026.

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

**What works today.** No agent reads this form. A program can write each agent's own files from it, as far as they go. We gave three folders in the form to the real Claude Code and the real Codex. In all three, both agents got the project's instructions and the description of a skill, and Claude Code refused to read a protected file. Rules of this kind have no translation for Codex in our program yet, and it says so.

One detail shows why agents have to be tested and not only read about. Since version 0.176, Codex tells its model the names of skills and not their descriptions, unless a setting changes it. We gave it a task that belonged to one of six skills, eight times each. When the skill's name said the task, Codex used it in 8 of 8 tries with and without the description. When the name didn't, it used it in 8 of 8 tries with the description and in 2 of 8 without.

> **Result 2.** Three parts and five words hold all 549 documented fields with which two makers let people change an agent.

## 5. What gets old

Models get better. Will there be anything left to configure? In our earlier paper [6] we showed what a missing decision costs. If $m$ bits of it are missing, no agent gets it right more often than

$$P = 2^{-m}.$$

This is the guessing probability of information theory [7]. A better model can change this result in one way only: it already knows some of the bits.

We measured how fast that happens. From public projects we took 694 decisions that their instruction files record, each a closed choice such as the package manager. Five versions of Claude Opus had to choose, from the project's name, its main language and the names of the files in its top folder. Then they chose between made-up options with two bits missing. Figure 2 shows both.

![**Figure 2.** The same 694 real decisions for five versions of a model, and 192 made-up ones for each (384 for the newest). Bars are 95% intervals for the real decisions and 99% for the made-up ones. The grey line is the limit, 25%.](figures/ages.svg)

On the real decisions, every version was better than the one before, from 80.0% to 92.2%. On the same decisions, 101 were right only with the newest version and 16 only with the oldest (exact McNemar test, $p = 2.9 \times 10^{-16}$). On the made-up ones, all five stayed at the limit.

So guidance has two kinds of content. The first is what a good engineer would do anyway. Each version of the model knows more of it, and writing it down helps less. The second is what only you can know: which of two names is yours, what you decided, and what may never happen. No model can guess that better than chance, now or later.

> **Result 3.** The better the model, the less there is to tell it. What stays is what only you know, and it costs the same as on the first day when it is missing.

## 6. How much room is left

Information is physical [8]. To erase one bit costs a least amount of energy, which has been measured [9]. Does that ever limit a configuration? In 782 public projects the largest instruction file had 7,047 characters at the median, which compress to 25,424 bits. A context of a million tokens holds at most 17.6 million bits, about 700 times as much. To erase it all would cost at least $5 \times 10^{-14}$ joules. One median text prompt of a large service takes 864 joules [10], which is $10^{16}$ times more. At the pace of recent years, with a doubling of efficiency every 2.29 years [11], computers would need about 123 years to get there.

One physical cost stays. When an agent has to ask, the question must travel. To the other side of the Earth and back takes at least 133 milliseconds. What it was told, or what a control enforces, needs no question.

## 7. Related work

De Macedo defines a harness by conditions that are necessary and sufficient, in words [3]. Barbaste and others read the source code of eleven harnesses, find seven parts that all share, and give a minimal one of 90 lines [12]. Our Theorem 2 says why such a small one can exist. Jia and others describe the context of agents formally, to compare designs [13]. Tirmazi and others prove what is lost when a context is shortened [14], which is one word of our form, `replace`. The loop of thinking and acting goes back to ReAct [15].

The controls have an older theory. Schneider showed which security rules a monitor can enforce by watching what a program did so far [16]. Ligatti and others added monitors that can also suppress and insert actions [17]. Our `decide`, `replace` and `perform` do this to a model's actions, and `when` is the past that such a monitor keeps.

Our own earlier draft of a standard ([study 007](../007-the-foundation/README.md)) had one kind of item for guidance and one for controls. The new form keeps its effects, such as reading a file, and its layers, and needs only one kind of item.

We searched for a proof that all harnesses are one loop with two functions, and for a measurement of how the value of instructions changes between versions. We found neither. A search can miss things.

## 8. What this doesn't show

- **Whether a rule holds.** The loop says what comes of an answer. If the real program lets the model get around a control, its $c$ isn't the one that was written. That is a question for tests of enforcement.
- **That the form is easy.** It can say everything that a finite agent does. The list may still be long, and nobody outside our team has used it.
- **That each field works.** We sorted fields by their documentation. The tests run one example for each kind of file, and not all 549 fields.
- **All agents.** We went through two of them. An earlier study found the same 19 kinds of files over 27 agents, so we expect no surprise, but we haven't looked.
- **Thirty years.** Five versions come from one maker. A newer model may also have seen more of these public projects. That is one way to know more, and we can't tell it from others.
- **The proofs are about the rules**, and the tests connect them to the program.

## 9. Conclusion

A configuration has two properties. Everything that people write for an agent today, in more than a thousand files and fields, is one of two things: something that goes in, or something that decides what comes out. Makers will go on inventing names. The loop won't change, because there is no other place to act.

For people who write configuration, this means less work. Leave out what a good engineer would guess. Write down what only you know. Put what must never happen into a control, where it doesn't depend on the model.

Data, proofs and programs are in our studies [023](../023-physical-properties/) and [024](../024-one-form-for-every-file/). Each was registered before it was measured, and each comes with a script that checks its numbers.

## References

1. Anthropic. Claude Code documentation. [code.claude.com/docs](https://code.claude.com/docs/en/settings-reference), read 23 December 2026.
2. OpenAI. Codex documentation. [learn.chatgpt.com/docs](https://learn.chatgpt.com/docs/config-file/config-reference), read 23 December 2026.
3. S. Oliveira de Macedo. What makes a harness a harness: Necessary and sufficient conditions for an agent harness. [arXiv:2606.10106](https://arxiv.org/abs/2606.10106), 2026.
4. J. J. M. M. Rutten. Universal coalgebra: A theory of systems. *Theoretical Computer Science*, 249(1):3–80, 2000. [doi:10.1016/S0304-3975(00)00056-6](https://doi.org/10.1016/S0304-3975%2800%2900056-6).
5. L. de Moura and S. Ullrich. The Lean 4 theorem prover and programming language. In *CADE*, 2021. [doi:10.1007/978-3-030-79876-5_37](https://doi.org/10.1007/978-3-030-79876-5_37).
6. GAL Research. Written but not read: How project configuration gets lost in coding agents. [Our first paper](configuration.md), 2026.
7. R. König, R. Renner and C. Schaffner. The operational meaning of min- and max-entropy. *IEEE Transactions on Information Theory*, 55(9):4337–4347, 2009. [doi:10.1109/TIT.2009.2025545](https://doi.org/10.1109/TIT.2009.2025545).
8. R. Landauer. Irreversibility and heat generation in the computing process. *IBM Journal of Research and Development*, 5(3):183–191, 1961. [doi:10.1147/rd.53.0183](https://doi.org/10.1147/rd.53.0183).
9. A. Bérut, A. Petrosyan and S. Ciliberto. Information and thermodynamics: Experimental verification of Landauer's erasure principle. [arXiv:1503.06537](https://arxiv.org/abs/1503.06537), 2015.
10. C. Elsworth, K. Huang, D. Patterson, I. Schneider, R. Sedivy, S. Goodman, B. Townsend, P. Ranganathan, J. Dean, A. Vahdat, B. Gomes and J. Manyika. Measuring the environmental impact of delivering AI at Google scale. [arXiv:2508.15734](https://arxiv.org/abs/2508.15734), 2025.
11. A. Prieto, B. Prieto, J. J. Escobar and T. Lampert. Evolution of computing energy efficiency: Koomey's law revisited. *Cluster Computing*, 28(1), 2024. [doi:10.1007/s10586-024-04767-y](https://doi.org/10.1007/s10586-024-04767-y).
12. P. Barbaste, T. Darrigol, G. Vu and T. Wiltberger. Harness engineering: Anatomy, architecture, and evolution of coding agents. A source-code study of eleven systems. [arXiv:2609.00006](https://arxiv.org/abs/2609.00006), 2026.
13. H. Jia, K. Kawaharazuka and K. Okada. Toward formalizing LLM-based agent designs through structural context modeling and semantic dynamics analysis. [arXiv:2602.08276](https://arxiv.org/abs/2602.08276), 2026.
14. H. Tirmazi, S. Markelon, A. Bishop and M. Mitzenmacher. Context compaction theory. [arXiv:2608.01326](https://arxiv.org/abs/2608.01326), 2026.
15. S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. Narasimhan and Y. Cao. ReAct: Synergizing reasoning and acting in language models. [arXiv:2210.03629](https://arxiv.org/abs/2210.03629), 2022.
16. F. B. Schneider. Enforceable security policies. *ACM Transactions on Information and System Security*, 3(1):30–50, 2000. [doi:10.1145/353323.353382](https://doi.org/10.1145/353323.353382).
17. J. Ligatti, L. Bauer and D. Walker. Edit automata: Enforcement mechanisms for run-time security policies. *International Journal of Information Security*, 4(1–2):2–16, 2005. [doi:10.1007/s10207-004-0046-8](https://doi.org/10.1007/s10207-004-0046-8).

## Appendix A. The theorems in Lean

All statements are in [Properties.lean](../023-physical-properties/formal/Properties.lean) and [Format.lean](../023-physical-properties/formal/Format.lean). They use the standard axioms of Lean and nothing that is left open.

**Table 4.** Which formal statement stands behind which theorem.

| Here | In Lean | What it assumes |
|---|---|---|
| Theorem 1, first part | `nothing_else_can_be_seen` | nothing about the model |
| Theorem 1, second part | `effects_can_be_seen`, `inputs_can_be_seen` | for the input: two answers with different consequences exist at that point |
| Theorem 1, both parts | `same_configuration_iff` | the same, at every point |
| Theorem 2 | `every_harness_is_this_one` | the history keeps each answer and what came of it. Chance and the outside world are in the program's state |
| Theorem 3 | `guidance_can_be_written`, `controls_can_be_written`, `when_is_needed`, `on_is_needed` | finitely many events, answers and steps |
| Theorem 4 | `no_format_says_everything` | the texts of the form can be listed, which is true of every text format |
| Theorem 5 | `an_old_reader_is_never_looser`, `the_new_is_refused` | the three rules named in Section 3 |
| Theorem 6 | `a_lower_layer_never_loosens`, `order_is_no_matter` | the same |
| Section 6 | `what_fits` | a text of $N$ tokens out of $V$ settles at most $N \log_2 V$ free yes-or-no decisions |
