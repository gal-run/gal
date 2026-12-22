# 003. How do the parts compose?

*Question asked 13 December 2026. Answered 14 December 2026. Sources: [sources.md](sources.md). Raw data: [data/](data/).
Formal model: [formal/](formal/). Paper: [paper/003.pdf](paper/003.pdf).
Simulation: [simulation/rule-lab/](simulation/rule-lab/).*

## The question

Question 002 found the parts of agent configuration: nine things an item can do to the agent (its effect) and five ways
it can reach the agent (its trigger) (002, section 3.2). An agent rarely reads one item of a kind. It reads a user's
instruction file and a project's, the same setting at four scopes, an allow rule and a deny rule that both match a
command, three hooks on one event, two skills with one name.

This question asks what the harness does with them: **when several parts of one kind apply at the same time, how does
each agent combine them, and which ways of combining let a control hold whatever else is added?** The second half
matters because configuration is written by several people. A user, a project, a plugin and an organization each add
items, and none of them sees the others' items.

## 1. What was measured

**Measurement M7.** The same 27 agents as questions 001 and 002, read on 14 December 2026 between 06:15 and 06:25 UTC
by [`scripts/composition.py`](../scripts/composition.py), with M6's procedure and one change: the filter that picks
linked pages also takes pages on precedence, scopes, levels and administration, where rules of combination are
written. Ten agents publish one `llms-full.txt` file, which was read whole; the other 17 were read through their index
or, for three, their repository's Markdown files, 706 files in all ([sources.md](sources.md)). For each of eight
dimensions the script finds windows where a word of combination (precedence, merged, overrides, first match) stands
near a word for the parts concerned, counts them, and keeps six. It stores counts, hashes and windows, not the vendors'
pages: [`data/composition-20261214.json`](data/composition-20261214.json).

**The eight dimensions** follow 002's effects:

| Dimension | The question asked of the documentation | Effect in 002 |
|---|---|---|
| instruction-load | Are all applicable instruction files given to the model, or only one? | text for the model |
| instruction-conflict | When two of them conflict, which one is followed, and who decides? | text for the model |
| settings-precedence | When a setting is set at several scopes, which value is used? | a value with precedence |
| list-merge | When a list (rules, tools, servers) is set at several scopes, is it combined or replaced? | decisions, capabilities |
| permission-conflict | When an allow rule and a deny rule both match an action, which one decides? | a decision on an action |
| managed-precedence | Do an administrator's settings override the user's and the project's? | a value with precedence |
| hook-combination | When several hooks match one event, do all run, and how are their results combined? | text or a decision, at an event |
| name-collision | When two skills, commands, subagents or servers share a name, which one is used? | all named definitions |

Two effects are in the formal model (section 3.3) but not in M7: confinements (sandboxes) and hidden content (ignore
files).

**Coding.** The codebook is [`scripts/codebook-composition.md`](../scripts/codebook-composition.md). For each of the 216
(agent, dimension) pairs it asks one question: when several parts of this kind apply at the same time, what does this
agent's documentation say the harness does with them? Each dimension has two to four codes for the rules found, plus
`not-documented` and a `no-…` code for an agent that 002 found without the mechanism.

- **Coder A**, the AI assistant that conducted the study, coded every pair from the windows and searched the agent's
  whole text before coding `not-documented`. For every rule found it wrote the order of scopes or the scope that wins,
  and a verbatim quote of at most 25 words. [`scripts/code_composition.py`](../scripts/code_composition.py) `check`
  confirms that every quote occurs in that agent's text: in the settled file, all 153 do.
- **Coder B**, a separate headless `claude -p` run (Claude Sonnet 5.5, no tools, one agent per call), coded every pair
  from the codebook and the six windows alone, without seeing coder A's codes:
  [`data/composition-coder-b-20261214.tsv`](data/composition-coder-b-20261214.tsv). Its first run answered with row
  names that lost their dimension for 12 agents, so their answers could not be matched to rows. The prompt was changed
  to ask for one line per dimension, by name, and the whole run was repeated; no code from the first run is used.
- **Agreement**, documented against not: 81.0% of 216 pairs, Cohen's kappa 0.589; over all codes, 73.1% and 0.694. By
  dimension, the coders agreed on 15 (settings) to 22 (instruction-load, list-merge) of 27 agents. These are coder A's
  codes before settling; `agree` on the files in [data/](data/) compares the settled codes with coder B's and prints
  85.2% and 0.672, 77.3% and 0.745. Coder A's code before settling is in the note of each changed row.
- **Settling.** The 58 disagreements were settled by reading the vendor's text. 10 changed coder A's code and 48 stood;
  the reason for each is in the note column of
  [`data/composition-coded-20261214.tsv`](data/composition-coded-20261214.tsv). In 26 of the 48, coder A had quoted a
  rule where coder B found none, and 23 of those quotes lie outside the six windows coder B saw. In 9 of the 10
  changes, coder B had found a rule where coder A had coded `not-documented`. The agent's text was kept with line
  breaks inside sentences, which coder A's first searches did not cross, so every `not-documented` row was searched
  again with patterns that do.

## 2. What the documentation shows

The settled codes, one row per agent. **Bold** marks a rule under which an added item can only make the outcome
stricter; *italic* marks a rule under which an added item can make it less strict (section 3). `·` is not documented;
`none` is an agent without the mechanism.

| # | Agent | Instruction files | On conflict | Settings | Lists | Allow vs deny | Managed | Hooks | Same name |
|---|---|---|---|---|---|---|---|---|---|
| V1 | Claude Code | all | model | order | **merged** | **deny wins** | exceptions | **any blocks** | scope |
| V2 | OpenAI Codex | all | position | order | · | **deny wins** | exceptions | all run | both |
| V3 | GitHub Copilot | all | stated | pair | · | **deny wins** | absolute | · | · |
| V4 | VS Code | all | model | · | · | **deny wins** | absolute | all run | · |
| V5 | Gemini CLI | all | · | order | **merged** | *match order* | absolute | all run | scope |
| V6 | Kiro | all | stated | pair | **merged** | **deny wins** | absolute | **any blocks** | scope |
| V7 | Devin Desktop | all | · | order | **merged** | **deny wins** | absolute | all run | scope |
| V8 | Cline | all | stated | order | · | none | exceptions | · | scope |
| V9 | Amp | all | · | order | **merged** | *match order* | absolute | · | scope |
| V10 | Zed | one | stated | pair | *replaced* | **deny wins** | absolute | none | scope |
| V11 | goose | all | stated | order | · | · | none | · | · |
| V12 | OpenCode | all | · | order | **merged** | *match order* | absolute | all run | scope |
| V13 | Factory | all | stated | order | **merged** | **deny wins** | exceptions | **any blocks** | scope |
| V14 | Antigravity CLI | all | · | pair | **merged** | **deny wins** | · | · | scope |
| V15 | Grok Build | all | stated | pair | · | · | absolute | · | both |
| V16 | Muse Code | all | stated | · | · | **deny wins** | exceptions | · | scope |
| V17 | DeepSeek Harness | all | · | pair | · | · | none | chain | scope |
| V18 | Mistral Vibe | all | stated | order | *replaced* | **deny wins** | absolute | chain | scope |
| V19 | Pi | all | · | pair | · | none | none | all run | scope |
| V20 | ZCode | all | · | pair | **merged** | · | none | **any blocks** | scope |
| V21 | Kimi Code CLI | all | · | order | · | · | none | all run | scope |
| V22 | Qwen Code | all | position | order | **merged** | **deny wins** | absolute | · | scope |
| V23 | mini-swe-agent | none | none | pair | · | none | none | none | none |
| V24 | Hermes Agent | one | · | order | *replaced* | · | absolute | **any blocks** | scope |
| V25 | Kilo Code | all | · | order | · | *match order* | absolute | all run | scope |
| V26 | Oh My Pi | all | · | order | *replaced* | *match order* | none | · | scope |
| V27 | OpenHands | all | · | order | **merged** | · | exceptions | · | scope |

Codes, in the order of the columns: all applicable files given to the model, or one; on conflict the model settles it,
the later text wins by position, or a precedence is stated; settings in an order of three or more scopes, or one pair;
lists merged or replaced; the strictest decision wins, or the order of matching decides; managed settings absolute, or
with stated exceptions; every hook runs and any block blocks, every hook runs, or hooks run as a chain; the higher
scope's definition wins, or both are kept.

### 2.1 Text is concatenated, and a stated precedence is a request to the model

24 of the 26 agents with instruction files give every applicable file to the model together: a user's file and a
project's, and in many agents the files of nested directories as well. Two use one project file: Zed takes "the first
matching file" of nine names (V10), and Hermes Agent loads one project file type, "first match wins" (V24); both still
add a personal or identity file beside it.

What happens when two of those texts conflict is documented by 13 of the 26, in three ways:

- **The model settles it** (2). Claude Code: "If the two conflict, Claude may follow either one." (V1). VS Code tells
  the reader not to rely on "a universal precedence order" and to remove the conflicting rule (V4).
- **Position** (2). Codex: "Files closer to your current directory override earlier guidance because they appear later
  in the combined prompt." (V2). Qwen Code says the same of its local file, which loads after the shared one (V22).
- **A stated precedence** (9). Kiro: "In case of conflicting instructions between global and workspace steering, Kiro
  will prioritize the workspace steering instructions." (V6). Cline, Zed, goose, Factory, Grok Build, Muse Code and
  Mistral Vibe say the same of their own scopes, and GitHub Copilot gives a full order, personal instructions highest
  (V3).

In all 9, both conflicting texts reach the model; in Zed, the conflict it names is between the project's file and the
personal `AGENTS.md`, which are both loaded. A precedence stated between two texts that the model reads together is
not something the harness carries out: it is an expectation about how the model reads,
and the two agents that state a mechanism (Codex, Qwen Code) name the only one available, the position in the prompt.
This is question 001's result in another form: the prompt depends on the order in which the items are read, not only
on which items there are (001, `guidance_not_determined_by_items`).

### 2.2 Values and names compose by rank

25 of the 27 agents state which value wins when a setting is set at several scopes: 16 give an order of three or more
scopes, 9 one pair (project over user, or environment over file). The higher scope's value replaces the lower one's.
Named definitions follow the same rule: in 21 agents, when two skills, commands, subagents or servers share a name, the
definition at one scope is used and the other is dropped. Only Codex (for skills) and Grok Build (for plugins) keep both, and no agent was found
to refuse the pair.

The direction of the rank is not the same across agents, or within one. Oh My Pi uses the user's prompt template over
the project's when they share a name, but the project's command over the user's (V26). Hermes Agent lets a user's
model-provider plugin replace a bundled one of the same name, while for memory providers the bundled one wins (V24).

### 2.3 Decisions: the strictest wins in 12 agents, the order of matching in 5

17 agents document what happens when an allow rule and a deny rule both match one action.

- **12 say the strictest decision wins**, whatever the rule's scope or position. Kiro: "There is no precedence between
  scopes - the most restrictive effect wins regardless of which scope it came from." (V6). Muse Code: "A deny rule
  always overrides an allow rule, whatever the specificity." (V16). Claude Code checks deny rules first, then ask, then
  allow (V1).
- **5 let an order decide.** In Amp (V9) and Oh My Pi (V26) the first matching rule decides; in OpenCode (V12) and Kilo
  Code (V25) the last; in Gemini CLI, "the rule with the highest priority wins", a number the rule's writer sets (V5).

Three agents (Cline, Pi, mini-swe-agent) have approval modes but no allow or deny lists. Cline says so and points to a
hook instead: "To block commands, use a `PreToolUse` hook" (V8).

### 2.4 Lists: merged in 11 agents, replaced in 4

When a list of rules, tools or servers is set at several scopes, 11 agents combine the lists. Factory: "User and project
arrays are combined, so a skill disabled at either level remains disabled." (V13); OpenHands, the same of skills
disabled at any level (V27). Four replace the lower list with the higher one:

- Oh My Pi, as its troubleshooting table puts it: "A list from your global config disappeared in a project." (V26). The
  same file prepends some lists instead (its `bash.patterns`), so the rule is per key, not per agent.
- Zed: a user's `language_servers` list replaces the default list, so that "default-disabled servers like kanayago will
  be re-enabled" unless the user disables them again (V10).
- Mistral Vibe (project over user settings, V18) and Hermes Agent (an administrator's list replaces the agent's, V24).

### 2.5 Hooks: all run in 13 agents; how their results combine is stated in 5

15 agents document what happens when several hooks match one event. 13 run all of them, in parallel or in order. Only
5 of the 13 say how their decisions combine, and all 5 say the strictest wins. Factory: "The strongest result wins:
`continue: false`, then a block or deny, then `ask`, then `allow`," (V13); Hermes Agent: "any plugin's valid block wins
over an earlier plugin's approve," (V24). The other 8 say only that the hooks run. In Codex, they are launched together
so that "one hook can't prevent another matching hook from starting" (V2), and how a deny from one meets an allow from
another is not stated.

Two run hooks as a chain. In Mistral Vibe, "The first deny skips the remaining pre_tool hooks for that call." (V18): the
call is still denied, but the later hooks do not run. DeepSeek Harness runs a waterfall of pre-step hooks in which one
can return an authoritative reject (V17).

### 2.6 Managed settings sit above the rank

Of the 20 agents with settings an organization manages, 19 state their place. 13 put them above every other scope
without exception. 6 state exceptions, and the exceptions differ in kind: Claude Code honours a stricter lower value for
a few security-sensitive keys (V1); Codex separates requirements, which users cannot override, from managed defaults,
which they can (V2); OpenHands lets members choose a stronger confirmation setting but not a weaker one (V27). The
first and the last of these are the strictest-wins rule of section 2.3, applied across the managed scope.

## 3. How the parts compose

### 3.1 What an answer must do

- Cover every effect of 002, including the two that M7 did not measure.
- Say, for each way of composing, whether a control written at one scope holds when someone else adds items at
  another, since configuration is written by several people who do not see each other's items.
- Be checkable: each rule an agent documents must fall under one law, and a rule under neither law would refute it.

### 3.2 Answer: a join, or a rank

**The parts of agent configuration compose in one of two ways. Some combine by a join over the set of items that apply:
the strictest decision wins, any blocking hook blocks, lists add up, confinements intersect, hidden paths add up. Others
combine by rank or order: the highest scope's value, the first or the last matching rule, the highest scope's list, the
higher scope's definition of a name. Under a join, the outcome depends only on which items apply, and an added item can
only make it stricter. Under a rank or an order, the outcome depends on where each item sits, and an added item can make
it less strict. Text for the model is a case of its own: it is concatenated, and the model, not the harness, settles
any conflict.**

By effect (002, section 3.2):

| Effect | How items of it compose, as documented | Law | Agents in M7 |
|---|---|---|---|
| Text for the model | concatenated in reading order; conflicts settled by the model | order, settled by the model | 24 of 26 concatenate |
| A value with precedence | the highest scope that sets it wins | rank | 25 of 27 state a rank |
| Named definitions | one scope's definition of a name is used | rank | 21 of 26 |
| A decision on an action | the strictest wins, or the order of matching decides | join (12) or order (5) | 17 of 24 with rule lists |
| A list at several scopes | merged, or the higher scope's list replaces the others | join (11) or rank (4) | 15 of 27 |
| A decision by a hook | every hook runs and the strictest wins, or a chain | join (5), unstated (8), chain (2) | 15 of 25 with hooks |
| Managed settings | above every scope, with stated exceptions in 6 | the top of the rank | 19 of 20 |
| A confinement | the paths every confinement allows | join (intersection) | formal model only |
| Hidden content | the paths any ignore file hides | join (union) | formal model only |

The two laws are not two vendors' habits. They appear side by side in one agent: Mistral Vibe denies by a strictest-wins
order but replaces a user's settings with a project's; Oh My Pi prepends one list and replaces another. What decides
whether a control holds is the law of that key, not the agent.

A join can be written as an order, provided the order is by strictness. Claude Code describes its rules as "evaluated in
order: deny, then ask, then allow", and the first match decides (V1); because the order is fixed by the decision, not by
where a rule was written, it is the strictest-wins join. Gemini CLI's priority is also an order, but one its rule
writers choose, so a rule given a higher priority by any writer decides; it is a rank.

### 3.3 What is proved

[`formal/Composition.lean`](formal/Composition.lean) states each law as a definition over a finite set of items (or a
list, where order is part of the rule) and proves ten theorems in Lean 4 with Mathlib:

| Theorem | Statement |
|---|---|
| `denyWins_monotone` | Under strictest-wins, adding rules at any scope and in any position never makes a decision less strict. |
| `deny_holds` | A matching deny rule holds whatever is added: the decision stays deny. |
| `denyWins_order_free` | Read in any order, the same rules give the same strictest-wins decision. |
| `firstMatch_can_loosen` | Under first-match, one rule added in front turns a deny into an allow. |
| `firstMatch_order_matters` | Under first-match, the same rules read in another order decide differently. |
| `block_holds` | Where any blocking hook blocks, a blocking hook holds whatever hooks are added at other scopes. |
| `confined_shrinks` | Adding confinements can only shrink what the agent may reach. |
| `hidden_grows` | Adding ignore files can only hide more. |
| `merged_keeps` | Merged lists keep every deny pattern whatever another scope adds. |
| `replaced_can_drop` | Under replacement, a scope ranked above drops a deny pattern that a lower scope set. |

The theorems for the joins are proved for every set of items; the two for order and the one for replacement are
counterexamples, and one counterexample is all such a statement needs. With question 001's `managed_setting_wins`, they
give the condition this question asked for: **a control holds whatever else is added when it composes by a join, or
when it sits at a rank that nothing added can outrank; under first-match, or under replacement below the top rank, it
does not.** The proofs are short. The premises are the definitions,
each taken from a quoted rule of section 2; which agent uses which rule is a measurement, not a theorem.
[`formal/check.py`](formal/check.py) confirms that every theorem rests only on Lean's standard axioms, and that each of
five mutants, a rule swapped for its opposite (the least strict decision wins, a hook blocks only if every hook blocks,
confinements add up, the last match decides, a lower scope's list is kept), is rejected by Lean at the theorem named for
it. Details and how to check it yourself: [formal/README.md](formal/README.md).

### 3.4 Strongest evidence against

- **Documentation is not behaviour.** Every code here is what the vendor's text says, read on one day. Nothing was run.
  A harness can document strictest-wins and implement first-match, or merge lists it says it replaces. The test this
  answer needs most is to run each agent with two items that conflict, at two scopes, and read the outcome.
- **Much is undocumented.** 13 of 26 agents say nothing about conflicting instructions, 12 of 27 nothing about lists, 10
  of 25 nothing about how hooks combine. Where the text is silent, the law is unknown, and the formal model cannot say
  whether a control holds there.
- **Some rules cover one part only.** Seven of the 153 are stated for one kind of item, not for the agent in general. Of
  the 17 rules on allow against deny, VS Code's and Amp's are stated for MCP servers only, and Devin Desktop's against
  the default allow, not against an explicit one (V4, V9, V7). The counts in section 2 include them.
- **The laws are this study's construction.** The codebook's codes were written before coding, from what 002 found,
  and both coders used them. Coder B agreed with coder A on whether a rule is documented with kappa
  0.589, which is moderate; most of the difference comes from the six windows coder B saw (section 1).
- **A hook is code.** `block_holds` covers a hook's decision, not what else the hook does. A hook that blocks in one
  agent may first write a file or call a service, and a chain that stops at the first deny skips the side effects of
  the hooks after it (section 2.5).
- **Rank is not always weaker.** A rank holds as well as a join for whoever holds the top scope: an organization's
  managed setting is safe under a rank. The claim is narrower: under a rank, a control holds only for its writer's
  scope and those below it.

### 3.5 What would change this answer

- A rule of combination that is neither a join nor a rank: for example, a vote among hooks, or a model asked to choose
  between two controls. Oh My Pi already decides one control by a model: an interceptor rule can be "a natural-language
  yes/no question evaluated by your judge model role" (V26). It still composes by a join (any matching rule blocks),
  but its outcome is a probability, not a value.
- A run that shows an agent doing what its documentation does not say, as above.
- A standard that fixes one law per effect, which agents then adopt.

## 4. What this means for the next questions

- **Question 004 (what is portable)** must carry the law with the item. The same deny list, moved from Claude Code
  (merged, strictest wins) to Oh My Pi (replaced by a project's list, first match decides), keeps its text and loses its
  guarantee. A compatibility matrix by kind alone would count it as portable.
- **Question 006 (what a standard must guarantee)** now has a candidate: for every control, the law of combination,
  and a join wherever a control must hold against items added by others. No standard measured in 001 (AGENTS.md, Agent
  Skills, MCP, Agent Plugins) states one, since none defines a control other than `allowed-tools` (001,
  `only_control_is_allowed_tools`).
- **Enforcement, the research that follows question 007.** This question gives the condition under which a written
  control still holds once everything else is added (section 3.3). 002 gave the other condition: a control holds only
  where the harness consults it (002, section 2.6). An enforcement is a control that meets both; what it is, precisely,
  and whether one set of principles covers every case, is the next set of questions.

## Limitations

- Vendor documentation changes monthly; every agent was read once, on 14 December 2026 between 06:15 and 06:25 UTC.
  "Not documented" means not found in the text read that day, not "not done".
- M7 read the same agents as M6, a day later and with a wider page filter, so an agent's text in M7 is not the same set
  of files as in M6. The `no-…` codes come from 002's coding of M6.
- Coder A is the AI assistant that conducted the study. Its first searches missed rules split by line breaks in the
  kept text; every `not-documented` row was searched again, and the settling notes say where a code changed.
- Coder B saw only the six kept windows per pair; coder A also searched the whole text. The agreement figures measure
  that difference as well as the codebook.
- Confinements and hidden content are in the formal model but were not measured.
- The 27 agents are question 001's sample, with the limits stated there.
