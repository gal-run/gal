# 030. What is an agent made of, and where does each part belong?

*23 December 2026. The [protocol](PROTOCOL.md) was written before anything was sorted or measured, and an [amendment](AMENDMENT-1.md) after the first results.*

## The answer

1. **An agent asks two things: the model and the world.** Guidance decides what the model is asked. Controls decide what the world is asked.
2. **Four things decide a whole run.** Two are written, guidance and controls. Two are given, the model and the world. None of them can be left out.
3. **One thing grows: the list of what was asked and what came back.** It is all that a run needs to go on. Context, session, memory and state are worked out from it.
4. **So the format needs three words: `guidance`, `control` and `query`.** The first two hold what somebody wrote, the third what happened.
5. **All three have one form, and they lie in two places.** The rules are in the project. What happened is on the person's computer, one file for each session.

## Which words are there?

We took every field name from ten published schemas: 2,152 fields with 1,021 different names. The versions are in [data/sources.json](data/sources.json). Each name got one of five kinds.

| Kind | Names | Examples | Where it belongs |
|---|---|---|---|
| rule | 304 | `instructions`, `tools`, `approval_policy`, `temperature` | written as `guidance` or `control` |
| event | 269 | `tool_call`, `stdout`, `decision`, `error` | a `query`, if a rule asks for it |
| given | 100 | `os`, `branch`, `context_window`, `rate_limits` | nowhere. It is the model or the world |
| worked out | 116 | `state`, `memory`, `total_cost_usd`, `tokens_after` | nowhere. It can be computed again |
| label | 232 | `session_id`, `title`, `icon_url` | nowhere, or beside the rest. It decides nothing |

No name needed a sixth kind. An AI agent, Claude Opus 5.6, sorted them with the patterns in [study/sort.py](study/sort.py), and no person has checked every name. All of them are in [data/fields.json](data/fields.json).

**A second sorter found no name outside the five kinds, and often chose another one of them.** GPT-6.3 Astra sorted all names again without knowing our answer, and could say "none of these" ([amendment 2](AMENDMENT-2.md)). It never did. It gave 64.5% of the names the same kind (Cohen's kappa 0.55). On whether a name needs a word in the form at all, it agreed in 74.2% (kappa 0.49). We had expected at least 0.6 for both. So the five kinds are enough, and the numbers in the table are one sorter's opinion. The most frequent difference is in 59 names such as `success`, `cost` or `input_tokens`: we said that they tell what happened, and the second sorter that they can be computed. The answers are in [data/second.json](data/second.json).

The founder's seven words fit in as well: guidance and controls are rules, a query is an event, the transcript is all events together, and context, session and memory are worked out. What the seven left out is the world.

## How few are enough?

With guidance *g*, controls *c*, the model *m* and the world *w*, one step adds one entry to the list *h*:

> *h* → *h* with *w*(*c*(*h*, *m*(*g*(*h*)))) added

[formal/World.lean](formal/World.lean) proves for every such agent:

| | What it says | Theorem |
|---|---|---|
| T1 | these four and the start decide the whole run | `four_things_decide` |
| T2 | none of the four can be left out | `none_can_be_left_out` |
| T3 | the world adds no third property: two configurations are the same exactly when their controls ask the same, and their guidance is the same wherever the answer matters | `same_iff`, `one_world_is_enough` |
| T4 | the list is enough to go on, and nothing goes on without it | `the_transcript_is_enough`, `the_transcript_is_needed` |
| T5 | a clock, chance and other agents are the world | `clock_and_chance_are_the_world`, `another_agent_is_the_world` |

## Where should each part lie, and in which form?

Four ways were put through the same use cases, with real files, real git and programs that write at the same time.

| Way | Cases that hold, of 19 | What fails |
|---|---|---|
| everything in one file | 13 | U4, U5, U7, U8, U10, C2 |
| **two files, both `.gal`** | **18** | C2 |
| two files, one JSON line for each step | 18 | C2 |
| two files, ATIF 2.0 for what happened | 18 | E4 |

**One file is out.** An editor that saves an old copy drops steps (U4). The file that the agent writes its notes into would hold its own rules (U5). A password in a command gets into git (U8).

**ATIF is a good format for another purpose.** The Agent Trajectory Interchange Format of Harbor and Google is made for "benchmark evaluation, debugging, visualization, Supervised Fine-Tuning (SFT), and Reinforcement Learning (RL)". It can hold everything that our rules ask for, which we hadn't expected: all 4,000 histories came back the same from its own fields. But a rule in GAL knows none of its words, so a person needs a table between what happened and what they write (E4). For 10,000 steps its file is 4.3 times as large and takes 2.5 times as long to read.

**Three ways are equal at 18, and the rule for that case decides:** the one with fewer forms to read. With `.gal` the rules and what happened are one form:

```toml
[[query]]
by = "model"
effect = "read"
target = "customers/a.csv"
allowed = true
```

Copy `effect` and `target` into a rule, and it is a rule about this step.

**This was close, and it depends on one choice.** In the first run ATIF had won, because other tools can read it (U14). The founder objected that this isn't what GAL keeps the list for. We added the cases on enforcement and context engineering and stopped counting U14, both after seeing the first results. Whoever counts U14 gets ATIF with 19.

**What no `.gal` file says today (C2):** how full the context is and what a run has cost. ATIF has fields for both. The programs that an agent starts don't get these numbers, and a budget is a question of enforcement and not of configuration.

## Is it fast enough?

Reading everything again at each step gets slower with every step. It isn't needed: [study 026](../026-where-does-configuration-end/) proved that four small facts for each rule are enough. `gal follow` now keeps them, and reads only what is new. These are the times of the program after the review in [study 026](../026-where-does-configuration-end/AMENDMENT-4.md), which made it look at more in each step.

| Steps so far | One step, before | One step, now | Everything again, after a rule changed |
|---|---|---|---|
| 1,000 | 2.0 ms | 1.8 ms | 2.6 ms |
| 10,000 | 6.5 ms | 1.9 ms | 9.2 ms |
| 100,000 | 51.2 ms | 1.9 ms | 77.1 ms |

Starting any program on this computer takes 0.6 ms of that. Only reading 10,000 steps takes:

| Form | Reader | Time | Size |
|---|---|---|---|
| `.gal` | small, for steps only | 1.6 ms | 0.90 MB |
| `.gal` | for all of TOML | 13.2 ms | 0.90 MB |
| JSON lines | JSON | 1.2 ms | 0.81 MB |
| ATIF 2.0 | JSON, only the fields that we need | 4.1 ms | 3.84 MB |

The small reader knows only what GAL writes itself, one word on each line. The file stays TOML, and both readers gave the same 2,000 strange texts back.

## What is in the product

`gal follow` keeps what happened as `[[query]]` in `~/.local/state/gal/history/SESSION.gal`, and a rules file can hold `[[query]]` too. Each use case has a test with the real program:

| Use case | Test |
|---|---|
| U1 a long session | `a_long_session_isnt_read_again_at_each_step` |
| U2 several actions at once | `several_actions_at_once_are_all_kept` |
| U3 the computer stops | `a_step_that_was_cut_is_noticed` |
| U4, U13 the rules change | `a_new_rule_knows_what_happened_before_it` |
| U5 the agent's own notes | `what_an_agent_writes_cant_change_a_rule`, with the real Claude Code and Codex |
| U6 strange text | `a_strange_text_stays_a_text` |
| U7, U8, U10 git, passwords, a closed folder | `a_session_leaves_nothing_in_the_project` |
| U9 two sessions | `sessions_dont_mix_and_only_what_is_needed_is_kept` |
| U11, U12 another computer, one file | `an_agent_can_be_handed_over_with_what_happened` |
| E1 the same decisions | `it_says_what_the_study_says`, `it_says_what_the_proved_program_says` |

**What it doesn't have:** a command that puts the rules and a session into one file (it is copying one text into another), an export to ATIF, and a word for cost or for a shortened context. When Claude Code shortens its context, it starts the session again, and then all texts that still apply are given again.

## What this doesn't show

- Two language models sorted the names, and they often chose different kinds. Only the names were compared, without their documentation. The ten systems are the ones that publish a schema.
- The list isn't the whole conversation. It holds what rules can ask for. The agent keeps the rest itself.
- The proofs are about the theory. The product is compared with them in 4,000 cases, and isn't proved itself.
- An agent that may run any command can also change the files in its person's home folder. A sandbox is the wall against that.
- The times are from one Linux computer.

## Repeat it

```sh
bash check.sh                                   # proofs, sorting, choice and numbers
python3 -I study/fields.py FOLDER               # gets the ten schemas at the same versions
uv run --no-project --with "atif[pydantic]==2.0.0" --with jsonschema python study/cases.py FOLDER
python3 study/speed.py PATH_TO_GAL PATH_TO_READERS && python3 study/choose.py
```
