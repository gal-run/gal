# Formal model of question 001

[`AgentConfiguration.lean`](AgentConfiguration.lean) states what an agent's configuration is, as section 1 of the
[question's README](../README.md) describes it, in the language of sets, and proves eleven theorems about it in Lean 4
with [Mathlib](https://github.com/leanprover-community/mathlib4)'s `Set`: membership, `⊆`, `⊂`, `∩`, `∪`, `\`, `⋃`
and singletons.

## What is defined

- **Items**: an item is one thing a harness reads, with a kind, a scope, a key and a value. Each kind is mainly
  consumed by one of P5's four harness parts: context (guidance), tools, control (controls) or loop, as in the table in
  README 1.2. A skill's `allowed-tools` field, "tools that are pre-approved to run" (S2), is a kind of its own.
- **Controls** = {i | i's kind is consumed by T4}: settings, permission rules, sandbox rules, hooks and
  `allowed-tools`. **OtherControls** = Controls \ {i | i is an `allowed-tools` field}.
- **Portable** = {i | i is a skill, an `allowed-tools` field or an MCP server}: the "exactly two component types:
  skills and MCP servers" of Agent Plugins 1.0 (S4, S7), skills with the fields of Agent Skills. A package may also
  carry client-specific files, such as a client's `hooks/hooks.json` (S4 §8); those are not in Portable, and section 4
  of the file covers everything a plugin installs.
- **Standards**: for each of AGENTS.md, Agent Skills, MCP and Agent Plugins, the set of kinds it defines as stable and
  the set it defines as experimental, as in the paper's Table 5.
- **A configuration as read** is a list: the items in the order the harness reads them. Its **items** are the set of
  its members. The **prompt** is the guidance items' texts in reading order, which the harness concatenates (V1, V2). A
  setting's value is the one at the highest scope that sets it (V1), for any precedence order of scopes.

## What is proved

| Theorem | Statement |
|---|---|
| `portable_controls` | Portable ∩ Controls ⊆ {i \| i is an `allowed-tools` field} |
| `portable_disjoint_other_controls` | Portable ∩ OtherControls = ∅ |
| `config_not_within_plugin` | If P ⊆ Portable and C ∩ OtherControls ≠ ∅, then C ⊄ P. |
| `installed_plugin_proper_subset` | If P ⊆ Portable and C ∩ OtherControls ≠ ∅, then P ⊂ C ∪ P. |
| `plugins_never_cover` | If every Pⱼ ⊆ Portable and C ∩ OtherControls ≠ ∅, then C ⊄ ⋃ⱼ Pⱼ, for a family of any size. |
| `standards_define_no_stable_control` | (⋃ₛ stable kinds of s) ∩ control kinds = ∅ |
| `only_control_is_allowed_tools` | (⋃ₛ kinds s defines) ∩ control kinds = {`allowed-tools`} |
| `guidance_not_determined_by_items` | The same set of items, read in two orders, can give the model two different prompts: the reading order is an input of its own. |
| `settings_determined_by_items` | If two configurations hold the same set of items, with at most one setting per scope and key, every setting resolves alike. |
| `managed_setting_wins` | If the managed settings for a key are exactly {i}, the key's value is i's, in any order of scopes that puts managed first. |
| `plugins_cannot_override_managed` | If moreover a configuration's items are C ∪ X with X ⊆ {j \| j has plugin scope}, client-specific settings included, the value is still i's, in any reading order. |

So a configuration's set of items determines every setting (given one per scope and key) but not the model's input: the
guidance half needs the reading order as well, and harnesses fix that order in different ways (V1, V2, S1). That the
prompt depends on order is a premise taken from V1 and V2; the theorem makes its consequence explicit.
`find?_eq_of_same_members` is a lemma for `settings_determined_by_items`, the one theorem that needs a real argument.
The others follow in a few steps from the definitions, some by checking a finite table; that is the point of stating
them: the conclusions are exactly as strong as the quoted premises, and no stronger.

Section 5 of the file is a worked example on V1's own `spinnerTipsEnabled` case: a managed value, a user's value, two
conflicting instruction files, and a plugin with a skill, its `allowed-tools`, an MCP server, a client-specific hook
and a client-specific setting. Lean shows that the premises can be met, that the managed value wins in two reading
orders, and that two hypotheses are needed: without managed first the user's value wins, and with two settings at one
scope and key the reading order decides.

## What Lean does not check

Lean checks that each theorem follows from the definitions. The definitions themselves are premises taken from the
sources: which harness part mainly consumes each kind (V1–V3, P5), what each standard defines (S1–S4, S7) and how
settings are resolved (V1). That an item a plugin installs has the plugin scope, not the managed one, is a premise too.
Outside the model are lists that merge across scopes, such as `permissions.allow`; hooks, which run from every scope;
the few security-sensitive keys for which V1 honours a stricter lower value over a managed one; flags such as `--model`,
which can change a managed key for one session; and environment variables, which V1 decides per pair. The measured
counts in the README, for example that 26 of the 27 agents name a settings file (so that their configurations can hold a
control other than `allowed-tools`), are measurements, not theorems.

## Checking it yourself

On Linux x86_64:

```sh
bin="$(sh install-lean.sh)" && export PATH="$bin:$PATH"   # Lean 4.36.0, checked against the release's SHA-256
lake exe cache get Mathlib.Data.Set.Lattice.Indexed       # Mathlib v4.36.0, and the 469 compiled files it needs
lake build                                                # checks every theorem and example
python3 -I check.py                                       # axioms, and the mutants below
```

`lake` fetches Mathlib and its dependencies from GitHub at the commits pinned in `lake-manifest.json` (Mathlib's tag
`v4.36.0`, commit fc4f59e). Given the one module the model imports, `lake exe cache get` downloads only the compiled
files that module needs, from Mathlib's own cache; without it, `lake build` compiles them from source, which takes
longer. A plain `lake update` or `lake exe cache get` downloads all of Mathlib's compiled files instead, about 5 GB.

`check.py` prints the axioms each theorem rests on: only `propext`, `Classical.choice` and `Quot.sound`, Lean's standard
ones, and no `sorry`. It then changes one premise at a time and confirms that Lean rejects the declaration that depends
on it: plugins that carry hooks, an Agent Plugins that defines hooks, a stable `allowed-tools`, an Agent Skills without
`allowed-tools`, skills as controls, the lowest scope winning, settings that may tie, guidance sorted instead of read in
order, and the plugin scope placed above managed. A mutant that still checked, or failed elsewhere, would show a premise
the theorems do not depend on as claimed. A rejection shows that the proof no longer goes through; for each of these
nine mutants the changed statement is also false, and Lean keeps a theorem it rejected as an unproved assumption, so
theorems that use it are not listed again.
