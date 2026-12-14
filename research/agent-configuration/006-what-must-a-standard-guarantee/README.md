# 006. Is a standard for the whole stack needed, and what must it guarantee?

*Answered 14 December 2026. Formal model: [formal/](formal/). Sources: [sources.md](sources.md). Raw data: [data/](data/).*

## The question

The earlier questions gave this one its pieces:

- **003** found that a control keeps its guarantee, once others add their own items, only under a law that lets the
  stricter decision win.
- **004** proved it and named two more requirements a control needs in order to move with its effect: a shared
  vocabulary for actions and a decision protocol.
- **005** found eleven specifications that define some of these requirements, none adopted by the 27 agents. They
  agree on the law and name the actions differently.
- **002** found that a control holds only where it is consulted (its section 2.6).

This question asks two things. **Are these requirements each needed, and together enough?** And **what, then, must
a standard fix for a control written once to keep its guarantee in every agent, and does the whole stack (guidance as
well as controls) need one?**

## 1. What was done

**A formal model** ([`formal/Guarantee.lean`](formal/Guarantee.lean)), checked by Lean 4. It separates what an agent
does (an action: a tool call, a shell command) from what the action does to the world (an effect: a file read or
written, a host reached, a program run). A guarantee is stated on effects, for example "no file under `secrets/` is
read". A harness has the four parts that stand between a rule and an effect:

- the **events** at which it asks its controls;
- the **vocabulary** in which a rule says which actions it applies to;
- the **decision protocol** by which it carries out what the controls return;
- the **law** that combines the decisions of several rules.

Eleven theorems; six mutants, each rejected by the theorem it targets; only Lean's standard axioms.
[formal/README.md](formal/README.md) gives the definitions and how to check them.

**Measurement M11** reads no new text. It codes what was already read:

- **The 27 agents.** The documentation read by question 004's M8 on 14 December 2026 (07:03 to 07:13 UTC), on four
  dimensions:
  - whether a rule about a file or a host also applies when the same file or host is reached through a shell command;
  - whether an operating-system boundary (a sandbox, a container, a virtual machine) limits the files that shell
    commands and their child processes can read or write;
  - whether such a boundary, or a proxy, limits the hosts they can reach;
  - whether the documentation names an action that its rules or its sandbox do not cover.
- **The 17 specifications.** The text read by question 005's M10, on two dimensions:
  - what a rule (or a hook's input, or a permission request) names to say which actions it applies to: tools,
    effects or both;
  - whether the specification addresses one effect reached through several tools, or requires an operating-system
    boundary.

Coding followed the codebook [`scripts/codebook-mediation.md`](../scripts/codebook-mediation.md):

- **Coder A** is the AI assistant conducting the study. It searched each text whole and gave a verbatim quote of at
  most 25 words for every code.
- **Coder B** is Claude Sonnet 5.5, run blind by [`scripts/code_mediation.py`](../scripts/code_mediation.py) on up to
  six windows per row.
- **Agents (108 rows).** The coders agreed on 82.4% of codes (Cohen's kappa 0.758) and on 88.0% of documented or not
  (kappa 0.748).
- **Specifications (34 rows).** Coder B gave no valid code for agent-perms' two rows. On the 32 others they agreed on
  68.8% (kappa 0.498) and on 78.1% of documented or not (kappa 0.562). What a specification's rules name was the
  hardest call to make from windows; 7 of the 10 disagreements are on it.
- **Settlement.** Each of the 29 disagreements was settled by reading the text, 18 for coder A and 11 for coder B,
  with the reason in the coded file's note. `code_mediation.py check` confirms every quote is verbatim in the text read.

## 2. What the model proves

### 2.1 The four requirements are independent, and together they suffice

`four_suffice`: where the harness **mediates** (asks before every action that has the effect), the rules **cover**
the effect (some rule applies to every such action), the protocol **carries** the decision (a deny is carried out as a
deny) and the **law is monotone**, a control whose rules each decide deny keeps that guarantee. It holds whatever the
user, the project, a plugin or an administrator adds.

None of the four follows from the other three. For each one, there is a harness that meets the other three, with a
rule that denies, in which the guarantee fails:

| Missing | The example | What it is in an agent |
|---|---|---|
| mediation (`without_mediation`) | the rule applies and would deny, but the harness never asks it | a hook on an event the action does not pass through; a tool outside the sandbox |
| coverage (`without_coverage`) | the harness asks, but no rule applies to the action that has the effect | a deny on the read tool when the file is read by `cat` in the shell |
| a protocol that carries the decision (`without_protocol`) | the rule denies, and the harness proceeds | a decision returned as advice (005: ACP's permission requests "are advisory") |
| a monotone law (`without_monotone_law`) | an allow added at a higher scope replaces the deny | a law of rank (004, `port_can_lose`) |

Mediation is also necessary on its own terms (`guarantee_needs_mediation`). A guarantee stricter than allow holds only
where the harness asks before every action that has the effect.

### 2.2 A rule can be exact about an effect only if what it observes determines the effect

Coverage is where the effect meets the vocabulary, and section 3 of the model shows why it is hard.
`sound_precise_needs_determination` concerns a rule that sees only an observation of an action, such as a tool's name
or a command's text. Such a rule can be **sound** (it applies to every action with the effect) and **precise** (it
applies to nothing else) only if the observation **determines** the effect: two actions that look the same must both
have it or both lack it.

Tool names and command text do not determine effects:

- `Bash` (or `shell`, or `execute`) is the same name whether the command writes the protected file or lists a
  directory.
- `python run.py` is the same text whatever file the script opens.

So by `same_look_no_exact_rule`, no rule written in tool names or command text is both sound and precise for a file
or a host that the shell can reach. A sound one applies to harmless commands as well (`sound_overreaches`): the
guarantee costs the whole shell, or every command that might reach the file.

The converse, `determination_suffices`, says where exactness is possible. An observation that determines the effect
gives a rule that is sound and precise. In every agent studied, the one place where a file read, a file written or a
host reached is observed as such is where a process asks the operating system to open a path or connect to an
address. That is what an operating-system sandbox sees.

### 2.3 What is old here, and what is new

Mediation is the oldest of the four. Saltzer and Schroeder (1975) set *complete mediation* as a design principle:
every access to every object is checked. `guarantee_needs_mediation` states that principle for an agent's harness and
proves it: without it, no guarantee stricter than allow holds.

Schneider (2000) characterized what a monitor that watches a program's actions can enforce: safety properties of those
actions. In that setting the policy is written about the events the monitor sees. In an agent it is not. The guarantee
is about effects, while the harness sees tool calls. Section 2.2 is the condition under which the two meet: the
observation must determine the effect.

The other three requirements arise because several parties write one configuration:

- a vocabulary the rules and the harness share;
- a protocol between them;
- a law that combines what each party adds (questions 003 and 004).

As in E001, what is said here of the two works rests on their titles and standard results. E001 checked their records
against Crossref ([E001's sources](../E001-what-kinds-of-enforcement/sources.md)).

## 3. What the documentation shows

### 3.1 The agents: two boundaries, and what each leaves out

| Agent | File or host rules reach shell commands | OS sandbox, files | OS sandbox or proxy, network | Names what a boundary leaves out |
|---|---|---|---|---|
| Claude Code (V1) | some commands | available | available | yes |
| OpenAI Codex (V2) | some commands | default | default | yes |
| GitHub Copilot (V3) | – | available | available | yes |
| VS Code (V4) | – | available | available | yes |
| Gemini CLI (V5) | – | available | available | – |
| Kiro (V6) | some commands | available | available | yes |
| Devin Desktop (V7) | – | available | available | yes |
| Cline (V8) | – | – | – | yes |
| Amp (V9) | – | available | – | yes |
| Zed (V10) | – | available | available | yes |
| goose (V11) | – | – | – | – |
| OpenCode (V12) | some commands | – | – | yes |
| Factory (V13) | – | available | available | yes |
| Antigravity CLI (V14) | – | default | default | yes |
| Grok Build (V15) | – | available | available | yes |
| Muse Code (V16) | – | default | default | yes |
| DeepSeek Harness (V17) | – | available | – | – |
| Mistral Vibe (V18) | some commands | available | – | yes |
| Pi (V19) | – | available | available | yes |
| ZCode (V20) | – | – | – | yes |
| Kimi Code CLI (V21) | – | – | – | – |
| Qwen Code (V22) | some commands | available | available | yes |
| mini-swe-agent (V23) | – | available | – | – |
| Hermes Agent (V24) | – | available | available | yes |
| Kilo Code (V25) | – | available | available | yes |
| Oh My Pi (V26) | some commands | – | – | yes |
| OpenHands (V27) | – | default | – | yes |

"default": on unless turned off. "available": documented, but it must be turned on, or the documentation does not say
whether it is on. "–": not documented in the text read.

**Rules at the tool call.** In 7 of the 27 agents, a rule about a file or a host also reaches shell commands.

- **Two carry the rule to the process boundary.** Codex's "destination rules … apply to scripts, programs, and
  subprocesses spawned by commands" through its network proxy. Kiro's "`fs_read` and `fs_write` rules shape which
  paths those commands can see and write" through its sandbox.
- **Five recognize commands.** Claude Code, OpenCode, Mistral Vibe and Qwen Code read the command's text; Oh My Pi
  uses the folder a command runs in.
- **Four of those five say what recognition misses.** That is the model's theorem in the vendors' words:
  - Claude Code (V1): "The rule doesn't apply to a script that opens the file";
  - Mistral Vibe (V18): "When Vibe can't tell which files a command reads, for example with variables, recursive
    reads, or `sh -c`, the approval covers only that exact command";
  - Qwen Code (V22): "Unknown/safe commands (e.g. `git` ) are unaffected by file/network rules";
  - OpenCode (V12): "Some commands can’t be safely analyzed".

**Rules at the process.** 21 agents document an operating-system boundary for the files of shell commands, and 16 one
for the network. **Four have it on by default:** Codex, Muse Code and OpenHands, and Antigravity CLI, whose default
mode sandboxes terminal commands although another of its pages says sandboxing is disabled by default. In the other
17 it is available and must be turned on (Copilot: "Local sandboxing is turned off by default"), or its default is not
stated. Four agents document neither a rule that reaches the shell nor a sandbox: Cline, goose, ZCode and Kimi Code
CLI. ZCode mentions a sandbox (hooks "can run outside of the sandbox") but does not describe it in the text read.

**What each boundary leaves out.** 22 of the 27 name an action outside their rules or their sandbox. Each boundary
mediates one kind of action:

- **The sandbox leaves out what is not a child process.** Copilot: "Remote MCP servers are never sandboxed"; Muse
  Code: "MCP tools are not sandboxed"; Kiro: "The agent harness stays outside the sandbox"; VS Code: "It doesn't
  cover every agent tool".
- **The tool-call rules leave out what goes through the shell.** Claude Code: "A `WebFetch` deny rule for a domain
  does nothing about `curl` to that same domain, unless the sandbox is on".
- **Some boundaries leave out other channels.** Codex's proxy "does not filter web search, app or connector tool
  calls, MCP server connections, browser or Computer Use activity". Grok Build: "allowlisted shell, Fetch, and MCP
  calls run outside the sandbox". Hermes Agent: "Deny rules are a shell-command policy, not a complete shell
  interpreter or an OS capability sandbox".

No agent documents that a single boundary mediates every action. Read against section 2.1, a guarantee on a file or a
host holds only where every channel to it is covered: the tool calls by rules, the processes by the sandbox. By the
documentation alone, that is possible, with the defaults, only in the four agents whose sandbox is on by default,
and there only for what passes through those two boundaries.

### 3.2 The specifications: they name tools

| Key | Specification | What a rule names | Addresses one effect through several tools |
|---|---|---|---|
| C1 | `AGENTS.md` | – | – |
| C2 | Agent Skills | tools | – |
| C3 | Model Context Protocol | tools | – |
| C4 | Agent Plugins | both | – |
| C5 | Agent Client Protocol | both | – |
| C6 | Language Server Protocol | – | – |
| C7 | Development Containers | – | – |
| C8 | Agent Hooks Protocol | tools | – |
| C9 | AGENT-HOOKS-0.1 | – | yes |
| C10 | Agent Control Standard | tools | yes |
| C11 | AgentHook | both | yes |
| C12 | Open Agent Specification | tools | – |
| C13 | Standard Agent Specification | – | – |
| C14 | agent-perms | both | yes |
| C15 | Portable Memory | – | – |
| C16 | policy-mcp | effects | yes |
| C17 | Agent Identity Protocol | both | – |

Of the eleven specifications whose rules name anything:

- **Five name tools only.** Examples: Agent Skills' pre-approved tools, MCP's tool names and annotations, the tool
  call ACS sends its Guardian.
- **Five name a tool and its input.** A path, a resource or an argument pattern: Agent Plugins' `file.read` input,
  ACP's "File locations affected by this tool call", AgentHook's "Normalized action and resource fields", agent-perms'
  tool and pattern, AIP's argument patterns.
- **One names effects only.** policy-mcp: "Restricting network access to specific hosts, host patterns, or CIDR
  blocks". It is a policy for an MCP server's process, "the authoritative contract the runtime enforces".

The five that name an input still match on the tool first. A path pattern on `Read` says nothing about `cat`, and
section 2.2 applies to them.

Five specifications address the gap between a tool and its effect:

- **AGENT-HOOKS** "does not claim complete mediation".
- **ACS** says "primitives that bypass `toolCallRequest` are invisible to policy".
- **AgentHook** lets a runtime claim that it provides no "alternate tool execution path that skips an active
  admission-bound gate".
- **agent-perms** carries the agents' sandbox settings.
- **policy-mcp** is a sandbox policy.

Only policy-mcp states its rules in effects.

## 4. Is a standard needed, and what must it guarantee?

### 4.1 What an answer must do

It must say what a control needs in order to keep its guarantee, prove that each part is needed and that together they
are enough, and say which of them a standard has to fix for a guarantee written once to hold in another agent. It must
say whether guidance needs the same, and what evidence would show the answer wrong.

### 4.2 Answer: a standard is needed for guarantees to move between agents, and it must be a standard of effects

**What a control needs.** Four things, in whichever harness it runs, each independent of the others and together
enough (sections 2.1 and 2.2):

1. **Mediation.** Every way the agent can produce the effect passes a decision point. Today that means two
   boundaries, the tool call and the process, and every agent that documents both says what still escapes them
   (section 3.1).
2. **A vocabulary of effects.** The rule names the effect (a path, a host, a program), and the harness maps its own
   actions to effects soundly. A vocabulary of tool names cannot do this for anything the shell can reach (2.2), and
   ten of the eleven specifications whose rules name anything match on tools (3.2).
3. **A decision protocol that carries the decision.** A deny returned is a deny done, not advice.
4. **A monotone law.** The stricter decision wins. Every specification that states a law has this already (005).

**Is a standard needed?** Not for a guarantee inside one agent, where the rules, the sandbox and the law are one
design. Codex, for one, documents a sandbox on by default and carries its destination rules to every process a
command spawns. A standard is needed for a guarantee to be **written once and hold in every agent**. The rule must
name its effect in terms that every harness maps to its own actions. Without that shared vocabulary there is nothing for "the same guarantee" to mean in
the second agent. With tool names, there is a name that means different sets of actions in each (005, sections 2.3 and 3.2) and
that, by 2.2, cannot mean the effect exactly in any of them. Today's specifications standardize names. A control
written in any of them can move with its text and lose its effect, as 004 found for a blocking hook moved out of Claude Code.

**What it must guarantee.** For the controls, four things:

- that a rule's **effect** holds wherever the rule is installed;
- that every **channel** to that effect is mediated, or that the channels left out are declared;
- that a deny is **carried out**;
- that **deny wins**.

The first is the new requirement. The place where effects are observed exactly is where a process meets the operating
system: every rule on names or text is an approximation of what is decided there. A standard built on effects would
compile each rule into both boundaries: the harness's own rules at the tool call, and the sandbox's policy at the
process.

**The whole stack.** Guidance (instructions, skills, memory) acts through the model, and no harness can guarantee what
the model does with a text. A standard for guidance can guarantee **delivery**:

- which text reaches the model;
- when (its trigger, 002);
- for which paths (its scope, 002);
- in what order (001 proved that the reading order is an input of its own, `guidance_not_determined_by_items`).

So the whole stack does need one standard, but not one kind of guarantee. Guidance gets a guarantee of delivery;
controls get a guarantee of effect.

### 4.3 What is proved, and what is measured

**Proved, for every harness:**

- the four requirements suffice (`four_suffice`);
- mediation is necessary (`guarantee_needs_mediation`);
- a rule that sees only names or text cannot be both sound and precise wherever two actions look the same and differ
  in effect (`same_look_no_exact_rule`, `sound_overreaches`);
- an observation that determines the effect makes such a rule possible (`determination_suffices`).

**Proved by example:** no requirement follows from the other three (the four `without_` theorems).

**Measured, from documentation:**

- which agents carry rules to the shell, which have a sandbox and whether it is on, and what each leaves out (M11,
  27 agents);
- what the specifications' rules name (M11, 17 specifications).

### 4.4 Strongest evidence against

- **Effects have the same problem one level down.** A sandbox sees *open this path* and *connect to this host*. It
  does not see *send this key to that host*: a guarantee about where information goes is not determined by which
  file is opened or which host is reached. The theorem is relative to the effects a guarantee names. It moves
  exactness to the level that observes those effects, and some guarantees have no such level among the boundaries
  studied here.
- **Imprecision is often acceptable.** A rule on the whole shell is sound (`sound_overreaches` is the cost, not a
  failure), and approval prompts exist for the commands a rule cannot judge. For many uses, a sound rule on names plus
  a person reviewing the rest is enough, and that is how most of the 27 agents work today.
- **Documentation, not behaviour.** Whether a documented sandbox confines what it says it does, and whether a
  documented deny is carried out, is not measured. Antigravity CLI's documentation disagrees with itself on its
  sandbox's default.
- **One decision point per action.** The model treats the tool-call boundary and the process boundary as two
  harnesses. That a guarantee holds when every channel is covered by one of them is argued in section 3.1, not proved.
- **The coding of the specifications is moderate** (kappa 0.498 before settlement). What a rule names is the hardest
  call from windows of text.

### 4.5 What would change this answer

- An agent with no general-purpose channel (no shell, no code execution), whose tools each name their effect in their
  arguments. There, tool names and arguments would determine effects (`determination_suffices`), and a standard of
  tools would be exact. This was not measured here.
- A behavioural test showing that agents' documented sandboxes or shell-command rules do not do what they say, or do
  more.
- A specification of effects adopted by the agents, or one of the tool vocabularies extended with a declared mapping
  from each tool to its effects.

## 5. What this means for the next questions

- **Question 007 (the foundation)** has its specification. It needs:
  - an effect vocabulary (paths, hosts, programs);
  - the four requirements as conformance conditions;
  - a declared list of channels;
  - delivery guarantees for guidance (trigger, scope, order).

  The reference code compiles one rule into both boundaries. By 005, it should travel in an interface the agents
  already adopt (plugins, ACP, MCP), not as a twelfth stand-alone proposal.
- **Enforcement (E002, what an enforcement is, precisely).** E001's working definition says an enforcement decides
  "for what it sees and can stop". Section 2 makes "what it sees" exact. An enforcement is exact for an effect only
  where its observation determines the effect, and complete only where it mediates every channel. These are the
  observation and the timing that E002 has to define.
- **E004 (which rules can be enforced, by which mechanism)** gets its first division: rules on effects the process
  boundary observes (files, hosts, programs), and rules on effects no boundary here observes (where information goes,
  what text means).

## Limitations

- The model is checked; its application to the agents rests on their documentation, read once on 14 December 2026
  (M8's text), and on the coding of that text.
- M11 codes what the documentation states. "–" means not found in the text read that day, not absent from the
  product.
- Coder A is the AI assistant that conducted the study, and it coded with searches of the whole text. Coder B saw only
  the stored windows. The agreement figures measure that difference as well as the codebook.
- Cloud sessions (Amp's orbs, Mistral Vibe's web sessions) were counted as an available sandbox. They run the agent's
  commands on another machine, not in a sandbox on the user's.
- The guarantees studied are on effects of single actions. Guarantees on sequences of actions or on information flow
  are outside the model.
- The 27 agents and 17 specifications are those of questions 001 and 005, with the limits stated there.
