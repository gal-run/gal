# Formal model of question E005

[`Principles.lean`](Principles.lean) builds on question E002's model ([`Enforcement.lean`](../../E002-what-is-an-enforcement/formal/Enforcement.lean))
and proves eleven theorems in Lean 4 and Mathlib: seven results and four lemmas.

## What is defined

- **`answer M run a`**: what a mechanism answers on a proposed action. It is its response where it controls the
  action, and `allow` where it does not, since an action it does not control takes effect whatever it says.
- **`stack M₁ M₂`**: two mechanisms together. The action goes through only if both let it, and a refusal by either
  wins. It is E002's `tighten`, with the second mechanism in the advisor's place. It is defined for any two mechanisms,
  whatever each controls, so it covers mechanisms at different points of one agent.
- **`editThenGate E G`**: a mechanism that may rewrite the action, followed by a gate that judges the action as
  rewritten.

## What is proved

| Theorem | Statement |
|---|---|
| `stack_keeps`, `stack_enforces` | Two gates, each keeping its own rule, keep and enforce both rules when stacked. |
| `unvetted_edit_breaks_the_stack` | A mechanism that rewrites every action enforces "no `true`", and a gate enforces "no `false`". Stacked, they do not enforce both: the gate judges the action before the rewrite. |
| `edit_then_gate_keeps` | If the gate judges what the rewrite produced, and the rewriting mechanism inserts nothing, both rules hold. |
| `allowing_advisor_is_the_mechanism` | With an advisor that lets everything through, every step is the mechanism's own. |
| `advisor_adds_no_guarantee` | So such a mechanism enforces exactly the rules the mechanism alone enforces. |
| `guarantee_is_the_deterministic_part` | A rule enforced whatever the advisor decides is enforced without it. |

`step_allow`, `step_edit`, `gate_answer` and `exec_congr` are the lemmas the proofs use.

With E002's `advisor_may_only_tighten`, the last three fix the guarantee of a mechanism with a model in it: it is the
guarantee of its deterministic part, never less and no more.

## Checking it yourself

```sh
bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" && export PATH="$bin:$PATH"
lake build          # fetches Mathlib v4.36.0 and builds question E002's model first
python3 -I check.py # axioms, and six mutants
```

`check.py` reuses question 001's check. Every theorem rests only on Lean's standard axioms (`propext`, and
`Quot.sound` for four). Each of six mutants turns one premise around, and Lean rejects the theorem that depends on it:

| Mutant | Breaks |
|---|---|
| only the first mechanism in the stack judges | `stack_keeps` |
| the first stacked mechanism may edit | `stack_keeps`, `stack_enforces` |
| the rewriting mechanism does not rewrite | `unvetted_edit_breaks_the_stack` |
| the gate judges the action as proposed, not as rewritten | `edit_then_gate_keeps` |
| the rewriting mechanism may insert | `edit_then_gate_keeps` |
| the advisor refuses everything | `allowing_advisor_is_the_mechanism`, `advisor_adds_no_guarantee` |
