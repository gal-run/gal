# 005. Who standardizes what today, and where are the gaps?

*Answered 14 December 2026. Sources: [sources.md](sources.md). Raw data: [data/](data/).*

## The question

Question 001 found three published standards for the layer (`AGENTS.md`, Agent Skills, MCP), a fourth for packages
(Agent Plugins), and none for the controls. Question 004 found that what moves between agents is what has a standard,
and that what the harness runs (hooks, permission rules) does not move.

This question asks who writes the standards. **For each kind of configuration (002) and for each of the four things a
control needs in order to move with its effect (004, section 4), which published specification defines it, who
stewards that specification, and how many of the 27 agents support it?** Where no specification does, there is a gap.

## 1. What was measured

**Measurement M10, a census of the standards.** A candidate is a specification for one of 002's 19 kinds, or for the
protocol across which an agent's harness asks for a decision. Candidates come from three sources:

1. The Agentic AI Foundation's ten projects (001, S6). Three specify a kind: `AGENTS.md`, Agent Skills and MCP. The
   other seven are an agent, products, a model API, an environment format or an agent-to-agent protocol (Agent
   Router, Agent2Agent, agentgateway, goose, Open Responses, OpenEnv, OpenSandbox).
2. The standards that the 27 agents' own documentation names, in the text read by measurement M8 (004): Agent Plugins,
   the Agent Client Protocol (ACP), the Language Server Protocol (LSP) and Development Containers. OpenTelemetry (named
   by 16 agents) and JSON Schema (18) specify telemetry and a schema language, not a kind; Agent2Agent (2) is above.
3. Web searches on 14 December 2026 for each kind and requirement the first two sources leave without a standard:
   hooks, permission rules, memory, sandboxes and whole-agent definitions. Ten proposals were read (C8 to C17).

[`scripts/standards.py`](../scripts/standards.py) read each candidate's normative text and governance files from its
own repository, pinned to a commit, on 14 December 2026 between 09:11 and 09:13 UTC. Two were read again, with the
reason recorded in the data file: `AGENTS.md`, whose rules sit in its website's components, and LSP, whose 3.17 text
calls itself the previous version (3.18 was read). In all 262 files and 3.57 million characters. The data file keeps the
SHA-256 of every file, the windows where an item's marker matched, and which agents' documentation names the
candidate, not the specifications' text: [`data/standards-20261214.json`](data/standards-20261214.json).

**What each specification defines.** The unit is one (candidate, item) pair: 17 candidates × 23 items = 391 pairs.
The items are 002's 19 kinds and the four requirements of 004, section 4: a set of **events** at which a control is
called, a **vocabulary of actions** it matches, a **decision protocol** (what it returns and what the harness must do),
and a **law of combination** for several decisions. Each pair is coded `defines`, `leaves-open` (the text says the
item is left to implementations or out of scope) or `not-documented`, by the codebook
[`scripts/codebook-standards.md`](../scripts/codebook-standards.md). Coder A, the AI assistant conducting the study,
searched each specification's whole text and gave a verbatim quote of at most 25 words for every `defines` and
`leaves-open`. Coder B (Claude Sonnet 5.5, run blind by [`scripts/code_standards.py`](../scripts/code_standards.py)) saw
up to five windows per pair. They agreed on 90.8% of codes (Cohen's kappa 0.742) and on 91.6% of addressed-or-not
(kappa 0.758). The 36 disagreements were settled by reading the specification: 25 for coder A and 11 for coder B, each
with its reason in [`data/standards-coded-20261214.tsv`](data/standards-coded-20261214.tsv). One agreed row was changed:
ACP's system prompt `mode`, which appends to or overrides the agent's own instructions, a law of combination that
neither coder's windows showed. `code_standards.py check` confirms every quote in the coded file is verbatim in the
text read.

**Who supports it.** For `AGENTS.md`, Agent Skills, MCP and Agent Plugins 1.0, question 001's measurement M4 (10
December 2026). For the others, every agent whose M8 text names the candidate: 45 (candidate, agent) rows, coded
`supports` (the documentation says the agent implements or can be used through it) or `mentions`, by two coders.
They agreed on 93.3% (kappa 0.762); the three disagreements were settled, two for coder A and one for coder B
([`data/adoption-coded-20261214.tsv`](data/adoption-coded-20261214.tsv)).

## 2. What the standards define

| Key | Standard | Steward | Status on 14 Dec 2026 | What it defines (of the 23 items) | Agents that support it (of 27) |
|---|---|---|---|---|---:|
| C1 | `AGENTS.md` | Agentic AI Foundation | no version | instruction files; "The closest AGENTS.md to the edited file wins" | 26 |
| C2 | Agent Skills | Agentic AI Foundation | specification page | skills; an experimental pre-approval of tools | 26 |
| C3 | Model Context Protocol | Agentic AI Foundation | 2026-07-28 | tool servers; prompts users invoke as commands; tool names and annotations. Consent is left to hosts | 26 |
| C4 | Agent Plugins | a project with a steering committee of five companies | 1.0.0 released; 1.1.0 a working draft | packages; skill discovery; MCP configuration. In 1.1.0: hooks with five events, six portable action profiles, allow or deny, any deny wins. Permissions and sandboxing are left to clients | 11 (1.0); 0 (1.1.0) |
| C5 | Agent Client Protocol | maintainers at Zed and JetBrains | v1 | the permission request and its outcome, tool kinds for display, modes, model choice, commands, MCP servers, a system prompt, subagents as child sessions. Sandboxing is left to the agent | 19 |
| C6 | Language Server Protocol | Microsoft | 3.18 | language servers | 11 |
| C7 | Development Containers | Dev Containers organization | reference | the container, its isolation settings, and how its settings merge | 7 |
| C8 | Agent Hooks Protocol | an independent project | draft | hooks: 19 events, a tool's origin and an optional kind, a deny effect, interceptors in order until a deny. Permissions and sandboxing are left to the harness | 0 |
| C9 | AGENT-HOOKS-0.1 | editors: Responsible AI / Agent Governance Toolkit | 0.1, released 22 Oct 2026 | hooks: eight closed interception points, allow, deny or transform, four composition profiles. Policy and sandboxing are out of scope | 0 |
| C10 | Agent Control Standard | OWASP | v0.1.0 | hooks to a "Guardian": seven required events, ALLOW, DENY, MODIFY, ASK, DEFER; an inventory of the agent's MCP servers, memory stores and skills. Policy is the deployment's | 0 |
| C11 | AgentHook | Agentic Thinking Limited | 0.2, draft | ten lifecycle events, a recommended vocabulary of twelve actions, allow, deny or ask | 0 |
| C12 | Open Agent Specification | Oracle | 26.3.1 | a whole agent: system prompt, model, tools, MCP, several agents; a confirmation flag per tool | 0 |
| C13 | Standard Agent Specification | Standard Agents | 0.2.0 | a whole agent: prompts, models, tools, subagents, skills, hooks that observe or transform, a code sandbox | 0 |
| C14 | agent-perms | one maintainer | releases on npm | permission rules for several agents: allow, deny or ask by tool and pattern, deny before ask before allow, sandbox, modes, with Claude Code's tool names as the common names | 0 |
| C15 | Portable Memory | MacPaw | v1.2 | memory bundles and how they merge | 0 |
| C16 | policy-mcp | Microsoft | 1.0 | permissions and a sandbox for an MCP server's process | 0 |
| C17 | Agent Identity Protocol | an independent project | v1alpha3 | authorization of MCP tool calls: allow, block or ask, default deny. Subprocess sandboxing is left to implementations | 0 |

Read by item, with the number of agents that have each kind (002):

| Item | Agents with it (002) | Defined by | Left open by |
|---|---:|---|---|
| model-choice | 27 | ACP, Open Agent Spec, Standard Agent Spec | |
| settings-file | 27 | agent-perms (a permissions file) | |
| instruction-file | 26 | `AGENTS.md` | |
| mcp-server | 26 | MCP (the protocol), Agent Plugins (configuration), ACP (at session setup), ACS (an inventory), Open Agent Spec | |
| plugin | 26 | Agent Plugins | |
| skill | 26 | Agent Skills, Agent Plugins (discovery), ACS (an inventory), Standard Agent Spec (by reference) | |
| command | 25 | MCP (server prompts), ACP (invocation) | |
| hook | 25 | Agent Plugins 1.1.0, AHP, AGENT-HOOKS, ACS, AgentHook, Standard Agent Spec | |
| permission | 25 | Agent Skills (pre-approval), ACP (the request), Open Agent Spec (a flag), agent-perms, policy-mcp, AIP | MCP, Agent Plugins, AHP, AGENT-HOOKS, ACS |
| subagent | 23 | ACP (as child sessions), Open Agent Spec, Standard Agent Spec | |
| tool-selection | 22 | Open Agent Spec, Standard Agent Spec | |
| sandbox | 21 | Dev Containers, Standard Agent Spec (its code tool), agent-perms, policy-mcp | Agent Plugins, ACP, AHP, AGENT-HOOKS, AIP |
| managed-policy | 20 | none | |
| mode | 16 | ACP, agent-perms | |
| memory | 14 | ACS (an inventory), Portable Memory | |
| system-prompt | 14 | ACP, Open Agent Spec, Standard Agent Spec | |
| scoped-rule | 12 | none | |
| ignore-file | 9 | none | |
| lsp-server | 9 | LSP | |
| **event set** | | Agent Plugins 1.1.0, AHP, AGENT-HOOKS, ACS, AgentHook, Standard Agent Spec | |
| **action vocabulary** | | MCP, Agent Plugins 1.1.0, ACP, AHP, AgentHook, agent-perms, policy-mcp, AIP | |
| **decision protocol** | | Agent Plugins 1.1.0, ACP, AHP, AGENT-HOOKS, ACS, AgentHook, agent-perms, AIP | |
| **law of combination** | | `AGENTS.md`, Agent Plugins 1.1.0, ACP, Dev Containers, AHP, AGENT-HOOKS, Open Agent Spec, agent-perms, Portable Memory, AIP | |

`defines` counts a part: MCP defines the protocol of a tool server, not the file that lists servers; ACP's tool kinds
are for display. The detail field of each row says which part.

### 2.1 What the model reads, and the tools it calls: adopted, and stewarded by a foundation

`AGENTS.md`, Agent Skills and MCP are each supported by 26 of the 27 agents (001), and all three are now projects of
the Agentic AI Foundation of the Linux Foundation. They define instruction files, skills and tool servers. Each
defines little control. `AGENTS.md` is plain Markdown ("No. AGENTS.md is just standard Markdown"), and its one rule of
precedence is a rule for the model to apply. Agent Skills' only control is an experimental `allowed-tools` field,
"tools that are pre-approved to run", whose support "may vary between agent implementations". MCP says hosts "must
obtain explicit user consent before invoking any tool" and that "MCP itself cannot enforce these security principles
at the protocol level".

### 2.2 Where two programs meet: protocols, adopted in part

Agent Plugins 1.0 (11 agents), ACP (19), LSP (11) and Development Containers (7) each sit where programs built by
different makers meet: a plugin's author and the clients that load it, an editor and the agent it drives, an editor or
agent and a language server, a tool and the container it runs in.

ACP defines more of the agent's configuration than any other candidate (10 of the 23 items), because an editor that
drives an agent shows and sets it: its modes, model, commands, MCP servers and system prompt, and the request for a
permission. But the decision stays in the agent. ACP's permission requests "are advisory: the Agent performs its own
operations and is responsible for honoring the user's decision", its tool kinds are there because it "Helps clients choose
appropriate icons and UI treatment", and "ACP itself does not sandbox" the agent. The editor sees the decision; the rules that make it
stay in the harness.

### 2.3 The controls: proposals, none supported by any of the 27 agents

Ten specifications propose controls, memory or whole agents (C8 to C17). Their repositories were created between August 2025
(policy-mcp) and August 2026 (AHP). Agent Plugins' 1.1.0 working draft, started on 15 August 2026, has defined portable
hooks since 6 November 2026. None of the eleven is supported by any of the 27 agents. The two documentation windows
that name agent-perms are about each agent's own permission file. Antigravity's documentation lists Agent Plugins
1.1.0 (with `hooks.json`) as supported by the Antigravity App from v2.39.0, but not by the Antigravity CLI studied here.

The proposals define all four requirements between them, each in its own words:

| Requirement | How the proposals define it |
|---|---|
| The event before a tool call | `PreToolUse` (Agent Plugins, AgentHook), `tool.before` (AHP), `pre_tool_call` (AGENT-HOOKS), `toolCallRequest` (ACS), `tool_call_started` (Standard Agent Spec, which observes only): five names for one point |
| The decision | allow or deny (Agent Plugins); a deny effect (AHP); allow, deny or transform (AGENT-HOOKS); ALLOW, DENY, MODIFY, ASK or DEFER (ACS); allow, deny or ask (AgentHook, agent-perms); allow, block or ask (AIP); allow once, allow always, reject once, reject always (ACP's permission options) |
| The vocabulary of actions | six portable profiles, `mcp`, `shell`, `file.read`, `file.modify`, `web.fetch`, `web.search` (Agent Plugins); twelve recommended actions from `read` to `handoff` (AgentHook); ten display kinds (ACP); a tool's origin and an optional kind (AHP, which lists the kind's stability as an open question); Claude Code's tool names (agent-perms); the MCP server's names (AIP, MCP) |
| The law of combination | any deny denies (Agent Plugins); interceptors in order, stopping at a deny (AHP); one of four declared profiles, each failing closed (AGENT-HOOKS); deny, then ask, then allow (agent-perms); "Denied methods take precedence over allowed methods" (AIP); none stated (ACS, AgentHook) |

**They agree on the law and differ on the names.** Every law stated for decisions lets a deny win: in Agent Plugins'
words, "An allow does not override other denials or restrictions on execution." That is the strictest-wins law that
004 proved keeps a control's guarantee wherever it moves (004, `denyWins_monotone`, `port_keeps`). The events, the
decisions and, most of all, the actions are named differently in each. No two proposals share a vocabulary of
actions, and Agent Plugins keeps the native names out of it: `tool_name` and `tool_input` "retain their client-native
forms and are intentionally opaque".

### 2.4 Who writes them

| Steward | Standards | Supported by |
|---|---|---|
| A foundation | `AGENTS.md`, Agent Skills, MCP (Agentic AI Foundation); ACS (OWASP) | 26 each; ACS 0 |
| Several companies | Agent Plugins (a steering committee of AWS, Cursor, Microsoft, OpenAI and Vercel, 001); ACP (maintainers at Zed and JetBrains) | 11 and 19 |
| One company | LSP, policy-mcp (Microsoft); Open Agent Spec (Oracle); Portable Memory (MacPaw); AgentHook (Agentic Thinking); AGENT-HOOKS (its editors) | LSP 11; the rest 0 |
| An independent project | AHP, Standard Agent Spec, agent-perms, AIP; Development Containers (its own organization) | Development Containers 7; the rest 0 |

The adopted standards were started by makers of agents, editors or tool hosts (001, section 2.6). The control
proposals come mostly from security projects and companies outside the 27 agents' makers. Where a maker of one of the
27 agents publishes one, its own agents do not name it: policy-mcp is in Microsoft's GitHub organization, and neither
VS Code nor GitHub Copilot names it.

### 2.5 What no one defines

Three kinds are defined by none of the 17: **scoped rules** (instruction files that apply to some paths; 12 agents
have them), **ignore files** (9) and **managed policy**, the settings an organization imposes (20). Settings files
(27 agents) are defined only by agent-perms, as a file for permission rules.

## 3. Who standardizes what

### 3.1 What an answer must do

It must say, for each part, whether a specification defines it, who stewards that specification, and whether the
agents adopt it. Where no adopted specification defines a part, it must say so, and whether proposals exist. If there
is a pattern, it must name it and say what would show it wrong.

### 3.2 Answer: standards are adopted where separately built programs meet; the controls have proposals, not standards

| | Standards | What they define | Steward | Agents that support them (of 27) |
|---|---|---|---|---|
| Adopted formats | `AGENTS.md`, Agent Skills, MCP | what the model reads, and the tools it calls | the Agentic AI Foundation | 26 each |
| Protocols between programs | Agent Plugins 1.0, ACP, LSP, Development Containers | packages; editor and agent; language servers; containers | several companies, or one | 7 to 19 |
| Proposals | ten candidates, and Agent Plugins 1.1.0's hooks | hooks, permission rules, memory, whole agents; all four requirements between them | foundations, companies, single maintainers | 0 |

**A standard is adopted where a second program, built by someone else, must read the item.** The model reads
`AGENTS.md` and skills, and any model reads Markdown (004). A tool server built by one maker serves hosts built by
others (MCP). An editor drives agents built by others (ACP). A hook or a permission rule, by contrast, is read only by
the harness whose format it is. No second program has had to read it, so no maker of an agent has had a reason to adopt
another's format. The demand comes from outside the harness: an organization that wants one rule for five agents, or a
policy engine or security tool that wants to sit behind every harness. That is who writes the proposals: OWASP, a
governance toolkit, an identity protocol, a permissions library.

The first control inside a standard that agents already adopt arrived the same way. Agent Plugins added hooks in its
1.1.0 draft because a plugin, written by one maker, carries hooks into clients built by others. That made the
harness's events an interface between separately built programs.

**The gaps, in order of depth:**

1. **No adopted standard defines the rules of a control.** The adopted ones define a control's edges: Agent Skills'
   experimental pre-approval of tools, ACP's request for a permission (advisory, decided in the agent), and the
   isolation settings of a development container. The rules that decide (hooks, permission rules, settings files,
   managed policy) are in no standard that any of the 27 agents supports.
2. **The vocabulary of actions is the deepest gap.** The proposals agree on the law (a deny wins) and differ on names.
   Events and decisions differ in name and number, but "before a tool call" or "deny" means the same in each.
   Actions do not: a rule on `shell` (Agent Plugins), `execute`
   (AgentHook) or `Bash` (agent-perms) matches different sets of calls. Without a shared vocabulary, a control can move
   and match something else.
3. **Three kinds have no specification at all**: scoped rules, ignore files and managed policy.
4. **The adopted formats for text define no control and no scope.** `AGENTS.md` has one rule of precedence, for the
   model to apply, and no way to say which paths a rule covers.

This explanation fits the census. The census does not prove it. It predicts that the first control standard most
agents adopt will travel inside an interface that already crosses makers (plugins, ACP, MCP), not as a stand-alone
standard for controls.

### 3.3 Strongest evidence against

- **De facto standards are not in the census.** Claude Code's formats cross agents without a specification: its hooks
  run in 7 of the 24 other agents with hooks and `CLAUDE.md` is read by 15 of 25 (004). By import, Claude Code's hook
  format is the most adopted hook format, ahead of every proposal. The answer says no *specification* for controls is
  adopted, not that no control format crosses agents. 004 also found that the import keeps the text and loses the
  documented law in 5 of the 7.
- **Adapters need no agent's consent.** AHP says "A compatibility adapter can translate an existing vendor hook API
  into the same AHP contract". A proposal can reach an agent through an adapter or a plugin that the agent's
  documentation never names. Adoption here is what the agents' documentation says.
- **The census is one day and not complete.** The searches found seven proposals that were not read (sources.md).
  None is named by any of the 27 agents, except one memory format in a list of third-party extensions (Gemini CLI).
- **Drafts change.** Agent Plugins 1.1.0, AHP and AgentHook are drafts; the codes are of their text on 14 December.
- **The codes are this study's**, with kappa 0.742. A partial definition counts as `defines`.

### 3.4 What would change this answer

- Most agents documenting support for one control proposal, or for Agent Plugins' hooks once 1.1.0 is released. The
  second is what section 3.2 predicts.
- The Agentic AI Foundation or another foundation taking on a project for controls, with agent makers among its
  maintainers.
- A test showing that Claude Code's hooks have the same effect in the agents that import them, which would make them a
  standard in all but name. 004 found that 2 of those 7 agents document the law that gives a hook its effect.

## 4. Corrections to earlier answers

Reading the specifications corrected two earlier statements. Both are changed in this commit:

- **004, section 3.2** said "No standard defines a hook", and section 4 said "no standard covers what the harness
  runs". Agent Plugins' 1.1.0 working draft has defined portable hooks since 6 November 2026, and the proposals in
  section 2.3 define them too. Now: no *adopted* standard defines a hook; Agent Plugins' 1.1.0 draft does, and none of
  the 27 agents documents support for it.
- **001, section 2.6** said "No open standard defines the settings, permissions, sandbox rules or hooks a harness
  reads". That held for the standards the agents and the Agentic AI Foundation name, which were 001's sources. A search
  by kind (this question) finds open proposals for each, the earliest from August 2025, none supported by the 27 agents.
  001 now says so.

## 5. What this means for the next questions

- **Question 006 (is a standard for the whole stack needed, and what must it guarantee?)** gets its cases. Fifteen of
  the 17 specifications define at least one of the four requirements; two define all four, and both are drafts (Agent
  Plugins 1.1.0 and AHP). The others lack different ones: AGENT-HOOKS a vocabulary of actions, AgentHook a law, ACS
  both, agent-perms and AIP a set of events. 006 can ask, formally, whether the four
  are independent and whether together they are enough for a moved control to keep its guarantee. 004's `port_keeps`
  needs only the law. The vocabulary decides whether the moved control matches the same actions at all.
- **Question 007 (the foundation)**: if section 3.2 is right, a twelfth stand-alone proposal would join the ten with
  no adoption. What 007 specifies should travel in an interface the agents already adopt.
- **Enforcement (E002 to E004).** The proposals' decisions (allow, deny, ask, modify or transform, defer) are the forms
  an enforcement's verdict takes. Their one point of agreement, that a deny wins, is the law under which an enforcement
  holds whatever else is added (003, 004).

## Limitations

- Every specification was read once, on 14 December 2026, at the pinned commit in the data file. Drafts and releases
  change.
- The census comes from three sources. The searches are recorded by topic and date, not by exact query string (sources
  section 3). Seven proposals found were not read. Only specifications in public GitHub repositories were read.
- Adoption of `AGENTS.md`, Agent Skills, MCP and Agent Plugins 1.0 is 001's (10 December). For the rest it is from the
  agents' documentation as read by 004's M8 (14 December). Both are documentation, not behaviour, and "not supported"
  means not found in the text read that day.
- Coder A is the AI assistant that conducted the study, and it coded with searches of the whole text. Coder B saw only
  the stored windows. The agreement figures measure that difference as well as the codebook.
- The stewards are from each repository's own governance files and from 001's sources. `AGENTS.md`'s repository has
  no governance file; its steward is from 001 (S1, S5).
- The 27 agents are question 001's sample, with the limits stated there.

## Found later

On 23 December 2026 a new search found formats that the list above doesn't have. The numbers above are left as they were.

- **[Agent Context Interchange Protocol](https://www.ietf.org/archive/id/draft-agarwal-acip-00.html)** (ACIP), an Internet-Draft by one author, 12 October 2026. A YAML file with three classes of rules: *directive* and *preference* are texts for the model, and *constraint* is enforced by the program around it. It says that a text isn't enforcement. Its first list of controls has two, to deny an operation and to ask for approval. This is the closest that we know to the two halves of [study 024](../024-one-form-for-every-file/). It has no word for hooks, tools, settings of the model or conditions on the past, and gives no proof that two halves are enough.
- **[Autonomous Agent Interchange Format](https://www.ietf.org/archive/id/draft-schemacommons-aaif-00.html)**, an Internet-Draft of June 2026: a whole agent in JSON, with an optional binary form (CBOR) that has to mean the same.
- **[Bouncer](https://bouncer-md.github.io/bouncer-md/SPEC.html)** 0.7: guardrails in a Markdown file. It excludes instructions on purpose.
- **[Agent Control Specification](https://github.com/microsoft/agent-governance-toolkit/blob/main/policy-engine/spec/SPECIFICATION.md)** in Microsoft's governance toolkit: a program that decides at named points of the loop. Verdicts only, and no guidance.
- **[agent-rules](https://docs.rs/crate/agent-rules/0.1.0/source/SPEC.md)** 0.1.0: recommended sections for instruction files.
