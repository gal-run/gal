# 004. What is already portable today, and what is not?

*Question asked 13 December 2026. Answered 14 December 2026. Sources: [sources.md](sources.md). Raw data:
[data/](data/). Formal model: [formal/](formal/).*

## The question

Question 002 found the parts of agent configuration and question 003 how they combine inside one agent. People rarely
use one agent. A team writes its rules for Claude Code and someone opens the repository in Codex; a company keeps its
skills in one folder and its developers use five tools. Every agent now says it reads some of what was written for
another.

This question asks what moves: **when an item of configuration was written for one agent, or to an open format, what
does each other agent do with it: read it as written, read it with limits, convert it with an import step, or ignore
it? And when it is read, does what it guaranteed come with it?** The second half follows from 003. An item's text can
move while the rule that combined it with everything else stays behind.

## 1. What was measured

**Measurement M8.** The same 27 agents as questions 001 to 003, read on 14 December 2026 between 07:03 and 07:13 UTC by
[`scripts/portability.py`](../scripts/portability.py), with M7's procedure and one change: the filter that picks
linked pages also takes pages on compatibility, migration and importing, where an agent says what else it reads. Ten
agents publish one `llms-full.txt` file, which was read whole; the other 17 were read through their index or, for
three, their repository's Markdown files: 785 files and 61.5 million characters in all ([sources.md](sources.md)). For
each of ten items the script finds windows where a name of the item (`AGENTS.md`, `.claude/skills`, `mcpServers`)
stands near a word of reading or compatibility, counts them, and keeps six. It stores counts, hashes and windows, not
the vendors' pages: [`data/portability-20261214.json`](data/portability-20261214.json).

**The ten items** follow 002's parts:

| Item | The question asked of the documentation | Part (002) |
|---|---|---|
| AGENTS.md | Is `AGENTS.md` read as an instruction file? | instruction file |
| CLAUDE.md | Is Claude Code's `CLAUDE.md` (or `.claude/rules`) read? | instruction file |
| Other rule files | Is another agent's rule file read (`.cursorrules`, `.cursor/rules`, `GEMINI.md`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`)? | instruction file |
| Skill format | Are skills `SKILL.md` folders in the Agent Skills format? | skill |
| Skill folders | Are skills also loaded from another agent's or a shared folder (`.claude/skills`, `.agents/skills`, `.codex/skills`)? | skill |
| MCP | Are MCP servers configured as a JSON `mcpServers` object, or is another agent's MCP configuration read? | MCP server |
| Plugins | Are Claude Code or Agent Plugins plugins installed as written? | plugin |
| Hooks | Do hooks written for Claude Code (its events, JSON input and output) run, or is its hook configuration read? | hook |
| Commands, agents | Are another agent's command or subagent files read (`.claude/commands`, `.claude/agents`)? | command, subagent |
| Import | Does the documentation describe an import or migration of another agent's configuration? | settings file |

**Coding.** Each (agent, item) pair, 270 in all, was coded against a codebook written before coding,
[`scripts/codebook-portability.md`](../scripts/codebook-portability.md): `reads`, `reads-with-limits` (a stated limit:
only as a fallback, only in one mode, some components only), `imports` (a documented import step converts or copies it),
the shape codes `same-shape` and `other-shape` for MCP, `own-format` where only the agent's own files are documented,
`not-documented`, and `no-…` where question 002 found no such mechanism. Coder A, the assistant that ran the study,
coded every pair from the windows and searches of the whole kept text, with a verbatim quote of at most 25 words for
every documented code; `code_portability.py check` found each quote in the text of the day. Coder B, a separate model
(`claude -p`, Sonnet 5.5) with no tools, coded every pair from the six windows alone. They agreed on 206 of 270 codes,
Cohen's kappa 0.695, and on whether a pair is documented at all, kappa 0.731. The 64 disagreements were settled by
reading the vendor's text; 19 went to coder B, mostly where it saw an import that coder A had missed (Mistral Vibe's
`/vibe:import`, Muse Code's `/migrate`) or where coder A had counted a command as the agent's own folder without a quote
that named the folder. Two rules decided rows that fit two codes: a documented import beats a code about the agent's own
format (`own-format`, `same-shape`, `other-shape`), and reading another agent's files in place beats importing them.
After agreement was counted, a pass that applied the two rules to every documented importer changed four rows on which
both coders had agreed: Codex, Mistral Vibe and Kilo Code import MCP servers, and Oh My Pi's first-launch offer copies
other tools' rules. The settled file gives every reason:
[`data/portability-coded-20261214.tsv`](data/portability-coded-20261214.tsv); coder A's file before settling is
[`data/portability-coder-a-20261214.tsv`](data/portability-coder-a-20261214.tsv).

## 2. What the documentation shows

`reads` is in bold; *limits* is read with a stated limit; `import` is converted by an import step; `same` is the
`mcpServers` shape and `other` another shape; `own` means only the agent's own files are documented; `·` is not
documented; `none` means the agent has no such mechanism (002).

| # | Agent | AGENTS.md | CLAUDE.md | Other rule files | Skill format | Skill folders | MCP | Plugins | Hooks | Commands, agents | Import |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | Claude Code | *limits* | own | import | **reads** | import | import | own | own | import | import |
| V2 | OpenAI Codex | **reads** | import | · | **reads** | **reads** | import | import | import | import | import |
| V3 | GitHub Copilot | *limits* | *limits* | *limits* | **reads** | **reads** | import | **reads** | · | own | import |
| V4 | VS Code | **reads** | *limits* | · | **reads** | **reads** | import | **reads** | *limits* | *limits* | import |
| V5 | Gemini CLI | *limits* | · | · | **reads** | **reads** | **same** | · | · | own | · |
| V6 | Kiro | **reads** | · | · | **reads** | **reads** | **same** | **reads** | · | own | import |
| V7 | Devin Desktop | **reads** | **reads** | **reads** | **reads** | **reads** | import | **reads** | **reads** | **reads** | import |
| V8 | Cline | **reads** | · | **reads** | **reads** | **reads** | **same** | · | · | · | · |
| V9 | Amp | **reads** | *limits* | · | **reads** | **reads** | **same** | · | · | · | · |
| V10 | Zed | *limits* | *limits* | *limits* | **reads** | **reads** | other | · | none | · | · |
| V11 | goose | **reads** | *limits* | *limits* | **reads** | **reads** | other | · | · | · | · |
| V12 | OpenCode | **reads** | *limits* | · | **reads** | **reads** | other | · | · | own | · |
| V13 | Factory | **reads** | **reads** | · | **reads** | **reads** | **same** | **reads** | *limits* | import | import |
| V14 | Antigravity CLI | **reads** | import | import | **reads** | **reads** | import | import | · | import | import |
| V15 | Grok Build | **reads** | **reads** | *limits* | **reads** | **reads** | **same** | **reads** | **reads** | **reads** | · |
| V16 | Muse Code | **reads** | *limits* | · | **reads** | **reads** | import | · | · | · | import |
| V17 | DeepSeek Harness | **reads** | · | · | *limits* | **reads** | · | · | *limits* | · | · |
| V18 | Mistral Vibe | **reads** | import | · | **reads** | **reads** | import | *limits* | import | import | import |
| V19 | Pi | **reads** | **reads** | · | *limits* | **reads** | import | · | · | · | import |
| V20 | ZCode | *limits* | import | · | **reads** | **reads** | import | **reads** | *limits* | own | import |
| V21 | Kimi Code CLI | **reads** | · | · | **reads** | *limits* | **same** | · | · | · | · |
| V22 | Qwen Code | **reads** | · | · | **reads** | **reads** | **same** | · | · | own | · |
| V23 | mini-swe-agent | none | none | none | none | none | none | none | none | none | · |
| V24 | Hermes Agent | **reads** | *limits* | *limits* | **reads** | *limits* | import | *limits* | · | · | import |
| V25 | Kilo Code | **reads** | **reads** | import | **reads** | **reads** | import | · | · | own | import |
| V26 | Oh My Pi | **reads** | **reads** | import | **reads** | *limits* | import | **reads** | · | **reads** | import |
| V27 | OpenHands | **reads** | **reads** | **reads** | **reads** | **reads** | **same** | **reads** | **reads** | · | · |

### 2.1 Text for the model moves almost everywhere

Every agent that reads instruction files reads `AGENTS.md`: 21 of 26 as written and five with a stated limit. Claude
Code reads it in place of a missing `CLAUDE.md`; Gemini CLI only when it is named in `context.fileName`; Zed takes the
first match from a list of nine names; ZCode reads the root file only; GitHub Copilot says not every feature reads it.
Skills move as completely. All 26 agents with skills read `SKILL.md` folders in the Agent Skills format, two with a
stated difference (DeepSeek Harness also takes flat files; Pi ignores `allowed-tools`), and 25 also load them from a
shared or another agent's folder, 22 with no stated limit, most often `.agents/skills`. Claude Code is the exception: it
reads only `.claude/skills` and brings other agents' skills in with `/import`.

Claude Code's own file moves less. Of the 25 other agents, 15 read `CLAUDE.md`, eight of them with a limit (only where
no `AGENTS.md` exists, only in the working directory, only under the Claude harness), four convert it once, and six do
not mention it. OpenCode states the rule most of them follow: "V2 keeps the V1 CLAUDE.md fallback" (V12). Other agents'
rule files move least: eight of 26 read one of `.cursorrules`, `.cursor/rules`, `GEMINI.md` or `.windsurfrules`, four
import them, and 14 say nothing.

### 2.2 Tool servers move by shape

Nine of the 26 agents with MCP configure servers in the `mcpServers` shape that Claude Desktop introduced, so an entry
copied from one works in another. Thirteen more read or import another agent's MCP configuration. Four read it in
place: GitHub Copilot uses Claude Desktop's, VS Code a project's `.mcp.json`, Oh My Pi `.mcp.json` and the
`[mcp_servers]` tables of `.codex/config.toml`, Devin `opencode.json` and Zed's settings. Nine import it with a
command, a migration or a documented copy, among them Codex and Mistral Vibe, whose own shape is TOML, and Kilo Code,
which takes Claude Code's servers once. Three use a shape of their own and import nothing (Zed's `context_servers`,
goose's `extensions`, OpenCode's `mcp.servers`). Twenty-two of 26 can use a server written for another agent without
rewriting it by hand.

### 2.3 Bundles move in part

Of the 25 agents with plugins besides Claude Code, nine install Claude Code or Agent Plugins packages as written
("Existing Claude plugins install as-is", V7), two install only some components (Mistral Vibe loads only a plugin's
skills and `mcp.json` without its own extension; Hermes Agent loads Agent Skills and stdio MCP entries), two convert
them, and 12 do not mention another agent's plugins. Command and subagent files move least of the definitions: three
agents read `.claude/commands` or `.claude/agents` in place, one only under the Claude harness, five import them, seven
document only their own folders and ten say nothing.

### 2.4 What the harness runs moves least

Hooks are the part a harness runs on an event and whose output it obeys. Of the 24 agents with hooks besides Claude
Code, three run hooks written for Claude Code as written ("Grok Build supports loading hooks from third-party tools like
Claude Code", V15; Devin; OpenHands), four with a stated limit, two convert them, and 15 do not mention another agent's
hooks. Two state that Claude Code's hooks do not carry over as written: Mistral Vibe, which converts them with
`/vibe:import` but does not run those inside Claude Code plugins ("Hooks in plugins written for Claude Code or Kimi Code
don't run", V18), and Oh My Pi, which tells users to recreate "Claude Code permission rules and shell hooks in
settings.json" with its own approvals (V26).

The limits show why. A hook is a program that reads the harness's description of an action, and each harness describes
actions in its own words. Factory follows Claude Code's exit codes and JSON, but its hook input names its own tools, so
"A script copied from Claude Code that checks tool_name == "Bash" takes the wrong branch" (V13). VS Code runs a
session's hooks by the harness chosen for it. Qwen Code and Kimi Code CLI use Claude Code's event names (`PreToolUse`)
and, in Qwen's case, its output fields, without saying that Claude Code's hooks run there; they are coded
`not-documented`.

### 2.5 Fifteen agents document an importer

15 of 27 agents describe a step that converts another agent's configuration: a command (`/import` in Claude Code,
`/vibe:import` in Mistral Vibe, `/migrate` in Muse Code, `hermes import-agent`, Factory's import flow in `/droids`), a
setting (Kilo Code's Claude Code Migration), a first-run offer (Oh My Pi), an import window (ZCode), a plugin
(Antigravity CLI), a scan (Devin's cloud setup) or a written procedure (Pi, VS Code). Claude Code is the source they
name most: 12 of the 15 name it, nine name Codex, five Cursor. An import is a copy taken once. What it brings over stops
following the source; Hermes Agent documents a `--sync` that takes later changes.

### 2.6 The law stays behind

Question 003 found that a hook's block holds whatever else is added only where any blocking hook blocks (003,
`block_holds`). Of the seven agents that run hooks written for Claude Code, two document that law, Factory and ZCode.
VS Code and Devin run every hook without saying how their results combine; DeepSeek Harness chains them; Grok Build and
OpenHands do not say. A blocking hook moved from Claude Code into five of those seven keeps its text and its event, and
loses the documented reason it held.

## 3. What is portable

### 3.1 What an answer must do

It must say, for each part, whether an item written for one agent has the same effect in another, and whether what it
guaranteed in the first agent still holds in the second. A count of files that load is the first half only.

### 3.2 Answer: guidance moves, enforcement does not

Portability follows the part's effect (002, section 3.2), not its name or its vendor:

| Effect (002) | Item | Read as written | Converted | Not documented, or own format only |
|---|---|---|---|---|
| Text for the model | AGENTS.md | 26 of 26 (5 with a limit) | 0 | 0 |
| Text for the model | Skill format | 26 of 26 (2 with a stated difference) | 0 | 0 |
| Text for the model | Skill folders | 25 of 26 (3 with a limit) | 1 | 0 |
| Text for the model | CLAUDE.md | 15 of 25 (8 with a limit) | 4 | 6 |
| Text for the model | Other rule files | 8 of 26 (5 with a limit) | 4 | 14 |
| A capability (tool server) | MCP | 9 of 26 same shape | 13 (4 read in place) | 4 |
| A bundle | Plugins | 11 of 25 (2 with a limit) | 2 | 12 |
| Named definitions | Commands, agents | 4 of 26 (1 with a limit) | 5 | 17 |
| A decision at an event | Hooks | 7 of 24 (4 with a limit) | 2 | 15 |

**What travels today is what the model reads. What the harness runs stays with the harness that runs it.** An
instruction or a skill has its effect through the model, and any model reads Markdown, so any harness that puts the
file in context gives it the same effect, up to the model. A hook, a command's tools or a plugin's hooks have their
effect through the harness: its events, its names for actions, its protocol for a decision, and its law of
combination. Each is a place where two harnesses differ, and section 2.4 shows each one differing.

In question E001's terms, the first kind is a rule that is **followed**: text the model acts on with some probability.
The second is a rule that is **enforced**: a mechanism outside the model that acts on what the agent is about to do.
The part of configuration that moves between agents today is the part that cannot enforce; the part that can enforce
does not move, and where it moves, its guarantee does not move with it (section 2.6).

The order of the table is also the order of standardization. `AGENTS.md`, Agent Skills and MCP each have a published
standard (001), and they head the table. `CLAUDE.md` has none, but it is Claude Code's, the source that importers name
most (section 2.5), and it moves to a majority. Agent Plugins is the newest standard, and VS Code says what it leaves
out: "Other components, such as custom agents, slash commands, rules, hooks, and automation templates, can be
client-specific" (V4). No standard that the agents adopt defines a hook: Agent Plugins' 1.1.0 working draft does, and
none of the 27 agents documents support for it ([005](../005-who-standardizes-what/); corrected 14 December 2026).

### 3.3 What is proved

[`formal/Portability.lean`](formal/Portability.lean) defines a law of composition as a map from the set of items that
apply to one action to a decision (allow < ask < deny), and a guarantee as a decision that every larger set of items
keeps or makes stricter. It proves four theorems in Lean 4 with Mathlib:

| Theorem | Statement |
|---|---|
| `outcomes_guaranteed_iff_monotone` | Every decision a law gives is a guarantee if and only if the law is monotone: adding items never loosens it. |
| `port_keeps` | An item moved into an agent whose law is monotone keeps deciding at least as strictly, whatever is added there. |
| `denyWins_monotone` | The strictest-wins law (003, 12 agents) is monotone. |
| `port_can_lose` | The same deny item is guaranteed under strictest-wins and not under a law of rank, where a higher scope's allow decides. |

Porting copies an item's text; whether its guarantee comes with it depends only on the law of the agent it lands in.
Which agent applies which law is the measurement of 003, and which agent reads which item is M8; neither is a theorem.
[`formal/check.py`](formal/check.py) confirms that each theorem rests only on Lean's standard axioms, and that each of
three mutants (a guarantee that allows looser outcomes, the least strict rule deciding, the lower scope deciding) is
rejected by Lean at the theorem named for it. Details: [formal/README.md](formal/README.md).

### 3.4 Strongest evidence against

- **Documentation is not behaviour.** Every code is what a vendor's text said on one day. Nothing was run. The test
  this answer needs most is to place one item of each kind, written for Claude Code, in each agent and read what
  happens.
- **Read is not the same effect, even for text.** A skill read by another agent still names tools. Pi parses a skill's
  `allowed-tools` and ignores it ("parsed but ignored by Pi", V19), and an agent with other tool names cannot apply
  it. So even the most portable part moves as guidance, not as control, which is this answer's claim, but it means the
  first rows of the table count files that load, not effects that match.
- **Silence is not absence.** 15 agents document nothing about other agents' hooks, and two of them (Qwen Code, Kimi
  Code CLI) use Claude Code's event names. A run could move several rows from `·` to *limits*.
- **The codes are this study's.** Coder B agreed with kappa 0.695, and two rules of this study decided rows that fit
  two codes (section 1). A shared folder such as `.agents/skills` is counted as read even where it is the agent's only
  folder (Codex, Zed, Antigravity CLI), as the codebook says; counted the other way, skill folders would read 22 of 26.
- **Permission rules were not measured.** Allow and deny lists are the other half of enforcement, and M8 has no item
  for them. Mistral Vibe imports them and Oh My Pi says to recreate them; how many agents read another's is unknown.

### 3.5 What would change this answer

- A run in which a hook written for Claude Code blocks the same action in most agents. The answer would become: the
  enforcing part moves, and only its guarantee stays behind.
- A standard for hooks or permission rules that fixes the events, the names of actions, the decision protocol and the
  law of combination, adopted by most agents.
- Agents documenting more. Several rows are `·` because a page was not in the index the script followed.

## 4. What this means for the next questions

- **Question 005 (who standardizes what)** has its gap located: the parts that move are the ones with a standard, and
  no adopted standard covers what the harness runs (proposals exist: [005](../005-who-standardizes-what/)). 005 asks
  who could write one, and why none has been adopted.
- **Question 006 (what a standard must guarantee)** gets two requirements in addition to 003's law per control: a
  shared vocabulary for actions (Factory's `Execute` against Claude Code's `Bash`), and a decision protocol. Without
  them a control's text can move and its effect cannot.
- **Enforcement (E002 to E004).** An enforcement is, by E001's working definition, outside the model. This question
  finds that, as configured today, it is also inside one harness: written in that harness's events and names, combined
  by its law. A definition of enforcement that is meant to hold across agents has to say what it observes in terms
  that do not belong to one harness.

## Limitations

- Vendor documentation changes monthly; every agent was read once, on 14 December 2026 between 07:03 and 07:13 UTC.
  "Not documented" means not found in the text read that day, not "not done". For Gemini CLI 14 of 70 linked pages and
  for Kilo Code 5 of 70 did not load.
- M8 read the same agents as M7, an hour later and with a wider page filter, so an agent's text in M8 is not the same
  set of files as in M7. The `no-…` codes come from 002's coding of M6.
- Coder A is the AI assistant that conducted the study, and it coded with searches of the whole kept text; coder B saw
  only the six kept windows per pair. The agreement figures measure that difference as well as the codebook.
- Section 2.6 crosses this question's codes with 003's codes of hook combination; both are readings of documentation.
- The 27 agents are question 001's sample, with the limits stated there.
