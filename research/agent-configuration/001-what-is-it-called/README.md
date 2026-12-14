# 001. What is it, and what is it called?

*Question asked 10 December 2026. Answered the same day. Sources: [sources.md](sources.md). Raw data: [data/](data/).
Videos: [simulation/](simulation/). Formal model, checked in Lean: [formal/](formal/).*

## The question

Claude Code has CLAUDE.md, skills, subagents, hooks, settings and plugins. Codex has AGENTS.md, config.toml, skills and
rules. Copilot has custom instructions, prompt files, custom agents and hooks. Kiro has steering. Before asking whether
the whole stack needs one standard, and who should set it, it needs a name. Nobody agrees on one: one of the first
empirical studies of these mechanisms changed its own title from *Configuring* to *Harness Engineering* between February
and June 2026 (P4).

A name is only useful if it names one well-defined thing. So this question starts one level lower: **what is this thing,
physically?** The name follows from that.

## 1. Fundamentals: what physically happens

Evidence in this section: vendor primary documentation and specifications, read 10 Dec 2026 (V1 to V3, S1 to S4),
P5's definition of a harness, one benchmark's published results (B1, B2) and one harness study's abstract (P10).

**1.1 An agent is a model inside a harness.** The model is a fixed set of weights. It sees one thing: the input of a
single call, its *context* (P4 v5 uses the word in exactly this sense). Everything else, such as the loop that calls the
model again, the tools, what is put into the context and what is allowed to happen, is done by the program around it.
Claude Code's documentation says it plainly: "Claude Code is the harness, and Claude is the model inside it" (quoted in
P5). P5 gives the necessary and sufficient parts of a harness: **T1** a loop of reasoning, action and observation,
**T2** a tool interface, **T3** context management ("what enters and leaves the model's window") and **T4** control
mechanisms ("limits, verification, and deterministic actions").

Benchmarks already measure the agent, not the model. Artificial Analysis's Coding Agent Index (B1, B2): "Each public row
is an agent variant, not a model. We report settings that change behavior, including reasoning settings, as separate
rows." As read on 10 December 2026 before 12:20 UTC, it runs the same two models in nearly all of its 14 harnesses,
"with its default settings" and maximum reasoning effort (the index has since added harnesses, Antigravity CLI among
them), and
the harness alone moves the score: GLM-5.3-Flash scores 38.9 index points in Claude Code and 27.8 in Codex, GPT-6 Luna
25.9 in Codex and 17.2 in Qwen Code. One setting moves an agent as much or more: reasoning effort takes Claude Code with
Claude Fable 5.2 from 48.0 (low) to 58.5 (xhigh), and Codex with GPT-6.2 Astra from 35.6 to 53.5. Its methodology
describes settings but no instruction files, skills or tool servers, so the part of the layer people write for each
project is not among the variables a benchmark reports.

A harness can also decide too much. Freehand (P10, December 2026) is a harness "built on one rule: give the model a
shell, its own memory, and a meter -- and let it decide everything else". With frontier models it "outscores the
first-party harness of every model (Codex, Claude Code, and Gemini CLI) in all 11 settings" "by 5.1 points on average at
45% lower cost", while "with lower-tier models the first-party harnesses win again": "For weaker models these presets
are a crutch; for frontier models they become a cage." In P5's terms its shell is a tool and its memory is context
management; the abstract does not say what the meter does. The presets it removes are the harness's own (prompts, tool
suites, timeouts, compaction), not the files users write.

**1.2 What people write is input to the harness, not to the model.** A user or an organization typically changes neither
the weights nor the harness's code, even where both are open. What they can change is the files and settings the harness
reads. Every mechanism the vendors document lands in one of P5's four parts:

| Harness part (P5) | What people write | How the harness uses it | Effect on the agent |
|---|---|---|---|
| T3 context | instruction files (CLAUDE.md, AGENTS.md, copilot-instructions.md, GEMINI.md, steering, rules), skills, commands and prompt files, memory | puts the text into the model's context | **probabilistic**: guidance the model may or may not follow |
| T2 tools | MCP servers, tool lists, the scripts inside skills | starts or connects to tools and puts their names, descriptions and schemas into the context | what the agent **can** do is fixed; whether it does it is the model's choice |
| T4 control | settings, permissions, sandbox, hooks | executes or enforces it itself, whatever the model says | **deterministic**: what the agent is **allowed** to do |
| T1 loop | subagents, custom agents, modes, model choice | starts further loops with their own context, tools and limits | the shape of the work |
| (packaging) | plugins: a bundle of the above | installs the bundle as one unit | none by itself |

The vendors draw the same line between guidance and control in their own words:

- Claude Code: CLAUDE.md files are context; "They aren't enforced configuration." An instruction such as "never edit
  `.env`" in CLAUDE.md or a skill "is a request, not a guarantee." Hooks give "deterministic control: certain actions
  always happen rather than relying on the LLM to choose to run them" (V1).
- GitHub Copilot: "Instructions guide the model, but do not guarantee that it will follow every rule." Hooks are
  different: "Unlike skills and custom instructions, which guide the model through prompts, hooks execute code at
  defined events" (V3).
- P5 makes it the definition of control: a control mechanism counts only if "its effectiveness does not depend on the
  model choosing to cooperate."

**1.3 The two halves compose by different rules.** This is the deepest technical fact found, and every later question
depends on it.

- **Text concatenates.** Claude Code: "All discovered files are concatenated into context rather than overriding each
  other", and when they conflict, "Claude may follow either one" (V1). Codex concatenates AGENTS.md files from the
  project root down to the working directory; closer files win because "they appear later in the combined prompt" (V2).
  AGENTS.md itself says the closest file "takes precedence" (S1). Three readers, three different semantics for the same
  kind of file: in the first two the outcome of a conflict depends on what the model does with the combined text, and
  the AGENTS.md site gives a precedence rule without saying how a harness applies it.
- **Settings override by key.** Claude Code "uses the value from the highest level that sets it", in a fixed order
  (managed, command line, project local, shared project, user), and merges lists such as `permissions.allow` (V1).
  This is ordinary, deterministic configuration precedence.

**1.4 The context half has a budget.** Context is finite and costs money, so the text half is loaded in stages. Agent
Skills load about 100 tokens of name and description per skill at start, the body (under 5,000 tokens recommended) when
the skill is used, and resources only when needed (S2). Codex stops adding AGENTS.md text at 32 KiB by default (V2).
Claude Code cuts a skill's listing at 1,536 characters (V1). Size and load timing are properties of this configuration
in a way they never are for a settings file.

**1.5 The same facts in set theory, checked in Lean.** Let an item be one thing a harness reads, with a kind mainly
consumed by one of P5's four parts. Controls is the set of items consumed by T4: settings, permission rules, sandbox
rules, hooks, and a skill's `allowed-tools` field; OtherControls = Controls \ {`allowed-tools` fields}. Portable is the
set of skills, `allowed-tools` fields and MCP servers, the two component types Agent Plugins 1.0 defines (S4); a package
may also carry client-specific files, such as a client's hooks (S4 §8). A configuration C is a set of items, read in
some order. With Mathlib's sets, [formal/](formal/) proves in Lean 4:

- Portable ∩ OtherControls = ∅. So for a plugin P ⊆ Portable and a configuration with C ∩ OtherControls ≠ ∅: C ⊄ P, P ⊂
  C ∪ P, and C ⊄ ⋃ⱼ Pⱼ for any family of such plugins.
- (⋃ stable kinds of AGENTS.md, Agent Skills, MCP and Agent Plugins) ∩ control kinds = ∅, and with the experimental
  kinds included the intersection is {`allowed-tools`}.
- The two halves of 1.3 compose differently. For guidance the reading order is an input of its own: the same set of
  instruction files, read in another order, gives the model a different prompt, and harnesses fix that order in
  different ways (V1, V2, S1). Settings need no reading order: with at most one setting per scope and key, the same set
  of items always resolves every setting alike.
- If the managed settings for a key are exactly {i}, adding any set X of items at plugin scope, client-specific settings
  included, leaves i's value in force.

So a configuration's set of items determines its settings (given one per scope and key) but not the model's input. Lean
checks the deductions, not the premises. The kinds, what each standard defines and the precedence rule come from the
sources quoted in 1.2, 1.3 and 2.6, and the counts in section 2 are measurements. The model leaves out lists that merge,
hooks that run from every scope, the few security-sensitive keys for which V1 honours a stricter lower value over a
managed one, flags such as `--model` for one session, and environment variables. [formal/README.md](formal/README.md)
lists the eleven theorems and how to check them.

**What it is, then.** One layer: the files and settings, written by people, that a harness reads. It has two halves that
behave differently, **guidance** (text for the model, probabilistic, concatenated, budgeted) and **controls** (values
for the harness, deterministic, overridden by precedence), plus tools, loop shape and packaging.

## 2. What it is called today

### 2.1 Vendors

**Which agents.** 27 (sources.md, "How the agents were chosen"): the 13 agents of the first reading (V1 to V13), and
then, to cover the agents people use, every harness in the Artificial Analysis Coding Agent Index v2.1 (B1, 14
harnesses), the ten most-used coding harnesses on OpenRouter over 30 days (B3), and Antigravity CLI (V14), added at the
author's request. A harness of the ranking counts when its documentation describes loading a code repository's
instruction files; the index's harnesses are all taken. The sources overlap; together they add 14 agents (V14 to V27),
and 19 of the 27 come from the index or the ranking. Two practitioner tier lists on X (W7, W8) serve as a cross-check:
their top tiers name only two harnesses outside the sample. Cursor's documentation now redirects to Grok Build's and is
read as V15; JetBrains, part of the first reading, is not counted: its documentation renders its text with JavaScript,
so neither the word counts nor M4 and M5 could read it, and it is in neither the index nor the ranking; its rendered
navigation is stored in the capture but was not coded.

**What they call the layer.** The umbrella word each vendor's own documentation uses for the whole set (M3).
[`scripts/vendor_docs.py`](../scripts/vendor_docs.py) fetched the 42 pages that present each vendor's mechanisms and
stored their hashes and word counts, not the pages. [`scripts/vendor_nav.py`](../scripts/vendor_nav.py) rendered 40 of
them in a headless Chrome (the other two are DeepSeek Harness's Markdown files, in a repository with no navigation),
with one more page that opens Kimi Code CLI's "Customization" tab and JetBrains's page, and stored the navigation of
each vendor's first page (its sidebar groups and the tab it marks as open), the headings of every page and the outline
of the vendor's llms.txt index, read up to where the whole documentation begins (Kilo Code appends it to its index;
Gemini CLI's llms.txt is the whole documentation from its first line, so only its title is stored; ZCode's llms.txt
address returns an HTML page). The capture was run twice, at 14:45 and at 15:27 UTC with the script as of commit 47c3085
(later commits change only its exit status and its docstring); the two agree on every heading and navigation line except
one star count, and their llms.txt outlines differ because the script's reading of llms.txt indexes was corrected in
between ([`data/vendor-nav-20261210.json`](data/vendor-nav-20261210.json)).
[`scripts/umbrella_candidates.py`](../scripts/umbrella_candidates.py) lists from it every group or page title that holds
a family word, with the kinds of mechanism its items name
([`data/umbrella-candidates-20261210.tsv`](data/umbrella-candidates-20261210.tsv)).

A family is the umbrella (clear) when it labels a navigation group, or titles a page, whose items or headings name at
least three kinds of mechanism: instruction files, skills, MCP servers, hooks, subagents, plugins, commands. Settings,
permissions, models and themes are not kinds. It is used weakly when the group or page names one or two kinds. Not
counted: a label for one mechanism or feature ("Configure custom instructions", the "Extensions" of Gemini CLI and Zed),
a group about an editor, a URL path, a heading inside a page, and "Features", which names everything a product does. One
coder applied the rule; each decision, with the items it rests on, is in
[`data/umbrella-coded-20261210.tsv`](data/umbrella-coded-20261210.tsv).

| Umbrella word family | Used as the umbrella | Used, but weakly |
|---|---|---|
| **customize / customization** | Codex (the page "Customization": AGENTS.md, skills, MCP, subagents), GitHub Copilot ("Customize Copilot"), VS Code ("Customize and Extend"), Devin Desktop ("Devin Local Customizations"), Amp ("Customize"), Factory ("Customize the Harness"), Grok Build ("Customize"), Pi ("Customize Pi"), Kimi Code CLI ("Customization"), Kilo Code ("Customization"), Oh My Pi ("Customize") | Claude Code ("Customize behavior", the Agent SDK section of its llms.txt: skills, plugins), OpenHands ("Repository Customization": skills, hooks) |
| **configuration** | Codex (the open tab "Configuration"), Cline ("Configurations"), OpenCode ("Configure"), Mistral Vibe ("Configuration"), Hermes Agent ("Hermes Agent Configuration") | Gemini CLI ("Configuration": custom commands, GEMINI.md), Kiro ("Configuration scopes"), Muse Code ("Configuration and context": AGENTS.md, memory), Kimi Code CLI ("Config Files": MCP, hooks), Qwen Code ("Qwen Code Configuration": context files), mini-swe-agent ("Agent configuration": prompt templates) |
| **extend** | Claude Code ("Extend Claude Code"; its "Configuration" section holds settings, permissions and environments), VS Code (the same "Customize and Extend" group), Antigravity CLI ("Extend"), Muse Code ("Extending and automating"), Oh My Pi ("Ways to extend omp"), OpenHands ("Extend OpenHands") | Codex ("Extend ChatGPT and Codex": MCP), GitHub Copilot ("Extend Copilot with tools and context": MCP, plugins), Kilo Code ("Extending Kilo": MCP, plugins) |
| **context engineering** | goose ("Context Engineering") | |
| no umbrella word | Zed (its "Customization" group holds the editor's appearance and keys), DeepSeek Harness (documented in its repository), ZCode (no family word in its page's title or headings; its sidebar could not be captured, and its llms.txt address returns an HTML page) | |

So under this rule "customize" is the most common umbrella: 11 vendors use it as one (13 counting weak uses), against 6
(9) for "extend" and 5 (11) for "configuration". "Configuration" is common, but six of its eleven vendors use it for a
group or page that names one or two kinds, beside settings. Seven vendors have no umbrella under the rule: Gemini CLI,
Kiro and Qwen Code put most of the mechanisms under "Features", mini-swe-agent has few mechanisms to gather, Zed and
DeepSeek Harness have no family word for the set, and for ZCode none was found in what could be read (one page, no
navigation). Among the 14 agents added to cover use, "customize" is the umbrella of 5 and "configuration" of 2. Claude
Code, Codex, GitHub Copilot, VS Code, Muse Code, Kimi Code CLI, Kilo Code, Oh My Pi and OpenHands appear in more than
one row.

The result depends on the rule, and the rule was written after a first coding of the same pages, which judged by reading
which section gathers the mechanisms (the file `data/umbrella-coded-20261210.tsv` as of commit 4448c60). That coding
gave "customize" 10 vendors and "configuration" 8, and among the 14 added agents it put "configuration" ahead, 6 to 4;
under the rule the order among them is reversed (5 to 2). Requiring at least one, two, three, four or five kinds under
the label ([`scripts/umbrella_thresholds.py`](../scripts/umbrella_thresholds.py)), with the kinds the script finds
(corrected where the coder recorded a misreading), gives "customize" 13, 13, 11, 11 and 7 vendors, "extend" 9, 8, 6, 6
and 4, and "configuration" 11, 7, 5, 2 and 2: "customize" leads at every threshold. Two of the five clear uses of
"configuration", Mistral Vibe's and Hermes Agent's, rest on the headings of a settings page rather than on a navigation
group; their llms.txt indexes list the mechanisms elsewhere (Mistral Vibe's as pages beside "Configuration", Hermes
Agent's under "Core Features", "Automation" and "Integrations"), so without them the count is 3. VS Code and GitHub
Copilot share their vocabulary and are counted as two vendors; without VS Code, "customize" has 10. On the pages read,
"configur*" is the more frequent word for 15 of the 27 vendors and "customiz*" for 10 (goose uses both equally, ZCode's
page neither); the pages were chosen as the ones that present the mechanisms, so the counts describe those pages, not
each vendor's whole documentation.

**What they call the files.** The instruction file has as many names as the layer. Measurement M5
([`scripts/agent_files.py`](../scripts/agent_files.py)) counted the instruction and settings file names in the 27
agents' documentation and kept the eight most frequent of each kind, with snippets; each agent's own files were coded
from the snippets, with a quote ([`data/agent-files-coded-20261210.tsv`](data/agent-files-coded-20261210.tsv)). Eleven
agents name no instruction file of their own and read AGENTS.md (Codex, Amp, OpenCode, Factory, Muse Code, DeepSeek
Harness, Mistral Vibe, ZCode, Kimi Code CLI, OpenHands, Zed). Fifteen name their own: CLAUDE.md, GEMINI.md (Gemini CLI
and Antigravity CLI), QWEN.md, .hermes.md (Hermes Agent, first in its order .hermes.md, AGENTS.md, CLAUDE.md,
.cursorrules; its persona file SOUL.md loads beside it), RULES.md (Oh My Pi), SYSTEM.md (Pi, a file that replaces Pi's
system prompt; Pi reads AGENTS.md and CLAUDE.md as its context files), .github/copilot-instructions.md (GitHub Copilot
and VS Code), .goosehints, and the folders .kiro/steering/, .clinerules/, .devin/rules/, .grok/rules/, .kilo/rules/ and
.agents/rules/. mini-swe-agent names none. Settings have no common location: 26 agents name a settings file, at 25
different paths (only Grok Build and OpenHands both say just config.toml), in three formats (17 JSON, 5 TOML, 4 YAML).
The bare file name recurs, in most agents inside a folder named after the agent (Kiro's is its managed-settings.json
for managed devices): settings.json in 11 agents, config.toml in 5,
config.json in 3, config.yaml in 2, and five names once (9 names in all). DeepSeek Harness names none in the documents
read. The one name almost everyone reads is AGENTS.md (26 of 27, section 2.6).

### 2.2 Research papers

In ten months the academic name changed four times, twice within the same research groups (P1 to P4):

| Date | Paper | Name |
|---|---|---|
| Sep 2025 | P1, PROFES 2025 | "Agentic Coding Manifests" |
| Oct 2025 | P2, MSR 2026 | "AI context files"; the practice is "context engineering" |
| Nov 2025 | P3, the same group as P1 | "agent context files"; they "evolve like configuration code" |
| Feb 2026 | P4 v1, AIware 2026 | eight "configuration mechanisms" (context files, settings, skills, subagents, commands, hooks, rules, MCP), each instance a "configuration artifact" |
| Jun 2026 | P4 v5, same paper | retitled *Harness Engineering for Agentic AI Coding Tools*: "This customization of the harness, not only the context, is harness engineering." |

P4 is the only one of these that names the whole set. It calls the set **configuration** and the practice **harness
engineering**. Later 2026 papers (P6 to P9, section 2.4) use "configuration" for the files as well.

### 2.3 Standards

There is no standard for the whole set and no name for it. Each standard covers one part: AGENTS.md (instruction files),
Agent Skills (skills), MCP (tools), all three now under the Agentic AI Foundation (S1 to S3, S5, S6), and Agent Plugins
1.0 (a package of skills and MCP servers, maintained by an independent committee; hooks, commands, agents and rules are
"too client-specific" for version 1) (S4). Settings, permissions, hooks and subagents have no shared format that the
agents adopt ([005](../005-who-standardizes-what/) found proposals for each, none adopted).

### 2.4 How often each word is used

Measured on 10 Dec 2026 with [`scripts/term_usage.py`](../scripts/term_usage.py); raw counts, the exact queries and
sample titles are in [`data/term-usage-20261210.json`](data/term-usage-20261210.json) (M1). 2026 is a partial year.

| Term | arXiv 2024 | arXiv 2025 | arXiv 2026 | HN 2024 | HN 2025 | HN 2026 | GitHub repos |
|---|---:|---:|---:|---:|---:|---:|---:|
| *Umbrella candidates* | | | | | | | |
| agent configuration | 5 | 43 | 173 | 3 | 11 | 26 | 58,258 |
| agentic configuration | 5 | 43 | 173 | 0 | 0 | 1 | 58,222 |
| harness configuration | 0 | 0 | 54 | 0 | 1 | 13 | 2,474 |
| agent customization | 2 | 3 | 5 | 1 | 0 | 5 | 21,172 |
| agent extensions | 14 | 19 | 19 | 4 | 2 | 4 | 14,981 |
| agent setup | 8 | 21 | 32 | 5 | 24 | 148 | 49,823 |
| AI configuration | 0 | 1 | 8 | 0 | 6 | 7 | 29,707 |
| *Practice words* | | | | | | | |
| harness engineering | 0 | 0 | 63 | 1 | 2 | 334 | 12,821 |
| context engineering | 0 | 36 | 102 | 0 | 478 | 357 | 28,807 |
| agent harness | 0 | 4 | 634 | 1 | 24 | 1,185 | 66,740 |
| *One mechanism* | | | | | | | |
| context files | 0 | 2 | 22 | 8 | 55 | 76 | 45,645 |
| custom instructions | 6 | 12 | 5 | 152 | 159 | 132 | 45,160 |
| agent instructions | 3 | 3 | 36 | 2 | 35 | 143 | 78,878 |
| rules files | 0 | 0 | 13 | 3 | 38 | 28 | 71,619 |
| agent rules | 0 | 3 | 11 | 0 | 14 | 39 | 44,619 |
| agent manifest | 1 | 1 | 2 | 0 | 1 | 1 | 6,654 |
| agentic coding manifest | 0 | 1 | 0 | 0 | 0 | 0 | 23 |
| agent skills | 6 | 12 | 428 | 2 | 55 | 776 | 479,139 |
| agent plugins | 0 | 0 | 2 | 0 | 4 | 29 | 42,852 |
| agent settings | 57 | 134 | 265 | 1 | 1 | 4 | 26,672 |

Measured 2026-12-10T08:29:38Z to 2026-12-10T08:37:24Z. arXiv: computer-science categories, by submission year; HN:
stories and comments, by year; GitHub: repositories whose name, description or README contains the phrase.

What the numbers say, read together with the sample titles stored in the data file:

- **"Agent configuration" is the umbrella phrase research uses for this layer, but most of its uses mean something
  else** (section 2.5): of its 160 literal uses in 2026, 31 mean the configuration layer, against 1 for "agent
  customization". The layer uses rose from 8 in 2025 to 31 in 2026, and from 1 to 16 in papers about coding agents.
  Examples: "Instruction Adherence in Coding Agent **Configuration Files**" (P6), "Who Delegates to AI? Evidence from
  **Agent Configurations** in Github" (P8), "Agentic **Configuration Management**" (P7). P9, "Scanning the Harness:
  **Configuration** Exposures in AI Coding-Agent Supply Chains", uses the two words exactly as this paper proposes: the
  harness is the program, the instructions, skills, hooks, tool-server declarations and subagent definitions are its
  configuration.
- **"Agent customization" is almost unused outside vendor menus**: in 2026 arXiv abstracts it has 2 literal uses, 1 of
  them for the layer, against 160 and 31 for "agent configuration"; on Hacker News, 5 mentions against 26. The vendors'
  favourite word has not reached the people who write and talk about the subject.
- **"Harness" is the fastest-rising word**: "agent harness" went from 4 papers in 2025 to 634 in 2026 and from 24 to
  1,185 Hacker News mentions; "harness engineering" from 2 to 334 on Hacker News. "Context engineering" peaked on Hacker
  News in 2025 (478) and fell in 2026 (357). The practice is being renamed from context to harness, which matches
  section 1: the practice now covers controls, not only context.
- **"Harness configuration" appeared in 2026** (0 papers before, 54 in 2026), but 45 of its 50 literal uses mean a
  pairing of model and harness in a benchmark ("18 model-harness configurations"), not the files people write (section
  2.5).

Limits of this measurement:

- **The search engines merge word forms.** "agent configuration" and "agentic configuration" return the same arXiv
  counts (5, 43, 173) and almost the same GitHub count, so arXiv and GitHub match stems, not exact phrases. Read each
  row as a word family.
- **Some phrases have older, unrelated senses.** "agent settings" (265 papers in 2026) is mostly reinforcement learning
  and economics; "agent configuration" before 2025 is mostly multi-agent systems. The 2026 sample titles of "agent
  configuration" are on this subject; the counts are still upper bounds.
- **GitHub repository counts are weak evidence.** GitHub's search is fuzzy and counts every repository that mentions the
  words anywhere in a README (479,139 for "agent skills"). They are kept for completeness and not used in the argument.

### 2.5 What the phrases actually mean

Counts overstate use. arXiv matches word stems and a phrase can mean other things, so every 2025 and 2026 arXiv entry
matching six umbrella phrases was downloaded ([`scripts/arxiv_entries.py`](../scripts/arxiv_entries.py), M2: 378
entries, 372 unique) and each literal use (329) was coded for its sense from a window of text around it, using a written
[codebook](../scripts/codebook-sense.md): **C** the configuration layer, **S** a setup or experimental condition, **M**
a multi-agent structure, **O** other. Two coders labelled all uses independently: coder A, the AI assistant that ran
this study, and coder B, a separate headless Claude Sonnet 5.5 run that was given only the codebook and each use's title
and window as its task, with no tools, settings or instruction files (Claude Code still adds its own system prompt, the
date, the platform and the signed-in account) ([`code_senses.py`](../scripts/code_senses.py)). They agreed on 90.6% of
the senses (Cohen's kappa 0.85) and on the coding-agent flag with kappa 0.86. The study's assistant then settled every
row where coder A differed from either run of coder B (below), against the full abstract. The adjudicator is also coder
A, so the adjudication is not independent; both coders' labels are published so that it can be checked.

All labels are in [`data/`](data/): coder A, coder B (`senses-coder-b-isolated-20261210.tsv`), the adjudicated labels,
and a first run of coder B (`senses-coder-b-20261210.tsv`) that lacked the isolation: the operator's own instructions
were in its context. The isolated run agrees with the first on 93.3% of the senses (kappa 0.90). Its 15 new
disagreements with coder A (11 senses, 4 coding-agent flags) were settled against the full abstract: 14 in coder A's
favour, and one in coder B's ("federated RL on multi-agent setups" is M, which the codebook defines "LLM-based or not";
its O also lists reinforcement-learning agents, and the tie was settled by its rule that agent count, roles or topology
mean M; coder A and the first run had O). On 12 rows (4 senses, 8 coding-agent flags) the adjudicated label differs from
the one coder A and the isolated coder B agree on: in each, the first run of coder B disagreed with them, and the full
abstract supported its label.

| Phrase | Year | arXiv hits | literal uses | C layer | S setup | M multi-agent | O other | C share |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| agent configuration | 2025 | 43 | 39 | 8 | 10 | 18 | 3 | 21% |
| agent configuration | 2026 | 173 | 160 | 31 | 97 | 28 | 4 | 19% |
| agent customization | 2025 | 3 | 1 | 1 | 0 | 0 | 0 | 100% |
| agent customization | 2026 | 5 | 2 | 1 | 0 | 0 | 1 | 50% |
| harness configuration | 2026 | 54 | 50 | 5 | 45 | 0 | 0 | 10% |
| agent extensions | 2025 | 19 | 5 | 0 | 0 | 3 | 2 | 0% |
| agent extensions | 2026 | 19 | 10 | 1 | 1 | 1 | 7 | 10% |
| agent setup | 2025 | 21 | 21 | 1 | 5 | 13 | 2 | 5% |
| agent setup | 2026 | 32 | 32 | 1 | 17 | 12 | 2 | 3% |
| AI configuration | 2025 | 1 | 1 | 1 | 0 | 0 | 0 | 100% |
| AI configuration | 2026 | 8 | 8 | 2 | 2 | 1 | 3 | 25% |

So "agent configuration" refers to the layer more often than any other umbrella phrase (31 uses in 2026, against 1 for
"agent customization"), and increasingly for coding agents, but about four in five of its uses mean something else,
mostly an experimental setup ("we evaluate 11 agent configurations from four model families") or a multi-agent
structure. That collision is
real and is counted against the word in section 3.

### 2.6 What the open standards cover

| Part of the layer | Open standard |
|---|---|
| instruction files (guidance) | AGENTS.md (S1) |
| skills (guidance, with scripts) | Agent Skills (S2) |
| tool servers | MCP (S3) |
| a package of skills and MCP servers | Agent Plugins 1.0 (S4, S7): "exactly two component types"; commands, hooks, agents, rules and LSP servers "remain too client-specific"; installation, distribution, policy and permissions stay with each client |
| commands, rules, subagents, custom agents | none |
| settings, permissions, sandbox, hooks (the controls half) | none adopted; proposals exist, none supported by the 27 agents ([005](../005-who-standardizes-what/)) |
| policy outside the harness (network proxy, sandbox) | agentgateway (S11), OpenSandbox (S12), both Agentic AI Foundation projects |

Agent Plugins standardizes the package, not what is in it beyond skills and MCP. No open standard that the agents or the
Agentic AI Foundation name defines the settings, permissions, sandbox rules or hooks a harness reads; the only control
the standards define is Agent Skills' experimental `allowed-tools` field, "a space-separated string of tools that are
pre-approved to run", whose "support … may vary between agent implementations" (S2). The Agentic AI Foundation now hosts ten projects (S6); two of them enforce policy
on agents (agentgateway: "fine-grained RBAC with CEL policy engine" for agent traffic; OpenSandbox: per-sandbox egress
policies), but both act outside the harness, on the network or the machine.

*Correction, 14 December 2026.* The paragraph above held for the standards that the agents and the Agentic AI Foundation
name, which were this section's sources. A search by kind (question [005](../005-who-standardizes-what/)) finds open
proposals for hooks, permission rules, sandboxes and memory, the earliest from August 2025, and Agent Plugins' 1.1.0
working draft defines hooks; none of them is supported by any of the 27 agents.

**How the existing standards arose.** Each began as one vendor's format or a small coalition's file, and later moved to
a neutral steward:

| Standard | Started by | Specification repository created | Neutral steward |
|---|---|---|---|
| MCP | Anthropic, announced 25 Nov 2024 (S8) | 24 Sep 2024 | Agentic AI Foundation, 9 Dec 2025 (S5) |
| AGENTS.md | "collaborative efforts" of OpenAI Codex, Amp, Google Jules, Cursor, Factory (S1) | 19 Aug 2025 | Agentic AI Foundation, 9 Dec 2025 (S5) |
| Agent Skills | Anthropic, Claude feature 16 Oct 2025, "an open standard" 18 Dec 2025 (S9) | 16 Dec 2025 | Agentic AI Foundation, 22 Oct 2026 (S10) |
| Agent Plugins | Vercel, "refined collaboratively" with AWS, Anysphere, GitHub, Microsoft, OpenAI (S7) | 3 Apr 2026 | none; steering committee of AWS, Cursor, Microsoft, OpenAI, Vercel (S4) |
| controls (settings, permissions, hooks) | none among the standards the agents name; proposals by others ([005](../005-who-standardizes-what/)) | none adopted | none |

Repository dates are from the GitHub API. The controls half has no starting point of this kind: every agent keeps its
settings, permission rules and hooks in its own format.

**Who adopts them** (M4, 10 Dec 2026). Two sources for each agent: the standard's own client list (**L**) and the
agent's own documentation, read through its `llms-full.txt` or `llms.txt`, or for DeepSeek Harness, Pi and
mini-swe-agent their repository's Markdown files (**D**: it describes reading or loading the
format; **D\***: only when a setting names the file). MCP publishes no client list.

| Agent | AGENTS.md | Agent Skills | MCP | Agent Plugins |
|---|---|---|---|---|
| Claude Code | D | L D | D | – |
| OpenAI Codex | L D | L D | D | L D |
| GitHub Copilot | L D | L D | D | L |
| VS Code | L D | L D | D | L D |
| Gemini CLI | L D\* | L D | D | – (M) |
| Kiro | D | L D | D | L D |
| Devin Desktop | L D | D | D | L D |
| Cline | D | D | D | – |
| Amp | L D | L D | D | – |
| Zed | L D | D | D | – |
| goose | L D | L D | D | – |
| OpenCode | L D | L D | D | – |
| Factory | L D | L D | D | D |
| Antigravity CLI | D | D | D | L (as "Google Antigravity") |
| Grok Build | L (as Cursor) D | L (as Cursor) D | D | L (as Cursor) D |
| Muse Code | D | D | D | – |
| DeepSeek Harness | D | D | D | – |
| Mistral Vibe | D | L D | D | D |
| Pi | D | L D | D | – |
| ZCode | D | D | D | – |
| Kimi Code CLI | D | D | D | – |
| Qwen Code | D | D | D | – (M) |
| mini-swe-agent | – | – | – | – |
| Hermes Agent | D | L D | D | L D |
| Kilo Code | L D | D | D | – |
| Oh My Pi | D | D | D | – |
| OpenHands | D | L D | D | L D |
| **agents supporting it (of 27)** | **26** | **26** | **26** | **11** |

(M): mentioned, but not as something the agent reads. Gemini CLI's documentation lists only third-party extensions
that carry the format; Qwen Code's has an "Agent Plugins Experimental" navigation entry, but no page read describes
loading it.

Among these 27 agents, the three standards the Agentic AI Foundation hosts are close to universal: AGENTS.md, Agent
Skills and MCP are each documented by 26; mini-swe-agent documents none of the four. Agent Plugins, eight months after
its specification repository was created, is supported by 11: 9 by their own documentation and 2 more by the standard's
list. The two sources disagree in both directions, so neither is enough alone. The lists are incomplete: 14 agents
document reading AGENTS.md but are not on its list (Claude Code since version 2.1.277 of 18 September 2026: "in a
project with no CLAUDE.md, Claude Code reads AGENTS.md instead", V1), 11 document Agent Skills but are not on its list,
and Factory and Mistral Vibe document Agent Plugins but are not on its list. The other way round, GitHub Copilot and
Antigravity are on the Agent Plugins list, but none of their documentation pages read mentions it. Every cell's evidence
is quoted in [`data/standard-adoption-coded-20261210.tsv`](data/standard-adoption-coded-20261210.tsv); the snippets it
was coded from are in [`data/standard-adoption-20261210.json`](data/standard-adoption-20261210.json), produced by
[`scripts/standard_adoption.py`](../scripts/standard_adoption.py). [`simulation/layer-lab/`](simulation/layer-lab/)
renders this section and the file names of section 2.1 as an 18-second video: the 27 agents on a ring, the guidance they
share converging on the open standards, and the controls each keeps in a settings file of its own.

## 3. What it should be called

### 3.1 What a good name must do

Set before choosing, from section 1:

1. **Cover both halves.** It must include hooks and permissions (controls), not only text (guidance).
2. **Not collide.** It must not already mean a narrower thing in the same field.
3. **Be neutral.** It must not be one vendor's product word.
4. **Be in use.** Readers must already recognise it (section 2).
5. **Fit what organizations do with it.** These files are written, reviewed, versioned, released and checked on
   machines. The name should belong to that tradition.

### 3.2 The candidates

| Candidate | 1 covers both | 2 no collision | 3 neutral | 4 in use | 5 lifecycle | Verdict |
|---|---|---|---|---|---|---|
| context, context files | no: hooks and permissions are not context | yes | yes | strong in papers | weak | the right name for the **guidance half**, not the whole |
| rules | no | no: Cursor's, Cline's and Devin's mechanism, and one of P4's eight | no | medium | governance connotation | no |
| policy | partly | no: Gemini CLI's "Policy engine" | yes | low | governance connotation | no |
| instructions, custom instructions | no | no: Copilot's product word | no | high for one part | weak | the name of one part |
| manifest | yes | no: plugin.json is a manifest | yes | dropped by its own authors (P1 to P3) | medium | no |
| extensions | yes | no: VS Code and Gemini CLI extensions are packages | no | "extend" is the umbrella of 6 vendors, Claude Code and OpenHands among them (9 counting weak uses) | weak | no |
| harness | yes | no: the harness is the program that **reads** the files (P5) | yes | rising fast | medium | the name of the **runtime and the practice**, not of what people write |
| customization(s) | yes | partly: also means themes and key bindings (Zed's "Customization" section) | yes | the most common umbrella in vendor documentation (11 vendors of 27 under our rule, 13 counting weak uses), but almost unused elsewhere: 5 papers and 5 HN mentions in 2026 | weak: it suggests a personal tweak, and nobody speaks of reviewing or releasing customizations | the strongest alternative |
| **configuration** | yes: P4's eight configuration mechanisms include hooks, settings and MCP | partly: Claude Code's "Configuration" section holds settings, permissions, environments and pages on the model, terminal and status line, not the other mechanisms, and about four in five uses of "agent configuration" in papers mean something else, mostly an experimental setup or a multi-agent structure (section 2.5) | yes | the umbrella phrase research uses most for the layer among the six coded (31 of 160 literal uses in 2026; P4, P6 to P9); the umbrella of 5 vendors of 27 (11 counting weak uses), and the more frequent word on the pages read for 15 | **strong**: configuration management, configuration as code, version-controlled configuration | **recommended** |

"Governance connotation" means compliance and organizational policy, the everyday sense of the word. The
*governing* in GAL's name is the technical sense, steering and regulating, which the repository's
[README](../../../README.md#what-is-gal) explains.

### 3.3 Answer

**Agent configuration**: everything a person or an organization writes, outside the model's weights and the harness's
code, that changes what an agent reads, what it can do, or what it is allowed to do.

The words around it, each with one meaning:

| Term | Meaning |
|---|---|
| **agent configuration** | the whole layer (all of the above), across agents |
| **guidance** | the half the model reads: instruction files, skills, commands. Probabilistic, concatenated, budgeted |
| **controls** | the half the harness enforces: settings, permissions, sandbox, hooks. Deterministic, overridden by precedence |
| **harness** | the program that reads agent configuration and runs the model (P5) |
| **harness engineering** | the practice of shaping an agent through its harness and its configuration (P4 v5, W1 to W4) |
| **plugin** | a package of agent configuration that installs as one unit (S4, V1) |

An analogy that holds: Terraform is the program, and its `.tf` files are "a Terraform configuration" (W6). The harness
is the program; agent configuration is what people write for it. The person most often credited with "harness
engineering" (W1) built Terraform.

### 3.4 Strongest evidence against

- **More vendors name the layer "customize" than anything else**, under the rule used (11 vendors of 27 against 5 for
  "configuration"; 13 against 11 counting weak uses; the first coding by reading gave 10 against 8), although
  "configuration" is the more frequent word on the pages read for 15 vendors. If the market
  settles on one word, it may be that one. The case for "configuration" rests on coverage, the research literature and
  the lifecycle organizations need, not on vendor counts.
- **"Configuration" already means "settings" inside Claude Code**, the most-used agent in P4's sample (1,297 of 2,853
  repositories). Readers from that tool may hear "settings only". The definition above has to travel with the word.
- **Most uses of "agent configuration" in papers mean something else** (81% in 2026, section 2.5), mostly an
  experimental setup or a multi-agent structure. The term has to travel with its definition, and papers describing
  experimental conditions would help readers by saying "setup" or "model-harness pair" instead, or, as one benchmark
  does, "agent variant" (B2).
- **"Harness engineering" is rising fastest** (section 2.4) and the leading paper adopted it. It names the practice
  well; it does not name the files, which is why both terms are kept.
- **Stronger models may need less of the layer.** P10 finds that for frontier models the harness that fixes least does
  best: "the best harness is the one that decides the least". If harnesses fix fewer presets and people write less
  guidance, the layer shrinks. P10 measures the harness's own presets, not the files users write, so this is a
  hypothesis about the layer, not a finding; the name would still cover what remains.

### 3.5 What would change this answer

- A common standard (AAIF, Agent Plugins, or a vendor majority) names the whole layer with another word. Names follow
  use.
- A rerun of the measurement in section 2.4 six months from now shows "agent configuration" falling while another
  umbrella term rises.
- Practitioners asked directly overwhelmingly use another word.

## 4. What this means for the next questions

Section 2.6 shows that the controls half is exactly the part no adopted open standard covers, and Agent Plugins packages only
skills and MCP servers: a package format cannot make portable what the layer beneath it does not define. Each of the
three standards the Agentic AI Foundation hosts began as a format one vendor or a small coalition already shipped, and
moved to the foundation 4 to 15 months after its specification repository was created; the controls half has no such
starting point, and the foundation's policy projects enforce controls outside the harness instead. Where a standard
exists, most agents now document it: of the 27 agents measured, 26 document each of AGENTS.md, Agent Skills and MCP, and
11 support Agent Plugins (9 by their own documentation), eight months after its specification repository was created.
Where none exists, the files diverge: the 26 agents that name a settings file keep it at 25 different paths, in three
formats (section 2.1). Section 1.3 already shapes question 006: **a standard for the guidance half can fix file names,
locations, formats and load order, but it cannot guarantee an effect**, because in the agents read the model settles
conflicts between the concatenated texts. Only the controls half can be given guaranteed semantics. P10 bears on it only
by analogy: with frontier models, the presets a harness fixes in advance cost score; whether the guidance users write
behaves the same way is a hypothesis it does not test. Question 002 builds the taxonomy of mechanisms on the four
harness parts used here.

## Limitations

- Vendor documentation changes monthly; every page was read on 10 December 2026: fetched once for the word counts and M4
  and M5, and rendered twice for the navigation, with the same headings and navigation (one star count apart) (Muse Code
  and mini-swe-agent read again that afternoon, after an independent check found a page and a file name the first read
  had missed; see [sources.md](sources.md)).
- The sample (section 2.1) follows use as two sources see it: one benchmark's index (B1) and one ranking that counts
  only traffic routed through OpenRouter (B3), which probably under-counts harnesses used through a vendor's own
  subscription. 8 of the 27 agents are in by choice, and the coding-harness rule that admits Hermes Agent and excludes
  OpenClaw selects on what M4 and M5 measure. JetBrains, part of the first reading, is not counted: neither the word
  counts nor M4 and M5 could read its documentation, which renders its text with JavaScript.
- Some long pages and papers came back only partly verbatim; claims drawn from the rest are marked in
  [sources.md](sources.md). Only the abstracts of P6 to P10 were read.
- M4 and M5 read at most 40 linked pages per agent besides the index (ten agents reached it); a "not found" cell means
  not found in the pages read.
- Phrase counts measure use of a phrase in any sense; see the notes in section 2.4.
- The umbrella count depends on its rule (section 2.1), which was written after a first coding of the same pages by
  reading. That coding gave "customize" 10 vendors and "configuration" 8, and the reverse order among the 14 added
  agents (6 to 4); the rule, which needs three kinds of mechanism under the label, gives 11 and 5. One coder applied it,
  and two of the five clear uses of "configuration" rest on a settings page's headings. The word counts describe the 42
  pages chosen as the ones that present the mechanisms.
- The umbrella words and the agents' own files (section 2.1) and adoption (section 2.6) are read from what vendors
  document and what standards list; both can lag the software, and one coder (the assistant that ran this study) judged
  each. Every judgement is quoted or named in the data files so it can be checked.
- The benchmark figures in section 1.1 (Artificial Analysis, B1 and B2 in [sources.md](sources.md)) are cited as
  published, not rerun; they run each harness with its default settings, so they say nothing about the files users
  write.
