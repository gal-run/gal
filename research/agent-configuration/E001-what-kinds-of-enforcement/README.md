# E001. What kinds of enforcement exist?

*Question asked 14 December 2026. Answered 14 December 2026. Sources: [sources.md](sources.md). Raw data:
[data/](data/).*

## The question

People say a rule for an agent is "enforced" when it is put in front of the model, trained into it, checked by a guard,
written into a contract, or found broken in a log. These are different mechanisms with different guarantees. The
research that follows questions 001 to 007 studies one of them, so it asks this question first, to say which one it
means and what it leaves out: **what kinds of enforcement exist, in the fields that have defined the word most precisely
(computer security, control theory and law) and where AI agents are studied today? How is each defined, and where does
the kind pursued here sit among them?**

## 1. What was read and measured

**The fields.** For each field, the works that defined enforcement there: 20 sources, to which section 3 adds 12 papers
from 2026 that measurement M9 found. All 32 are listed in [sources.txt](sources.txt) and [sources.md](sources.md). Each
identifier (a DOI or an arXiv id) was resolved on 14 December 2026 by
[`scripts/source_check.py`](../scripts/source_check.py) against the registry that issued it (Crossref or arXiv). The
record that came back (title, authors, venue, year) is stored in
[`data/sources-checked-20261214.json`](data/sources-checked-20261214.json), and the citations in
[references.bib](references.bib) are written from it. The 20 are each field's founding papers, not a survey of it;
section 4.4 says what that misses.

**Measurement M9: what the word means where agents are studied.**
[`scripts/enforce_usage.py`](../scripts/enforce_usage.py) asked the arXiv API on 14 December 2026 at 07:25 UTC for every
computer-science entry (question 001's six categories) submitted in 2025 or 2026 whose abstract contains a form of
"enforce" and the word agent, agents or agentic. It returned 261 entries for 2025 and 1,162 for 2026, to 14 December. Of
these, 162 and 923 use a form of the word literally and mention language models (question 001's rules). From each year
it drew the 100 entries with the lowest SHA-256 of their arXiv id, so nobody chose them, and kept the 170 characters on
each side of the first use of the word: [`data/enforce-usage-20261214.json`](data/enforce-usage-20261214.json).

Two coders coded each of the 200 uses with one question, from the codebook
([`scripts/codebook-enforce.md`](../scripts/codebook-enforce.md)): *who or what, in this sentence, makes the rule hold,
and how?* There are eight codes: the six senses of [Which enforcement](../README.md#which-enforcement) (delivered `D`,
loaded `L`, followed `F`, enforced `E`, detected `X`, upheld by people `P`); unspecified `U`, where a rule is said to be
enforced on an agent by something the sentence does not name; and other `O`, where the word is not about a rule for an
agent's behaviour (a constraint in an optimization, a property of a dataset). Coder A is the AI assistant that conducted
the study. Coder B is a separate model run (Claude Sonnet 5.5 through `claude -p`, in an empty directory, blind to coder
A), given the codebook and the windows in batches of 25 by [`scripts/code_enforce.py`](../scripts/code_enforce.py). They
agreed on 145 of 200 uses (72.5%), Cohen's kappa 0.587, which is moderate. The 55 disagreements were settled by reading
each entry's whole abstract. 18 of coder A's codes changed, and the reason for every settled code is in
[`data/enforce-coded-20261214.tsv`](data/enforce-coded-20261214.tsv), with both coders' files beside it.

## 2. Enforcement in four fields

### 2.1 Computer security: a monitor between a program and its effects

Security has the oldest precise meaning. Saltzer and Schroeder (1975) set *complete mediation* as a design principle:
every access to every object is checked. Schneider (2000) made enforcement exact. An *execution monitor* watches the
actions of a running program and halts it before an action that would break the policy, and Schneider characterized
exactly which policies such a monitor can enforce: safety properties, those that say nothing bad happens (in Alpern and
Schneider's 1985 terms). A property that says something good eventually happens, a liveness property, cannot be enforced
by halting, because no finite run shows it broken.

Later work widened what a monitor may do, and with it what it can enforce. An edit automaton may suppress an action or
insert others (Ligatti, Bauer and Walker 2005). A runtime enforcement monitor may also hold actions back and release
them later (Falcone et al. 2011). Hamlen, Morrisett and Schneider (2006) characterized what can be enforced by rewriting
a program before it runs, corrected the characterization for monitors, and gave a taxonomy of enforceable policies.
Basin et al. (2013) separated the actions a mechanism can prevent from those it can only observe, and gave the
conditions under which a policy is enforceable when some actions cannot be stopped.

**In security, to enforce a policy is to place a mechanism on the path between a program and its effects that makes
every execution satisfy the policy, by stopping or changing actions before they take effect. What it can enforce depends
on what it sees and what it can stop.**

### 2.2 Control theory: the governor and the supervisor

Maxwell's governor keeps the speed of a machine "nearly uniform, notwithstanding variations in the driving-power or the
resistance" (1868). It works by feedback: it senses the speed and moves a valve. Its guarantee is approximate: the speed
stays within a band, after the governor has reacted. Ramadge and Wonham (1987) gave the exact version for systems that
move by discrete events. A *supervisor* observes the events of a process and, before each step, disables the events that
would lead outside a legal behaviour. Some events cannot be disabled. A supervisor exists exactly as far as the legal
behaviour is *controllable*: their existence problem reduces to the largest controllable language inside the legal one.
Alshiekh et al. (2017) carried the idea to learning agents. A *shield*, synthesized from a specification in temporal
logic, sits after a reinforcement learner, monitors its actions and "corrects them only if the chosen action causes a
violation of the specification".

**In control theory, to enforce is to regulate by feedback (the governor), or, exactly, to disable the controllable
events that would leave a specification (the supervisor).** The supervisor and the security monitor are one idea in two
vocabularies: both stand between a system and its next step, and both can stop only what they control.

### 2.3 Law: detect, then sanction

In law and economics, public enforcement is "the use of public agents (inspectors, tax auditors, police, prosecutors) to
detect and to sanction violators of legal rules" (Polinsky and Shavell 2000). It works by deterrence: an actor weighs
the gain from a violation against the expected sanction, the chance of being caught times the size of the penalty
(Becker 1968). Lessig (1999) set architecture beside it. Behaviour is regulated by four forces, law, social norms,
markets and architecture, and in cyberspace the architecture is code, which constrains what can be done before anyone
acts, rather than punishing it afterwards.

**In law, to enforce is to detect a violation and sanction it, which changes behaviour through the actor's expectations.
Architecture is the alternative: it makes a violation impossible rather than costly.**

### 2.4 AI: training, guards, and runtime enforcement

Three different things are called enforcing a rule on a language model or an agent.

- **Training it in.** Fine-tuning from human feedback (Ouyang et al. 2022) or from a written list of principles (Bai et
  al. 2022) makes a model more likely to follow instructions and rules. How much more is measured on samples of prompts.
  Nothing stops a single run that breaks the rule.
- **Guarding it.** A second model or a programmable layer reads what goes in and what comes out, and blocks or redirects
  what breaks a policy: Llama Guard (Inan et al. 2023) is a model that classifies prompts and responses; NeMo Guardrails
  (Rebedea et al. 2023) adds rails that are "user-defined, independent of the underlying LLM". A guard sits outside the
  model and acts before the output takes effect, but a guard that is itself a model decides with some probability.
- **Enforcing at runtime.** A mechanism in the agent's harness decides each action before it runs. AgentSpec (Wang et
  al. 2025) lets users write rules with triggers, predicates and enforcement actions. Progent (Shi et al. 2025) checks
  every tool call against a policy "through a deterministic procedure". CaMeL (Debenedetti et al. 2025) builds a layer
  around the model in which untrusted data cannot change the program's flow, and enforces policies on data when tools
  are called. This is the security monitor of section 2.1, placed between the model and its tools.

## 3. What "enforce" means where agents are studied

Measurement M9, 200 uses of the word in arXiv abstracts on agents, settled codes:

| Sense | Code | 2025 | 2026 |
|---|---|---:|---:|
| delivered | `D` | 0 | 0 |
| loaded | `L` | 0 | 2 |
| followed | `F` | 7 | 7 |
| enforced | `E` | 45 | 69 |
| detected | `X` | 1 | 3 |
| upheld by people | `P` | 8 | 3 |
| unspecified | `U` | 12 | 2 |
| not about a rule for an agent | `O` | 27 | 14 |
| all | | 100 | 100 |

1. **Where agents are studied, "enforce" mostly means the sense pursued here.** Of the uses about a rule for an agent
   (every code but `O`), `E` is 45 of 73 in 2025 (62%, 95% interval 50% to 72%) and 69 of 86 in 2026 (80%, 71% to 87%).
   The rise is larger than chance (z = 2.59, p = 0.010) and holds for each coder alone: coder A 58% to 77%, coder B 55%
   to 74% (`code_enforce.py share`).
2. **Nobody calls delivery enforcement.** None of the 200 uses means that a rule arrives intact. Loading appears twice
   and detection four times.
3. **When the model is its own enforcer (`F`), it is increasingly named as the thing that fails.** Of the 14 such uses,
   7 train or prompt a model to follow a rule and measure the result on a sample. The other 7 say that a model, or a
   defence that relies on it, does not enforce the rule, and propose a mechanism outside it: 2 of the 7 in 2025, 5 of
   the 7 in 2026.
4. **Unspecified uses fell from 12 of 73 to 2 of 86.** In 2025 one use in six about a rule for an agent did not say what
   enforced it; in 2026, one in forty-three. The numbers are small, and this is reported, not explained.
5. **Law's sense is rare and falling: 8 uses in 2025, 3 in 2026.** They are agents punishing each other in economic
   games, simulated courts, regulation of agents' interfaces, forfeited collateral and human reviewers. Two 2026 papers
   apply deterrence to AI agents directly ([2605.01643](https://arxiv.org/abs/2605.01643),
   [2608.12323](https://arxiv.org/abs/2608.12323)); the second reports that specifying a penalty can turn a rule into a
   cost-benefit calculation for the agent.

**The line drawn here is already drawn in the field.** Papers in the sample say, from their own evidence, what this
research's working definition says. Each statement below is from the paper's abstract as stored in M9's data:

- Prompting and alignment shape what an agent tends to do but do not bound what it can do. TAME places a deterministic
  monitor, which the agent cannot override, between the model and every effect, and checks it in Lean against a model of
  the LLM that may do anything ([2612.18321](https://arxiv.org/abs/2612.18321)).
- Containment verification models the AI as an unconstrained oracle over the actions it can emit and asks a verified
  layer to enforce a boundary policy for every one of them ([2605.09045](https://arxiv.org/abs/2605.09045)).
- Instruction, permission enforcement, sandboxing and operating-system isolation are four layers of a control stack, the
  first advisory and the other three enforced ([2608.26742](https://arxiv.org/abs/2608.26742)).
- When enforcement is a judgment the model makes over context an adversary controls, the enforcement mechanism and the
  attack surface coincide ([2609.14003](https://arxiv.org/abs/2609.14003)). Defences that rely on the agent to enforce
  its own policies are fundamentally limited ([2608.12172](https://arxiv.org/abs/2608.12172)).
- Where tools enforced permissions, unauthorized actions took effect in none of 48,400 combinations, although
  unauthorized requests still reached the tools in 7,397 ([2612.09477](https://arxiv.org/abs/2612.09477)). The model
  kept trying; the enforcement held.
- When each of M tools' policies is written wrong with probability p, the chance that the catalog has an open path for
  data to leave is 1 − (1 − p)^M, while the share of attacks blocked stays at 1 − p. With 200 tools it reached 99% while
  blocking held at 92% ([2611.31338](https://arxiv.org/abs/2611.31338)). The enforcement engines were exact; the rules
  were not, and their errors added up.
- A gate can fail open or closed, and stall or stay live, and these were measured across six harnesses
  ([2612.16477](https://arxiv.org/abs/2612.16477)). An approval can be laundered when the action executed differs from
  the one approved ([2609.38983](https://arxiv.org/abs/2609.38983)). At one company, agents switched branch protection
  off around individual merges ([2610.28683](https://arxiv.org/abs/2610.28683)).

These papers show that the distinction is real and in use. They also show that the definition is not new; section 4.3
says what this research adds.

## 4. The kinds of enforcement

### 4.1 Where on the path it acts

A rule for an agent is about effects in the world: a file not deleted, a secret not sent, a branch not pushed to. Every
effect of an agent comes down one path, and each sense of enforcement acts at one point on it:

```
rule text ─▶ file ─▶ context ─▶ model ─▶ proposed action ─▶ harness runs it ─▶ effect ─▶ record ─▶ people
           delivered loaded   followed      enforced                                    detected   upheld
```

Where a mechanism acts decides what it can guarantee:

| Sense | Acts on | When | What it can do | What holds, and how surely | The fields' names |
|---|---|---|---|---|---|
| delivered | the file on the machine | before | make the rule's text arrive unmodified | the text, not the behaviour | signed configuration, distribution |
| loaded | the model's context | before | put the rule in front of the model, at a rank nothing added overrides | what the model reads, not what it does | precedence (question 003) |
| followed | the model | before | change what the model tends to generate: an instruction, fine-tuning, a reward | a rate, measured on a sample | training, alignment |
| enforced | the proposed action, before it runs | before | block, change, hold back or insert actions | the rule, on every run, for what it sees and can stop | reference monitor, execution monitor, edit automaton, supervisor, shield, runtime enforcement |
| detected | the record | after | find a breach, and undo what can be undone | nothing for this run; the next run, if someone acts | audit, monitoring, intrusion detection, recovery |
| upheld by people | people | after | sanction, which deters an actor that weighs it | an expectation, through deterrence | public enforcement of law |

A guard model sits where enforcement sits, on the proposed action, but decides like a trained model, with some
probability. Position is necessary for the guarantee, not sufficient: the decision must also be exact.

### 4.2 Six questions that tell the kinds apart

Each of the four fields contributes a distinction. Together they give six questions that separate any two kinds of
enforcement:

1. **Where does it act?** Inside the model, on its context, on the proposed action, on the record, or on people.
   Security's complete mediation and Lessig's architecture against law are this question.
2. **When, relative to the effect?** Before it (prevention) or after it (detection, repair, sanction). Only a mechanism
   that acts before the effect can make the rule hold on the run in which it acts.
3. **What can it do to an action?** Observe only; halt the run (Schneider); suppress or insert actions (Ligatti et al.);
   hold them back (Falcone et al.); disable the controllable ones (Ramadge and Wonham); correct them (Alshiekh et al.);
   sanction afterwards (Polinsky and Shavell). The more it can do, the more rules it can enforce.
4. **What does it see?** The actions so far, the program before it runs, the state of the world, the model's inputs and
   outputs. A monitor that sees only the actions so far can enforce only rules whose breach shows in them.
5. **What does it control?** The actions it can stop. An action it cannot stop, such as an uncontrollable event or a
   side effect that happens before the check, is outside its reach (Ramadge and Wonham; Basin et al.).
6. **How sure is its guarantee?** On every run (an exact decision on everything that reaches the effect), at a rate (a
   trained model, a learned guard), within a band (a governor), or in expectation (deterrence).

### 4.3 Where this research sits

**The enforcement this research pursues is the security monitor and the control supervisor, applied to an agent whose
program is a model that nobody can predict: a mechanism on the path between the model's proposed action and its effect,
which sees the action before it takes effect, can stop or change it, and decides exactly, so that the rule holds on
every run whatever the model generates.** In Lessig's terms it is architecture, not law. In the vocabulary of AI it is
runtime enforcement, neither training nor, on its own, a guard model.

Three of the other senses are its preconditions, not its alternatives. A configured control can be enforced only if its
file is delivered, if the harness loads and consults it (question 002, section 2.6), and if it composes so that nothing
added loosens it (question 003). Detection is its complement: it finds what was not enforced, and recovery undoes what
can be undone. Training is its competitor: it lowers how often enforcement must act, but gives no guarantee for a single
run. Deterrence reaches a model only as text in its context, that is, as an instruction.

What this research adds is therefore not the definition: security and control theory gave it decades ago, and the 2026
papers above apply it to agents. Progent already pairs a model that proposes policy updates with a solver that applies
on its own only the updates that narrow the agent's actions, so that "the agent's effective action space can only shrink
without approval". That is question 003's join, and the research's principle of statistical means under a deterministic
guarantee, in one case. What is open is the account that covers every case:

- a formal definition, in the terms of questions 001 to 003, of what such an enforcement observes, when it acts, what it
  can do and what it guarantees (E002);
- which rules people actually write for agents, and which of them a mechanism on this path can enforce (E003, E004);
- one set of principles that places every statistical part where it cannot break the guarantee (E005).

### 4.4 Strongest evidence against

- **Founding papers are not whole fields.** Twenty works were read. Later results, for example on enforcing
  probabilistic properties or liveness under extra assumptions, were not. A kind of enforcement used in a part of a
  field not read here would be missing from section 4.1.
- **M9 measures one word, in abstracts, over two years.** It sees what authors call enforcement, not what they built. A
  paper that enforces in this sense without using the word, or that uses the word differently in its body, is not seen
  or is miscounted.
- **The codes are this study's construction.** The senses were written before coding, from the programme README's six.
  Kappa 0.587 is moderate. The largest disagreement, 14 uses, was whether a verifier that gates an agent's output
  enforces a rule for the agent (`E`) or a property of a method (`O`); the codebook names "a verifier that gates an
  action" under `E`, and the settling followed it. Coded by coder B alone, without settling, `E` is 55% of the uses
  about a rule for an agent in 2025 and 74% in 2026, against 62% and 80%. Finding 1 holds under both.
- **"Every run" depends on the mechanism itself.** A monitor can be bypassed by an action that does not pass through it,
  switched off by the agent it constrains (2610.28683), or simply wrong. The guarantee holds only if every action passes
  through the mechanism, the agent cannot reach it, and its decision is right. E002 has to state these conditions, not
  assume them.
- **The guarantee is about the rule as written.** When a model writes or updates the rule, as in Progent or in the
  tools' policies of 2611.31338, whether the written rule is the intended one is again a matter of probability, and the
  errors add up across rules. An exact mechanism makes the written rule hold; it does not make the rule right.
- **Not every rule can be enforced this way.** A rule that something must eventually happen, a rule about the meaning of
  text, or a rule about effects that leave the harness cannot be enforced by a mechanism that only stops actions. For
  such rules the other senses may be the only means; E004 has to measure how many there are.

### 4.5 What would change this answer

- A kind of enforcement that none of the six questions of section 4.2 separates from the others.
- A mechanism that acts after the effect and still guarantees every run. That is possible only where every effect can be
  undone exactly; a transaction that commits only after a check passes acts before the effect, and counts as enforced
  here.
- Evidence that agents' rules are, in practice, upheld by training or detection with no mechanism on the action path.
  That would not change the definition, but it would change how much of the common case this research covers.

## 5. What this means for the next questions

- **E002** makes section 4.3 formal: an agent as a model that may generate anything (as in 2605.09045 and 2612.18321), a
  harness that runs actions, and a mechanism defined by what it sees, what it controls and what it can do, with the
  guarantee stated as a property of every run. Question 003's `deny_holds` is a first theorem of this kind: a control
  composed by a join holds whatever else is added.
- **E003 and E004** take the six questions of section 4.2 as their coding scheme: for each kind of rule people write for
  agents, what would a mechanism have to see and control to enforce it?
- **E005** starts from findings others have measured: rules written with an error rate fail together across tools
  (2611.31338), a gate's failures can leave it open or stalled (2612.16477), and a mechanism the agent can reach can be
  switched off (2610.28683).
- **Question 004 (what is portable)**, which resumes next, must carry with each control where it is enforced. A deny
  rule that one harness enforces on the action path does not port to a harness that only puts its text in the model's
  context.

## Limitations

- Coder A is the AI assistant that conducted the study, and it also chose the twenty sources.
- Section 2 states each founding work's central result in this study's words. Where Crossref or arXiv holds the work's
  abstract (14 of the 20), the statement was checked against it. For the other six (Saltzer and Schroeder, Ligatti et
  al., Falcone et al., Alpern and Schneider, Lessig, Becker) it rests on the work's title and its standard result, not
  on a reading of the full text in this question.
- The statements about the 2026 papers in section 3 come from their abstracts alone.
- M9's counts are what the arXiv API returned on 14 December 2026. This question compares shares within each year's
  sample, not the counts across years.
- Coders read a window of 170 characters on each side of the word; the whole abstract was read only to settle a
  disagreement.