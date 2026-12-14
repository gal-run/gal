# Formal model of question 004

[`Portability.lean`](Portability.lean) states when an item of configuration, moved unchanged from one agent to another,
keeps what it guaranteed, and proves four theorems about it in Lean 4 with
[Mathlib](https://github.com/leanprover-community/mathlib4)'s finite sets (`Finset`, `sup`).

## What is defined

- **Items that apply to one action** form a finite set `R`.
- **A decision** is one of allow < ask < deny (`Fin 3`), Claude Code's three rule lists (V1), as in question 003.
- **A law of composition** is a map from `R` to a decision: what the agent decides when exactly those items apply.
  Question 003 measured which law each agent documents.
- **A guarantee** (`guarantees law R d`): every configuration that contains `R` decides `d` or stricter, whatever else
  the user, the project, a plugin or an administrator adds.
- **Strictest-wins** (`denyWins`): the strictest decision among the items in `R`, or the default if it is stricter;
  the law 12 agents document for allow and deny rules (003, section 2.3).
- **A law of rank** (`byRank`) on two items: the item at the higher scope allows, the item at the lower scope denies,
  and the higher one present decides, as where a higher scope's value or list replaces a lower one's (003, section
  2.2).

## What is proved

| Theorem | Statement |
|---|---|
| `outcomes_guaranteed_iff_monotone` | Every decision of a law is a guarantee if and only if the law is monotone: R ⊆ R′ implies law R ≤ law R′. |
| `port_keeps` | If the target's law is monotone and decides at least d on R, then it guarantees d on R. |
| `denyWins_monotone` | Strictest-wins is monotone, for every assignment of decisions to items and every default. |
| `port_can_lose` | The same deny item is guaranteed under strictest-wins, decides deny alone under the law of rank, and is not guaranteed there: adding the higher scope's allow turns the decision to allow. |

The first three hold for every law, item set and decision; the fourth is an existence statement, and one example is all
it needs. Together they state section 3.3 of the [question's README](../README.md): porting copies an item; whether its
guarantee comes with it depends only on whether the law of the agent it lands in is monotone.

## What Lean does not check

Lean checks that each theorem follows from the definitions. That an agent reads an item written for another is a
reading of its documentation (the quotes in
[`../data/portability-coded-20261214.tsv`](../data/portability-coded-20261214.tsv)); which law an agent applies is
question 003's reading; and that the agent does what it documents is not measured at all. Outside the model are text
for the model, whose effect depends on the model reading it (question 001's `guidance_not_determined_by_items`), and
the vocabulary in which a harness describes an action: a deny item about `Bash` decides nothing in an agent whose shell
tool has another name. The model assumes the ported item matches the same actions in both agents.

## Checking it yourself

On Linux x86_64, with question 001's installer:

```sh
bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" && export PATH="$bin:$PATH"   # Lean 4.36.0, checked against the release's SHA-256
lake exe cache get Mathlib.Data.Finset.Lattice.Fold Mathlib.Order.Fin.Basic Mathlib.Order.Monotone.Basic
lake build                                                # checks every theorem
python3 -I check.py                                       # axioms, and the mutants below
```

`lake` fetches Mathlib and its dependencies from GitHub at the commits pinned in `lake-manifest.json` (Mathlib's tag
`v4.36.0`, the same as questions 001 and 003). Given the three modules the model imports, `lake exe cache get`
downloads only the compiled files they need, from Mathlib's own cache.

`check.py` uses question 001's checker. It prints the axioms each theorem rests on: only `propext`, `Classical.choice`
and `Quot.sound`, Lean's standard ones, and no `sorry`. It then changes one premise at a time to its opposite and
confirms that Lean rejects the theorem named for it:

| Mutant | Rejected |
|---|---|
| a guarantee bounds the decision from above | `port_keeps`, and with it `outcomes_guaranteed_iff_monotone` and `port_can_lose` |
| the least strict rule decides | `denyWins_monotone`, `port_can_lose` |
| the lower scope decides | `port_can_lose` |

A mutant that still checked would show a theorem that does not depend on the premise it is said to be about. Run on 14
December 2026, all three were rejected where expected.
