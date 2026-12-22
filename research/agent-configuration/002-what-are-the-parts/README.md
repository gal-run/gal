# 002. What are the parts?

*Question asked 13 December 2026. Answered the same day. Sources: [sources.md](sources.md). Raw data: [data/](data/).
Paper: [paper/002.pdf](paper/002.pdf).*

## The question

Question 001 named the layer **agent configuration**: everything a person or an organization writes, outside the
model's weights and the harness's code, that changes what an agent reads, what it can do, or what it is allowed to do.
It split the layer in two by what the harness does with an item: **guidance**, text the model reads, and **controls**,
values the harness enforces (001, section 3.3).

Vendors document many more kinds than two. Claude Code alone documents instruction files, path-scoped rules, skills,
commands, output styles, MCP servers, settings, permissions, a sandbox, hooks, managed settings, subagents and plugins
(V1). Kiro calls its instruction files *steering*, Devin calls them *rules*, Copilot calls them *custom instructions*.
This question asks which of these differences are real: **what are the parts of agent configuration, across agents,
by what each one does to the agent?**

A taxonomy that sorts by the vendors' names inherits their disagreements (sections 2.2 and 2.4). This one sorts by what
the harness does with an item, and by when the item reaches the agent, so that each part can be checked against the
documentation.

## 1. What was measured

**Measurement M6.** The same 27 agents as question 001 (001, section 2.1), read on 13 December 2026 between 20:46 and
20:56 UTC by [`scripts/mechanisms.py`](../scripts/mechanisms.py), with the procedure of 001's M4 and M5 and one change:
an agent read through its `llms.txt` index also gets the index pages on hooks, permissions, sandboxes, policies,
commands, workflows and modes, about 60 linked pages at most. Ten agents publish one `llms-full.txt` file, which was
read whole; the other 17 were read through their index (for three of them, the Markdown files of their repository), 8
to 62 files each, 701 files in all ([sources.md](sources.md)). The script counts a deliberately wide marker for each of 19 kinds of
mechanism and keeps five snippets per kind. It stores counts, hashes and snippets, not the vendors' pages:
[`data/mechanisms-20261213.json`](data/mechanisms-20261213.json).

**The 19 kinds** are grouped by the part of the harness that consumes them, as in 001 (P5's T1 to T4, and packaging):

| Part | Kinds |
|---|---|
| T3 context | instruction-file, scoped-rule, skill, command, memory, system-prompt |
| T2 tools | mcp-server, tool-selection, lsp-server |
| T4 control | settings-file, permission, sandbox, hook, ignore-file, managed-policy |
| T1 loop | subagent, mode, model-choice |
| packaging | plugin |

**Coding.** The codebook is [`scripts/codebook-mechanisms.md`](../scripts/codebook-mechanisms.md). For each of the 513
(agent, kind) pairs it asks one question: does the documentation describe a mechanism of this kind that a user or an
organization writes and the agent's harness reads? The answer is `yes`, `built-in` (the agent has the capability, but
nothing in it is written by the user) or `no` (not found in the documentation read that day).

- **Coder A**, the AI assistant that conducted the study, coded every pair from the snippets and searched the agent's
  whole documentation text before coding `no`. For each `yes` it wrote the agent's own name for the mechanism, where it
  is written, and a verbatim quote of at most 25 words. [`scripts/code_mechanisms.py`](../scripts/code_mechanisms.py)
  `check` confirms that every quote occurs in that agent's text: all 393 do.
- **Coder B**, a separate headless `claude -p` run (Claude Sonnet 5.5, no tools, one agent per call), coded every pair
  from the codebook and the snippets alone, without seeing coder A's codes:
  [`data/mechanisms-coder-b-20261213.tsv`](data/mechanisms-coder-b-20261213.tsv).
- **Agreement**, `yes` against not `yes`: 91.0% of 513 pairs, Cohen's kappa 0.767; over the three codes, 89.7% and
  0.742. While coding the fourth agent, coder A found that the codebook did not say how to code an agent definition the
  user picks for the main conversation, or an agent definition's own prompt. The codebook gained two sentences, coder A
  recoded the agents already done, and coder B was run again from the start. Its first run, with the earlier codebook,
  is kept: [`data/mechanisms-coder-b-first-run-20261213.tsv`](data/mechanisms-coder-b-first-run-20261213.tsv) (kappa
  0.725).
- **Settling.** The 53 disagreements were settled by reading the vendor's text. 19 changed coder A's code and 34
  stood (corrected 22 December 2026: this said 20 and 33); the reason for each is in the note column of
  [`data/mechanisms-coded-20261213.tsv`](data/mechanisms-coded-20261213.tsv). Settling needed five rules that the
  codebook did not state. They were written after both coders had finished, applied to every agent, and added to the
  codebook. One of them shapes section 2.3: a text file that the user can also start by name counts as a command.

## 2. What the documentation shows

### 2.1 Every agent documents both halves

Counts from the settled file (`code_mechanisms.py tally`). "Names" is the number of different names the agents use for
the mechanism, each reduced to its first name (section 2.2).

| Kind | Part | Agents: yes | built-in | Names | Commonest names |
|---|---|---:|---:|---:|---|
| settings-file | T4 | 27 | 0 | 13 | settings.json 11, config.toml 4 |
| model-choice | T1 | 27 | 0 | 5 | model 23 |
| instruction-file | T3 | 26 | 0 | 11 | AGENTS.md 12, context file 4 |
| skill | T3 | 26 | 0 | 2 | skill 22, agent skill 4 |
| mcp-server | T2 | 26 | 0 | 2 | MCP server 25 |
| plugin | package | 26 | 0 | 7 | plugin 18, extension 3 |
| command | T3 | 25 | 1 | 15 | custom slash command 3, skills as slash commands 3 |
| hook | T4 | 25 | 0 | 7 | hook 17 |
| permission | T4 | 25 | 1 | 16 | permission rule 4, approval policy 3, approval mode 3 |
| subagent | T1 | 23 | 2 | 10 | subagent 7, custom agent 5 |
| tool-selection | T2 | 22 | 0 | 20 | tool 3 |
| sandbox | T4 | 21 | 2 | 13 | sandbox 5 |
| managed-policy | T4 | 20 | 0 | 16 | managed setting 3, enterprise policy 2 |
| mode | T1 | 16 | 10 | 12 | agent profile 4 |
| memory | T3 | 14 | 2 | 10 | memory 4 |
| system-prompt | T3 | 14 | 0 | 11 | system prompt flag 2 |
| scoped-rule | T3 | 12 | 0 | 10 | rule 3 |
| ignore-file | T4 | 9 | 0 | 9 | (each its own file name) |
| lsp-server | T2 | 9 | 0 | 6 | LSP server 2, LSP integration 2 |

What the counts say:

- **The layer is the same size almost everywhere.** The median agent documents 15 of the 19 kinds; the fewest is
  mini-swe-agent with 5 (by design a minimal agent), the most are Claude Code, GitHub Copilot, Kiro and Qwen Code with
  18.
- **Both halves are universal.** All 27 agents document at least one guidance kind and at least one control kind. The
  median agent documents 4 of the 6 guidance kinds and 5 of the 6 control kinds; 17 document at least 5 control kinds,
  and 9 document all six.
- **Nine kinds are nearly universal** (25 agents or more): settings file, model choice, instruction file, skill, MCP
  server, plugin, command, hook and permission (corrected 22 December 2026: this said eight and left out permission,
  which the table above gives 25). Three of them are covered by an open standard (AGENTS.md, Agent Skills, MCP; 001,
  section 2.6), and a fourth, plugins, by Agent Plugins for part of what plugins carry.
- **The rarest kinds** are language servers and ignore files (9 agents each), scoped rules (12), and replacements for
  the system prompt (14).
- **Modes are mostly built in**: 10 agents ship fixed modes the user cannot define (plan, ask, auto-approve), against 16
  that let the user define one.

### 2.2 One name where a standard names the mechanism, many where none does

Where an open standard names the mechanism, vendors use its word: 22 of the 26 agents with skills call them "skills"
(the other 4, "agent skills"), and 25 of the 26 with MCP servers call them "MCP servers". Where no standard exists the
names scatter, and they scatter most in the controls half: 16 names for permissions among 25 agents (permission rules,
approval policy, approval modes, tool approval, policy engine), 20 for tool selection among 22, 16 for managed policy
among 20.

AGENTS.md shows the limit of a standard that names a file rather than the mechanism: 12 of the 26 agents with an
instruction file call the mechanism by that file name, and the rest call it context files, custom instructions, rules,
steering or memory, 11 names in all. The count is rough (each name is cut to the text before a semicolon, without
parentheses, made singular), but the order is large: 2 names against 16.

### 2.3 The vendors' kinds are not the parts: one file, several triggers

In several agents one file kind does the work of what other agents document as separate mechanisms. What changes is
when the text reaches the model, and who decides:

- **Kiro**: one steering file kind with four inclusion modes: always, on a file match, automatically ("Kiro uses the
  description to decide when the steering file is relevant"), and manually, by name (V6).
- **Devin Desktop**: one rule file kind whose `trigger` field takes `always_on`, `glob`, `model_decision`, `manual` or
  `agent` (V7). **Grok Build**: rules that apply always, intelligently, to specific files or manually (V15).
  **Antigravity CLI**: rules that are "always on, file-scoped, or @ -mentioned" (V14).
- **Claude Code**: "Custom commands have been merged into skills" (V1). One field, `disable-model-invocation: true`,
  moves a skill's start from the model to the user.
- **Skills started by name**: Cline, Zed, Mistral Vibe, Kimi Code CLI and Hermes Agent let the user start a skill as a
  slash command (V8, V10, V18, V21, V24). Qwen Code offers a skill only when files matching its `paths` globs are in
  play (V22), and OpenHands has skills started by a keyword in the user's message (V27).

That is 12 of the 27 agents in which one file kind of text for the model is started in more than one way. The same
holds for further loops: in 8 agents one agent definition file runs either as the main conversation, picked by the
user, or as a subagent the main agent hands work to (Claude Code, GitHub Copilot, VS Code, Kiro, OpenCode, Antigravity
CLI, Mistral Vibe, Kilo Code). Kilo Code's instruction for an agent that only the main agent should start is to "use
`mode: subagent`" (V25).

Instruction file, scoped rule, skill and command therefore differ in one property, the trigger, and so do mode and
subagent.

### 2.4 The same name in opposite halves

Codex `.rules` files are command policy, written in Starlark: `prefix_rule(pattern = [...], decision = "prompt")`
decides whether a shell command runs, asks or is refused. In the documentation's words, "Admins can also enforce
restrictive `prefix_rule` entries" from a managed requirements file (V2). Cursor, Devin, Kiro and Antigravity rules are text for the model.
P4's table of configuration mechanisms lists both under one row, "Rules". A name does not say which half a mechanism
belongs to; what the harness does with it does.

### 2.5 A mechanism is a bundle

Most mechanisms do more than one thing:

- **Hooks carry both halves.** A Claude Code `Stop` hook can return `additionalContext` "to give Claude feedback" (V1,
  release notes): text for the model. A Gemini CLI hook's `decision: "deny"` blocks a specific action (V5): a control.
  The hook is the same mechanism; its output decides the half.
- **An agent definition carries four things**: a prompt (text), a tool list (capabilities removed), a model (a value)
  and, in OpenCode and Kilo Code, permission rules (decisions) (V12, V25).
- **A skill carries text, may carry scripts** (capabilities), and in Claude Code an `allowed-tools` field and the
  `disable-model-invocation` field (controls) (V1).

The codebook codes such a mechanism under each kind it serves (a skill's `allowed-tools` is tool selection as well).
The data show this is the rule, not the exception.

### 2.6 A control holds only where it is consulted

A control is deterministic, but only over the operations that check it:

- `.geminiignore` excludes paths "from tools that support this feature", while they stay visible to other services
  such as Git (V5).
- Mistral Vibe's file-tool `sensitive_patterns` "don't apply to shell tools", which have their own list (V18).
- Kilo Code converts `.kilocodeignore` patterns into permission `deny` rules on reading and editing (V25): the same
  intent, moved from one control to another.
- Pi documents no permission rules; permission gates are an example of what an extension can do (V19). Oh My Pi's
  documentation says plainly: "There is no sandbox." (V26)

Deterministic is not the same as complete. The guarantee a control gives is bounded by the tools and paths that consult
it.

### 2.7 A trigger on the model's own output

Oh My Pi's stream rules watch what the model writes, its replies and the arguments of its tool calls, for a pattern the
user defines; on a match, omp hands the model the correction and lets it try again (V26). The condition is on the
model's output, not on the files touched or the user's message. The effect is text for the model, but the interruption
is carried out by the harness. It sits between a scoped rule and a hook. One agent of 27 has it.

## 3. The parts

### 3.1 What a taxonomy must do

- Sort by what the harness does with an item, not by its name (sections 2.2 and 2.4).
- Explain why vendors merge kinds (section 2.3) and why one mechanism serves both halves (section 2.5).
- Keep question 001's two halves, and its tools, loop and packaging.
- Be checkable: every item in the data must fall into one cell, and a new kind must either fall into a cell or show
  that a cell is missing.

### 3.2 Answer: an effect and a trigger

**Every item of agent configuration does one or more of nine things to the agent (its effect), and reaches the agent
in one of five ways (its trigger). The kinds vendors document are combinations of an effect and a trigger, with a
location and a format.**

The nine effects:

| Effect | Who settles the outcome | Half | Kinds in M6 |
|---|---|---|---|
| **Text for the model** | the model | guidance | instruction-file, scoped-rule, skill (its body), command, memory, system-prompt; a hook's added context |
| **A capability added** | the model, which may or may not use it | tools | mcp-server, lsp-server; a skill's scripts |
| **A capability removed** | the harness | controls | tool-selection; an agent definition's tool list |
| **A decision on an action** | the harness | controls | permission; a hook's allow or deny |
| **A confinement** | the operating system, set up by the harness | controls | sandbox |
| **Hidden content** | the harness, for the tools that consult it | controls | ignore-file |
| **A value with precedence** | the harness | controls | settings-file, managed-policy, model-choice |
| **A further loop** | the harness runs it; the model or the user starts it | loop | subagent, mode |
| **A bundle** | the installer | packaging | plugin |

The five triggers:

| Trigger | Who starts it | Examples from M6 |
|---|---|---|
| **Always** | the harness, at the start | instruction files, system-prompt replacements, settings, sandbox |
| **On a condition** | the harness, when the condition holds | rules on a path match; skills on a keyword (OpenHands); stream rules on the model's own output (Oh My Pi) |
| **At an event** | the harness, at a point in the loop | hooks before or after a tool call, at session start or stop |
| **By the model** | the model, from a description | skills; subagents; Kiro's `auto` steering; Devin's `model_decision` rules |
| **By the user** | the user, by name | slash commands; `@` mentions; a mode or agent picked for the conversation |

With the two axes, the vendors' kinds become coordinates. An instruction file is text, always. A scoped rule is text, on
a condition. A skill is text (and perhaps capabilities), by the model. A command is text, by the user. A subagent is a
further loop started by the model; a mode is the same loop started by the user. A hook is text or a decision, at an
event. Kiro's steering is one location and format that takes four of the triggers.

The two halves of 001 can now be stated precisely. **Guidance** is an effect whose outcome the model settles: text, and
anything the model triggers. **Controls** are effects the harness carries out whatever the model writes. Capabilities
added sit between the two: the harness makes them available, and the model decides whether to use them. A further loop
and a bundle are containers: what they hold is guidance or control.

### 3.3 What this predicts, and one check

- **Some cells are empty by construction.** No control is triggered by the model: a model cannot grant itself a
  permission. A model-triggered item that changes what the harness allows would be a security finding, not a new kind.
- **A new kind should fall into an existing cell.** The axes were drafted while coding the first six agents. Oh My
  Pi's stream rules, found at the 26th, fell into an existing cell (text, on a condition), but on a kind of condition
  the drafted examples did not have: the model's own output. The trigger axis held; the list of conditions grew.

### 3.4 Strongest evidence against

- **The axes are this study's construction**, drafted from the same documentation and applied by one coder. Coder B
  coded the 19 kinds, not effects and triggers. An independent coding of effect and trigger for every mechanism has not
  been done, and it is the test this answer most needs.
- **Hooks run arbitrary code.** A hook can change files, call services or start processes. The taxonomy records only
  what the harness does with a hook's output (text or a decision); everything else a hook does is outside the layer's
  effects, and outside any guarantee.
- **Memory has two writers.** Most memory stores are written by the model and read by the next session; the user can
  read or edit them. An item the model writes for itself strains 001's definition, which counts only what a person or an
  organization writes.
- **Documentation is not behaviour.** The effects are coded as documented. Section 2.6 already shows controls that hold
  less widely than their names suggest; whether the documented effects happen is for questions 003 and 006 to measure.
- **Other taxonomies exist and are reasonable.** P4 sorts configuration by mechanism (rules, skills, subagents, hooks);
  P5 sorts the harness by part (T1 to T4). This answer keeps P5's parts as the grouping of the 19 kinds and adds the two
  axes beneath them. P4's mechanism names are what practitioners search for.

### 3.5 What would change this answer

- A mechanism whose effect is none of the nine: for example, an item that changes the model's sampling or weights per
  project, which would also fall outside 001's definition of the layer.
- An experiment showing that the trigger does not matter for guidance: the same text, loaded always, on a condition, by
  the model or by the user, with the same effect on what the agent does. The trigger axis would then matter only for
  cost (context used), not for behaviour.
- A standard that defines mechanisms by effect and trigger, or one that fixes a different split that vendors adopt.

## 4. What this means for the next questions

- **Question 003 (how the parts compose) splits along the effect axis.** Two items of the same effect combine in one of
  a few ways: texts are concatenated and the model settles conflicts between them (001, section 1.3); values have a
  precedence order; decisions combine by a rule such as deny-wins; confinements nest. Load order is the trigger axis.
  Question 003 can therefore measure, per agent and per effect, how two items combine, instead of per vendor kind.
- **Question 004 (what is portable)** can test portability per cell. The guidance half already has portable formats
  for two triggers (AGENTS.md always, Agent Skills by the model); section 2.2 shows the controls half has neither shared
  formats nor shared names.
- **Question 006 (what a standard must guarantee)**: section 2.6 shows that a control's guarantee needs a stated scope
  (which tools and paths consult it), and section 2.3 suggests a standard for guidance should fix the trigger as a field
  of one file format, as Kiro, Devin, Grok Build and Antigravity already do, rather than define four mechanisms.

## Limitations

- Vendor documentation changes monthly; every agent was read once, on 13 December 2026 between 20:46 and 20:56 UTC.
  Ten agents were read from a single `llms-full.txt`; the other 17 from their index and about 60 linked pages at most. "Not found"
  means not found in the text read that day, not unsupported.
- Some texts are dominated by release notes (Claude Code's text is over 11 million characters). A few `yes` codes rest
  on a release note rather than a reference page; the note column says so (for example OpenHands' memory).
- Coder A is the AI assistant that conducted the study. The codebook gained two sentences while coder A coded the
  fourth agent; coder A recoded the agents already done and coder B was run again. Five more rules were written while
  settling the disagreements, after both coders had finished, and applied to every agent; they changed 19 codes.
- Coder B saw only the five kept snippets per pair; coder A also searched the whole text. Most disagreements where
  coder A said `yes` and coder B `no` come from that difference, and the agreement figures measure it as well as the
  codebook.
- The name count in section 2.2 is a rough measure: it cuts each name to its first part and compares strings.
- The 27 agents are question 001's sample, with the limits stated there: it follows one benchmark's index and one
  ranking of traffic, and 8 agents are in by choice.
