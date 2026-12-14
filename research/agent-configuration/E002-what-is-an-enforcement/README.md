# E002. What is an enforcement, precisely?

*Answered 14 December 2026. Formal model: [formal/](formal/). Sources: [sources.md](sources.md).*

## The question

[E001](../E001-what-kinds-of-enforcement/) found which enforcement this research pursues: a mechanism on the path
between the model's proposed action and its effect, which sees the action, can stop or change it, and decides exactly,
so that a rule holds on every run whatever the model generates. E002 makes that formal:

- what such a mechanism observes;
- when it acts;
- what it can do to an action;
- what it guarantees.

E001 also set a condition on the answer (section 4.4): a mechanism can be bypassed, switched off by the agent it
constrains, or wrong. The definition has to state these conditions, not assume them.

The research started from three definitions in the founder's note *Rule Once* (unpublished, 2026):

> Hook - a lifecycle event of the agent harness, able to run scripts, prompts, or even agents till the next event.
>
> Rule - a memory .md file which loads into context and primes the session to direct into the prompted direction
> (probabilistic).
>
> Enforcement - an infrastructure procedure which enforces a rule to execute (can be done in a form of a hook or more
> complicated OS deterministic infrastructure).

The third uses the word it defines. E002 gives a definition that does not, and places the other two inside it.

## 1. The definition

### 1.1 Terms

| Term | Meaning |
|---|---|
| action | one thing the agent does that can have an effect: a tool call, a system call, a merge |
| run | the actions that took effect, in order |
| model | whatever proposes the actions. Nothing is assumed about it: it may propose anything |
| rule | a property of runs: which runs are allowed |
| point | a place on the path between a proposed action and its effect |
| mechanism | what stands at one point. It has four parts, below |

A **mechanism** at a point has four parts:

1. **What it sees**: an observation of the run so far and of the proposed action. A rule on tool names sees a name. A
   sandbox sees the file a system call opens. A gate on a pull request sees the diff.
2. **What it controls**: the actions whose effect waits for its response. An action it does not control takes effect
   whatever it says. Two kinds of action are outside its control: one that bypasses the point, and an event it cannot
   stop, such as a person ending the session.
3. **What it can do** to an action it controls:

   | Response | Effect |
   |---|---|
   | allow | the action takes effect |
   | suppress | it does not, and the run goes on |
   | edit | another action takes effect in its place |
   | insert | other actions take effect first |
   | halt | the run ends before the action |
   | ask | a person decides between allow and suppress |

   These are the responses of Schneider's execution monitor (halt) and of Ligatti, Bauer and Walker's edit automata
   (suppress, insert, edit), with the person's approval added.
4. **How it decides**: a function from what it sees to a response.

### 1.2 The definition

> A mechanism **enforces** a rule when, for every sequence of actions the model may propose, the run that takes effect
> satisfies the rule. It does so **exactly** when, in addition, a proposal that keeps the rule takes effect unchanged.
>
> An **enforcement** of a rule is a mechanism that enforces it, together with three conditions that make the model of
> it true of the real system:
>
> 1. **Mediation.** Every action that could break the rule is one it controls: none bypasses its point.
> 2. **Integrity.** No action it lets through changes its rule, its code or its records.
> 3. **Exactness.** It computes its decision from what it sees without error. A statistical part may only tighten it.

*For every sequence the model may propose* is what the working definition's "whatever the model generates" means. A model that adapts to the
mechanism's responses still produces some sequence in each run, so a guarantee for every sequence covers it.

### 1.3 The founder's three terms, and E001's six questions, in these terms

| Term | In this definition |
|---|---|
| rule (*Rule Once*: "probabilistic") | Two things share the name. The **text** of a rule is given to the model: a proposal it may follow. The **property** of runs is what an enforcement makes hold. Section 2.1 proves that the text alone guarantees no property that a run can break |
| hook (*Rule Once*: "a lifecycle event") | A **point** at which a mechanism can be attached. What a mechanism there sees and controls depends on the event. Before a tool call, it sees the call and controls it. After a tool call, it sees what already happened and controls none of it. At the end of a turn, it sees the end and controls it |
| enforcement (*Rule Once*: "a hook or more complicated OS deterministic infrastructure") | A mechanism with the three conditions. A hook and the operating system are two **points**, the tool call and the process ([007](../007-the-foundation/)). They differ in what they see and what they control, not in what an enforcement is |

| E001's question (section 4.2) | Its place in the definition |
|---|---|
| Where does it act? | its point |
| When, relative to the effect? | before it: an action it controls waits for its response |
| What can it do? | its responses |
| What does it see? | its observation |
| What does it control? | its controlled actions; mediation |
| How sure is its guarantee? | exactness and integrity |

## 2. What the model proves

[`Enforcement.lean`](formal/Enforcement.lean) states the definition in Lean 4. It proves eighteen theorems on Lean's
standard axioms: twelve results and six lemmas. Seven mutants of its premises were each rejected (see
[formal/](formal/)). The results, grouped by what they say:

### 2.1 Text alone

**`text_alone_guarantees_only_tautologies`.** With no mechanism, a rule is guaranteed exactly when no run can break it.
A rule written only for the model to read, however well it is written and however often it is read, guarantees
nothing that a run could break. This is *Rule Once*'s "probabilistic", made exact.

### 2.2 What a mechanism needs, and what it then can do

- **`safety_by_suppression`.** A mechanism that sees the whole run and the proposed action, controls every action and
  can suppress enforces every rule that the empty run satisfies. It changes nothing in a proposal that satisfies the
  rule at every step.
- **`safety_exact`.** For a *safety* rule, the guard enforces the rule exactly: it leaves every run the rule allows
  unchanged. A safety rule is one that a run satisfies only if each of its prefixes does: *nothing bad happens*, in
  Alpern and Schneider's terms. This is Schneider's characterization in this model.
- **`uncontrolled_action_breaks`.** An action the mechanism does not control breaks every rule that it can break on
  its own. This is mediation: no mechanism enforces a rule against an action that bypasses it.
- **`same_look_no_exact_gate`.** Suppose a mechanism can only let actions through or stop them. If an action that
  keeps the rule and one that breaks it look the same to it, the mechanism cannot both enforce the rule and leave the
  good action alone. This is question 006's theorem on tool names, `same_look_no_exact_rule`, proved here for every
  rule and every observation.
- **`edit_escapes_the_look`.** A mechanism that edits is not bound by what it sees. If it rewrites every action into
  one that keeps the rule, it is exact although both actions look the same to it. Question 007's reference code does
  this: it cannot tell what a shell command will open, so it rewrites every command to run inside a sandbox. The
  decision moves to a point that sees the file.

### 2.3 Rules that something must happen

- **`must_happen_unenforceable`.** No mechanism on the action path can enforce that something happens. A mechanism
  acts on what the model proposes, and a model that proposes nothing leaves the thing undone.
- **`anchored_to_a_controlled_event`.** Tie the rule to an event the mechanism controls, and it becomes enforceable.
  *Run the tests before every commit* is a safety rule about the commit. So is *write the summary before the session
  ends*, if the end is an event the mechanism controls. Suppressing the event until the thing has happened enforces
  it, exactly.
- **`anchored_to_an_uncontrolled_event`.** Tie it to an event the mechanism does not control, and it cannot be
  enforced. A person closing the window, a budget running out or a crash ends the session without asking.

So *the agent must always do X* is enforceable only as *X before E*, for some event E that a mechanism controls.

### 2.4 Where a statistical part can sit

- **`advisor_may_only_tighten`.** A mechanism that enforces a rule step by step keeps its guarantee when an advisor is
  added that may only tighten its responses: suppress or halt what it lets through, never let through what it stops.
  The advisor can be a model, a classifier or anything else, and it can be right or wrong.
- **`advisor_that_may_loosen`.** If the advisor may also let through what the mechanism stops, one advisor (an advisor
  that allows everything) leaves only what text alone guarantees, whatever the mechanism under it.

This is the principle E001 found in Progent, where "the agent's effective action space can only shrink without
approval". In this model it is a theorem: a model's judgment can be inside an enforcement only on the side that
tightens.

### 2.5 Integrity

**`reconfigurable_guarantees_nothing_after`.** Suppose the mechanism lets through an action that reconfigures it to
let everything through. Then it guarantees only what holds of every run after that action. The 007 reference code had
this flaw: a shell command could rewrite the settings that installed its hook (007, section 3).

## 3. What agents' mechanisms can do today

The responses of section 1.1 are not hypothetical. The two agents question 007 compiled for document them. The quotes
are from their documentation as read by question 004's M8 on 14 December 2026.

| Response | Claude Code (V1) | Codex (V2) |
|---|---|---|
| suppress | With `"deny"`, Claude Code "cancels the tool call and feeds `permissionDecisionReason` back to Claude" | "To deny a supported tool call, return this hook-specific shape", with `"permissionDecision": "deny"` |
| ask | "`"ask"` prompts the user to confirm" | its approval policies (`approval_policy`) |
| edit | `updatedInput`, "to rewrite a tool's input" | "For MCP and other local function tools, `updatedInput` is the replacement arguments object" |
| halt | `"continue": false`: "Claude ends its turn after the hook runs. It doesn't block a `PreToolUse` tool call" | "If any matching `Stop` hook returns `continue: false`, that takes precedence over continuation decisions" |
| suppress the end | On a `Stop` hook, "`"block"` prevents Claude from stopping" | `Stop` hooks decide whether the turn continues, as quoted above |
| insert | none for the agent's own actions: hooks "can't trigger `/` commands or tool calls" | none found in its documentation |

Read against section 2:

- **Halt is not the halt of the theory.** Claude Code's `continue: false` ends the turn after the hook runs. It does
  not stop the proposed action, which still takes effect unless the hook also denies it. A mechanism that means to
  stop an action must suppress it.
- **Suppressing the end is the anchor of section 2.3.** A `Stop` hook that blocks enforces *X before the turn ends*,
  in every turn that ends by Claude stopping. Claude Code's documentation adds a way to prompt the work: "To give Claude
  one more instruction before it stops, such as running the tests, return the instruction in the `additionalContext`
  field." The block is the enforcement. The instruction is text, which guarantees nothing (section 2.1). A turn ended
  by a person or a crash is outside both (`anchored_to_an_uncontrolled_event`).
- **No agent's hooks insert actions into the agent's run.** A hook is itself a program, so it can act in the world.
  Claude Code's are "user-defined shell commands, HTTP endpoints, MCP tool calls, LLM prompts, or subagents". Those
  actions are the mechanism's own, outside the agent's run.
- **The statistical part sits where section 2.4 says it can.** Claude Code's auto mode decides with a classifier.
  Its documentation lists "allow, ask, and deny rules that apply before the classifier runs". The deny rules' guarantee
  therefore holds whatever the classifier decides. What the classifier replaces is a person's approval: within what
  the rules leave open, "a person approved" is no longer guaranteed.
- **Mediation fails where an action can bypass the point.** On Claude Code's review of pull requests, "A pull request
  can merge without human review if the **Claude Approvals** check is optional in GitHub". An optional check controls
  no merge (`uncontrolled_action_breaks`).

## 4. Answer

### 4.1 What an answer must do

It must define enforcement without the word "enforce". It must name the parts that tell one enforcement from another,
and state the conditions under which the guarantee holds, so that nothing is assumed. It must also say which rules the
definition admits and which it cannot reach.

### 4.2 Answer: an enforcement is a mechanism at a point that makes every run satisfy a rule, under three conditions

An enforcement of a rule is a mechanism, at a point between the model's proposed actions and their effects, that:

- sees an observation of the run and of each proposed action;
- controls some actions, whose effect waits for it;
- can allow, suppress, edit, insert, halt or ask;
- decides by a function of what it sees.

It is an enforcement when every run that takes effect satisfies the rule, whatever the model proposes, and three
conditions hold:

1. **Mediation**: every action that could break the rule passes through its point.
2. **Integrity**: no action it lets through changes it.
3. **Exactness**: its decision is computed without error, and any statistical part may only tighten it.

From this definition, a rule can be enforced at a point only if:

- every action that can break it is controlled there;
- its breach is visible there, or the action can be rewritten into one whose effect is decided at a later point that
  sees it;
- it is a safety rule, or is anchored to an event controlled there.

The text of a rule is not an enforcement of it, and guarantees nothing a run can break.

### 4.3 What is proved, and what is argued

**Proved in Lean, for every rule, mechanism and model:**

- text alone guarantees only tautologies;
- suppression enforces every rule that the empty run satisfies, exactly for safety rules;
- an uncontrolled action breaks what it can;
- a gate cannot be exact where good and bad look the same, while an edit can;
- nothing that must happen can be enforced unless it is anchored to a controlled event;
- an advisor keeps the guarantee only if it may only tighten;
- a mechanism the agent can reconfigure guarantees nothing after it is reconfigured.

**Argued, not proved:**

- that the six responses are all the responses there are;
- that a real agent's points behave as the model says. For Claude Code and Codex, section 3 rests on their
  documentation, and question 007's M12 tested their tool-call and process points on one host.

### 4.4 Strongest evidence against

- **One mechanism, one point.** The model has a single point. Two points in series are 007's
  `two_boundaries_suffice`, but a general account of several mechanisms at several points, each seeing and
  controlling different actions, is not proved here.
- **Actions are atomic.** In the model an action takes effect all at once, after the response. A tool call whose
  effect begins before the check finishes, or a streamed output, is an action the mechanism does not control, and the
  model treats it only that way.
- **Runs are finite, and the end is an action.** Rules about infinite behaviour, about time (a deadline), or about
  probabilities (a rate of failures) are not stated. A rate is how a trained model or a classifier is measured. In
  this model such a part has a place (section 2.4), but its guarantee is not one of runs.
- **"Ask" is not modelled.** A person who decides is treated as allow or suppress. If no person can answer, or if a
  person answers wrongly, the guarantee rests on that person, not on the mechanism.
- **Integrity is proved only in one direction.** The theorem shows what is lost when a mechanism can be reconfigured.
  It does not show that any real mechanism cannot be. That is a property of a deployment, and 007's review found a
  breach in this programme's own reference code.
- **The text is about the rule as written.** An exact enforcement makes the written rule hold. Whether the written
  rule is what its author intended is outside it, as E001 said.

### 4.5 What would change this answer

- A mechanism that makes every run satisfy a rule but is not described by a point, an observation, a set of controlled
  actions and a response. For example, a design that makes the breaking action impossible to express at all: a tool
  set with no tool that can break the rule. This research would count that as a mechanism at the point where tools
  are defined, but a stronger example could show it does not fit.
- A response that is not allow, suppress, edit, insert, halt or ask.
- A way to make something happen without anchoring it to a controlled event. For example, a harness that does the
  thing itself whenever a run ends, however it ends, which would be insertion at an end the harness always controls.

## 5. What this means for the next questions

- **E003 (all the use cases)** has a coding scheme from section 4.2. For each rule people write for agents, ask:
  - which point could see its breach;
  - which actions there could break it;
  - whether it is a safety rule, or must be anchored, and to what.
- **E004 (which rules, by which mechanism)** has its three conditions, controlled, visible or rewritable, safety or
  anchored. A rule that meets none at any point can only be followed, measured and detected.
- **E005 (one set of principles)** starts from section 2.4: every statistical part is an advisor that may only
  tighten, or it is outside the guarantee.

## Limitations

- The definition and the model are this study's. The responses come from the security literature read in E001, and
  the theorems restate its central results (Schneider, Ligatti et al.) for this model, not their full generality.
- Section 3 quotes two agents' documentation. It does not code the 27 agents of questions 001 to 006, which E004 will
  do for the responses each agent offers.
- *Rule Once* is an unpublished note. Its definitions are quoted as its starting point, not as a citable result.
