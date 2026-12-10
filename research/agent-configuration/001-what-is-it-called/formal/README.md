# Formal model of question 001

[`AgentConfiguration.lean`](AgentConfiguration.lean) states what an agent's configuration is, as section 1 of the
[question's README](../README.md) describes it, and proves ten theorems about it in Lean 4. It uses Lean's core library
only (no Mathlib), so the whole proof is this one file of about 250 lines.

## What is defined

- **Item**: one thing a harness reads, with a kind, a scope, a key and a value. Each kind is mainly consumed by one of
  P5's four harness parts: context (guidance), tools, control (controls) or loop, as in the table in README 1.2. A
  skill's `allowed-tools` field, "tools that are pre-approved to run" (S2), is a kind of its own, a control.
- **Configuration**: the items a harness reads, in the order it reads them (a list); as a set, its members.
- **Portable components of a plugin**: the "exactly two component types: skills and MCP servers" that Agent Plugins
  1.0 defines (S4, S7), skills with the fields of Agent Skills. A package may also carry client-specific files, such as
  a client's `hooks/hooks.json` (S4 §8); those are not portable, and section 4 of the file covers them.
- **Coverage**: which kinds AGENTS.md, Agent Skills, MCP and Agent Plugins define, as in the paper's Table 5.
- **Prompt**: the guidance items' texts in reading order, which the harness concatenates (V1, V2).
- **Resolution**: a setting's value is the one at the highest scope that sets it (V1), for any precedence order.

## What is proved

| Theorem | In words |
|---|---|
| `portable_plugin_controls` | The only control a plugin's portable components can carry is a skill's `allowed-tools`. |
| `config_not_within_plugin` | A configuration that holds any other control (a setting, a permission rule, a sandbox rule, a hook) is never contained in those components. |
| `installed_plugin_proper_subset` | Installed into such a configuration C, such a plugin P is a proper subset: P ⊆ C ∪ P and C ∪ P ⊄ P. |
| `plugins_never_cover` | No family of such plugins, of any size, covers such a configuration. |
| `standards_define_no_stable_control` | No stable part of AGENTS.md, Agent Skills, MCP or Agent Plugins defines a control. |
| `only_control_is_allowed_tools` | Any control one of them defines is Agent Skills' experimental `allowed-tools`. |
| `guidance_depends_on_order` | Since guidance is read in order, the same set of instruction files can give the model two different inputs. |
| `settings_independent_of_order` | With one setting per scope and key, every reading order resolves every setting alike. |
| `managed_setting_wins` | In an order that puts managed first, the only managed setting for a key is the result, whatever else is read. |
| `plugins_cannot_override_managed` | Nothing a plugin installs at plugin scope, client-specific settings included, changes that managed setting, in any reading order. |

`find?_perm_of_unique` is a lemma for the order theorem. Most theorems follow in a few steps from the definitions,
some by checking a finite table; that is the point of stating them: the conclusions are exactly as strong as the
quoted premises, and no stronger. `settings_independent_of_order` is the one that needs an induction.

Section 5 of the file is a worked example on V1's own `spinnerTipsEnabled` case: a managed value, a user's value, two
conflicting instruction files, and a plugin with a skill, its `allowed-tools`, an MCP server, a client-specific hook
and a client-specific setting. Lean shows that the premises can all be met, that the managed value wins in two reading
orders, and that each hypothesis is needed: without managed first the user's value wins, and with two settings at one
scope and key the reading order decides.

## What Lean does not check

Lean checks that each theorem follows from the definitions. The definitions themselves are premises taken from the
sources: which harness part mainly consumes each kind (V1–V3, P5), what each standard defines (S1–S4, S7) and how
settings are resolved (V1). That an item a plugin installs has the plugin scope, not the managed one, is a premise too.
Outside the model are lists that merge across scopes, such as `permissions.allow`; hooks, which run from every scope;
the few security-sensitive keys for which V1 honours a stricter lower value over a managed one; flags such as
`--model`, which can change a managed key for one session; and environment variables, which V1 decides per pair. The
measured counts in the README, for example that 26 of the 27 agents name a settings file (so that their configurations
hold a control other than `allowed-tools`), are measurements, not theorems.

## Checking it yourself

On Linux x86_64:

```sh
export PATH="$(sh install-lean.sh):$PATH"   # Lean 4.36.0, checked against the release's SHA-256
lake build                                  # checks every theorem and example
python3 -I check.py                         # axioms, and the mutants below
```

`check.py` prints the axioms each theorem rests on: only `propext`, `Classical.choice` and `Quot.sound`, Lean's
standard ones, and no `sorry`. It then changes one premise at a time and confirms that Lean rejects the declaration
that depends on it: plugins that carry hooks, an Agent Plugins that defines hooks, a stable `allowed-tools`, skills as
controls, the lowest scope winning, settings that may tie, guidance sorted instead of read in order, and the plugin
scope placed above managed. A mutant that still checked, or failed elsewhere, would show a premise the theorems do not
depend on as claimed.
