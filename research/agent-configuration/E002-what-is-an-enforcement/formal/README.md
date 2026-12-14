# Formal model of question E002

[`Enforcement.lean`](Enforcement.lean) states what an enforcement is and proves eighteen theorems in Lean 4 and
Mathlib: twelve results and six lemmas. It does not import the earlier questions' models. It is self-contained, so the
definition can be read on its own.

## What is defined

- **A run** is the list of actions that took effect, oldest first. **A rule** is a property of runs.
- **A mechanism** (`Mechanism Act Obs`) has three fields:
  - `see`: what it observes of the run so far and of a proposed action;
  - `controls`: which actions wait for its response;
  - `decide`: its response to an observation.
- **The responses** (`Response`):
  - `allow`;
  - `suppress`;
  - `edit b`, which puts `b` in the action's place;
  - `insert bs`, which puts `bs` first;
  - `halt`.
- **`step`** carries one proposed action through the mechanism. An action it does not control takes effect as
  proposed. **`exec`** carries a whole sequence of proposals.
- **`Enforces M R`**: for every sequence of proposals, the run that takes effect satisfies `R`. Quantifying over every
  sequence is how the model says that nothing is assumed about the model.
- **`Transparent M R`**: a proposal whose every prefix satisfies `R` takes effect unchanged.
- **`Keeps M R`**: every step the mechanism lets happen keeps `R`.
- **`Safety R`**: a run satisfies `R` only if each of its prefixes does.
- **`guard R`**: the mechanism that sees the whole run, controls every action and suppresses an action that would
  break `R`.
- **`Before b e`**: `b` takes effect before every `e`.
- **`Gate M`**: `M` only allows, suppresses or halts.
- **`withAdvisor`** and **`withLooseAdvisor`**: a second component that may only tighten, or may also loosen.

## What is proved

| Theorem | Statement |
|---|---|
| `text_alone_guarantees_only_tautologies` | With no mechanism, a rule is guaranteed exactly when no run breaks it. |
| `safety_by_suppression` | The guard enforces every rule that the empty run satisfies, and is transparent. |
| `safety_exact` | For a safety rule, the guard enforces it and leaves every run the rule allows unchanged. |
| `uncontrolled_action_breaks` | An action the mechanism does not control breaks every rule it can break on its own. |
| `must_happen_unenforceable` | No mechanism enforces that an action takes effect. |
| `anchored_to_a_controlled_event` | "`b` before every `e`" is enforced, transparently, by suppressing `e`. |
| `anchored_to_an_uncontrolled_event` | It cannot be enforced if `e` is not controlled. |
| `same_look_no_exact_gate` | A gate cannot be both enforcing and transparent where a good and a bad action look the same. |
| `edit_escapes_the_look` | A mechanism that edits can be, in the same situation. |
| `advisor_may_only_tighten` | A mechanism that keeps a rule step by step still enforces it with any advisor that may only tighten. |
| `advisor_that_may_loosen` | With an advisor that may loosen, one advisor leaves only what text alone guarantees. |
| `reconfigurable_guarantees_nothing_after` | A mechanism that lets through an action that opens it guarantees only what every run after that action satisfies. |

The six lemmas carry the proofs:

- `exec_keeps` and `keeps_enforces`: a mechanism that keeps a rule at every step enforces it;
- `exec_of_open`: under a mechanism that lets everything through, the proposals are the run;
- `guard_keeps` and `exec_guard_transparent`: the guard keeps the rule, and is transparent;
- `step_withAdvisor`: with a tightening advisor, a step keeps the run, ends it, or does what the mechanism alone does.

## What Lean does not check

- That the six kinds of response are all there are.
- That a real agent's points see, control and respond as a `Mechanism` does. Section 3 of [the answer](../README.md)
  quotes two agents' documentation, and question 007's M12 measured two points on two agents.
- That actions are atomic. In the model an action takes effect at once, after the response.

## Checking it yourself

On Linux x86_64, with question 001's installer:

```sh
bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" && export PATH="$bin:$PATH"   # Lean 4.36.0, checked against the release's SHA-256
lake exe cache get Mathlib.Data.List.Basic
lake build                                                # checks every theorem
python3 -I check.py                                       # axioms, and the mutants below
```

`check.py` uses question 001's checker. It prints the axioms each theorem rests on: only `propext` and `Quot.sound`,
two of Lean's three standard ones, and no `sorry`. It then changes one premise at a time to its opposite and confirms
that Lean rejects the declaration named for it:

| Mutant | Rejected |
|---|---|
| text alone stops actions | `text_alone_guarantees_only_tautologies` |
| a suppressed action takes effect anyway | `guard_keeps` (and `same_look_no_exact_gate`, `step_withAdvisor`) |
| an action the mechanism does not control is stopped | `uncontrolled_action_breaks` |
| the model must propose something | `must_happen_unenforceable` (and four more) |
| a gate may also edit | `same_look_no_exact_gate` |
| the advisor may loosen | `step_withAdvisor` |
| a loosening advisor's allow does not override | `advisor_that_may_loosen` |

Run on 14 December 2026, all seven were rejected where expected.
