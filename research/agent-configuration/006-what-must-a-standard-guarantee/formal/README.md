# Formal model of question 006

[`Guarantee.lean`](Guarantee.lean) states what a harness must do for a control to keep its guarantee, and what a rule
must observe to decide exactly on an effect. It proves eleven theorems in Lean 4 with
[Mathlib](https://github.com/leanprover-community/mathlib4)'s finite sets.

## What is defined

- **An action** is what the agent does: a tool call or a shell command. **An effect** is what an action does to the
  world: a file read or written, a host reached, a program run. An action can have several effects. `effect a e` says
  that action `a` has effect `e`.
- **A decision** is one of allow < ask < deny (`Fin 3`), as in questions 003 and 004.
- **A harness** has the four parts of question 004's section 4:
  - `consulted`: the events, meaning whether it asks its controls before an action;
  - `applies`: the vocabulary, meaning whether a rule applies to an action;
  - `enforce`: the decision protocol, meaning what it does with the decision its controls return;
  - `law`: the law, meaning how the decisions of the rules that apply combine.
- **The outcome** of an action in a configuration (a finite set of rules). Where the harness asks its controls, the
  outcome is the enforced combination of the rules that apply. Where it does not ask, the action proceeds.
- **A guarantee** (`Guarantees H R X d`) holds when the rules `R` decide `d` or stricter on every action that has an
  effect in `X`. It must hold in every configuration that contains `R`, whatever the user, the project, a plugin or an
  administrator adds (question 004's definition, stated on effects instead of on rules).
- **The four requirements**:
  - `Mediates`: the harness asks before every action that has an effect in `X`;
  - `Covers`: some rule of `R` applies to every such action;
  - `Carries`: a decision of `d` or stricter is carried out as `d` or stricter;
  - a monotone `law`, as in question 004.
- **Observation**:
  - `ObservesOnly`: rules see only an observation of an action, such as a tool's name or a command's text;
  - `Precise`: the rules apply to no action outside the guarantee's scope;
  - `Determines`: an observation determines the scope when two actions that look the same both reach `X` or neither
    does.

## What is proved

| Theorem | Statement |
|---|---|
| `four_suffice` | Mediation, coverage, a protocol that carries the decision and a monotone law, with rules that each decide d, give the guarantee. |
| `guarantee_needs_mediation` | A guarantee stricter than allow holds only where the harness asks its controls before every action in scope. |
| `without_mediation`, `without_coverage`, `without_protocol`, `without_monotone_law` | For each requirement, a harness that meets the other three, with rules that decide deny, in which the guarantee fails. None of the four follows from the other three. |
| `oneRule_monotone` | The law used in the first three examples is monotone. |
| `sound_precise_needs_determination` | Rules that see only an observation can cover the scope and apply to nothing outside it only if the observation determines the scope. |
| `same_look_no_exact_rule` | Where two actions look the same and only one has the effect, no rule set is both sound and precise. |
| `sound_overreaches` | A sound rule set then also applies to the action without the effect. |
| `determination_suffices` | Where the observation determines the scope, a rule that sees only the observation is sound and precise. |

`four_suffice`, `guarantee_needs_mediation`, the last four theorems and `oneRule_monotone` hold for every harness,
rule set, effect set and decision. The four `without_` theorems are existence statements, and one example each is
all they need: a harness with one action, one effect and one rule (two for the law of rank).

Read together:

- **Sections 1 and 2.** The four requirements of question 004 are jointly sufficient for a control's guarantee, and
  mutually independent. Mediation is also necessary.
- **Section 3.** It explains why coverage is hard. A shell tool's name is the same whether the command writes the
  protected file or lists a directory, and a script's text is the same whatever file it opens. A rule that sees only
  names or text therefore either misses the effect or applies to actions that do not have it. Only an observation that
  determines the effect, such as the file an operating system is asked to open, escapes this.

## What Lean does not check

Lean checks that each theorem follows from the definitions. It does not check:

- that a real harness asks, matches, carries out and combines as its documentation says;
- which agents' rules reach shell commands, or which agents have an operating-system boundary (measurement M11, a
  reading of documentation);
- that a sandbox observes exactly the effects it claims to.

The model has one decision point per action. A harness that asks at the tool call and a sandbox that asks at the
system call are two harnesses in the model, each with its own actions. What the model says about them is what each
one observes.

## Checking it yourself

On Linux x86_64, with question 001's installer:

```sh
bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" && export PATH="$bin:$PATH"   # Lean 4.36.0, checked against the release's SHA-256
lake exe cache get Mathlib.Data.Finset.Lattice.Fold Mathlib.Order.Fin.Basic Mathlib.Order.Monotone.Basic
lake build                                                # checks every theorem
python3 -I check.py                                       # axioms, and the mutants below
```

`lake` fetches Mathlib at the commit pinned in `lake-manifest.json` (Mathlib's tag `v4.36.0`, as in questions 001, 003
and 004). `check.py` uses question 001's checker. It prints the axioms each theorem rests on: only `propext`,
`Classical.choice` and `Quot.sound`, Lean's standard ones, and no `sorry`. It then changes one premise at a time to
its opposite and confirms that Lean rejects the theorem named for it:

| Mutant | Rejected |
|---|---|
| an action the controls are not asked about is denied | `without_mediation`, `guarantee_needs_mediation` |
| a guarantee bounds the decision from above | `four_suffice`, and with it `guarantee_needs_mediation` and the four `without_` theorems |
| the protocol may carry out a looser decision | `four_suffice`, and the examples that use the identity protocol |
| the law may loosen as rules are added | `four_suffice` |
| rules see more than the observation | `sound_precise_needs_determination`, `sound_overreaches`, `determination_suffices` |
| precise rules may apply outside the scope | `sound_precise_needs_determination`, `determination_suffices` |

A mutant that still checked would show a theorem that does not depend on the premise it is said to be about. Run on 14
December 2026, all six were rejected where expected.
