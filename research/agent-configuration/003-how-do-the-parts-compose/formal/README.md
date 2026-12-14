# Formal model of question 003

[`Composition.lean`](Composition.lean) states the rules by which agents combine items of one kind, as section 2 of the
[question's README](../README.md) quotes them, and proves ten theorems about them in Lean 4 with
[Mathlib](https://github.com/leanprover-community/mathlib4)'s finite sets (`Finset`, `sup`, `inf`, `filter`) and lists.

## What is defined

- **Items that apply to one action** form a finite set `R`; where a rule depends on order, they form a list `L`.
- **A decision** is one of allow < ask < deny (`Fin 3`), Claude Code's three rule lists (V1).
- **Strictest-wins** (`denyWins`): the strictest decision among the rules in `R` that match the action, or the default
  if it is stricter. This is the rule 12 agents document (README 2.3).
- **First-match** (`firstMatch`): the decision of the first rule in `L` that matches the action, or the default. Amp and
  Oh My Pi document it; OpenCode and Kilo Code document its mirror, the last match (README 2.3).
- **Any-block** (`anyBlocks`): an action is blocked if some hook in `H` blocks it. Five agents document it (README 2.5).
- **Confinement** (`confined`): the paths every sandbox rule in `S` allows, an intersection. **Hidden content**
  (`hidden`): the paths any ignore file in `F` hides, a union. Neither was measured in M7 (README 1).
- **Merged lists** (`merged`): the deny patterns of every scope, together. **Replaced lists** (`replaced`): the list of
  the highest-ranked scope that sets one, scopes listed from highest to lowest (README 2.4).

## What is proved

| Theorem | Statement |
|---|---|
| `denyWins_monotone` | If R ⊆ R′, the strictest-wins decision over R′ is at least as strict as over R. |
| `deny_holds` | If a deny rule in R matches the action and R ⊆ R′, the decision over R′ is deny. |
| `denyWins_order_free` | Two lists with the same members, in any order, give the same strictest-wins decision. |
| `firstMatch_can_loosen` | There are rules and an action for which first-match decides deny, and one rule added in front makes it allow. |
| `firstMatch_order_matters` | There are rules and an action for which first-match decides differently in two orders of the same rules. |
| `block_holds` | If a hook in H blocks the action and H ⊆ H′, the action is blocked under H′. |
| `confined_shrinks` | If S ⊆ S′, the paths confined by S′ are a subset of those confined by S. |
| `hidden_grows` | If F ⊆ F′, the paths hidden by F are a subset of those hidden by F′. |
| `merged_keeps` | If S ⊆ S′, the merged deny patterns of S are a subset of those of S′. |
| `replaced_can_drop` | There are scopes and lists for which a deny pattern in the list is dropped when a higher scope sets its own list. |

The six theorems on joins hold for every set of items, at any scope and in any position. The four on order and
replacement are existence statements: one counterexample is all a claim that something can happen needs, and Lean
checks the example given. Together they state section 3.2's answer: under a join, an added item can only make the
outcome stricter; under an order or a rank, it can make it less strict. The proofs are a few lines each; the
definitions carry the content.

## What Lean does not check

Lean checks that each theorem follows from the definitions. The definitions are premises: that each one is the rule an
agent documents is a reading of the agent's text (the quotes in README section 2 and in
[`../data/composition-coded-20261214.tsv`](../data/composition-coded-20261214.tsv)), and that the agent does what it
documents is not measured at all. Outside the model are text for the model, which the model combines (question 001's
`guidance_not_determined_by_items` covers its order); settings, whose highest scope wins (001's `managed_setting_wins`);
hooks that do more than decide; rules that mix two laws, such as a strictest-wins rule with exceptions; and Gemini CLI's
priorities, a rank its rule writers set, which behaves like first-match over rules sorted by priority.

## Checking it yourself

On Linux x86_64, with question 001's installer:

```sh
bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" && export PATH="$bin:$PATH"   # Lean 4.36.0, checked against the release's SHA-256
lake exe cache get Mathlib.Data.Finset.Lattice.Fold Mathlib.Data.Set.Lattice.Indexed Mathlib.Order.Fin.Basic
lake build                                                # checks every theorem
python3 -I check.py                                       # axioms, and the mutants below
```

`lake` fetches Mathlib and its dependencies from GitHub at the commits pinned in `lake-manifest.json` (Mathlib's tag
`v4.36.0`, commit fc4f59e, the same as question 001). Given the three modules the model imports, `lake exe cache get`
downloads only the compiled files they need, from Mathlib's own cache.

`check.py` uses question 001's checker. It prints the axioms each theorem rests on: only `propext`, `Classical.choice`
and `Quot.sound`, Lean's standard ones, and no `sorry`. It then changes one rule at a time to its opposite and confirms
that Lean rejects the theorem named for it:

| Mutant | Rejected |
|---|---|
| the least strict rule decides | `denyWins_monotone`, `deny_holds` |
| a hook blocks only if every hook blocks | `block_holds` |
| confinements add up | `confined_shrinks` |
| the last matching rule decides | `firstMatch_can_loosen` |
| a lower scope's list is kept | `replaced_can_drop` |

A mutant that still checked would show a theorem that does not depend on the rule it is said to be about. Run on 14
December 2026, all five were rejected where expected.
