# Formal model of question 001

[`AgentConfiguration.lean`](AgentConfiguration.lean) states what an agent's configuration is, as section 1 of the
[question's README](../README.md) describes it, and proves ten theorems about it in Lean 4. It uses Lean's core library
only (no Mathlib), so the whole proof is this one file of about 220 lines.

## What is defined

- **Item**: one thing a harness reads, with a kind, a scope, a key and a value. A kind belongs to one of P5's four
  harness parts: context (guidance), tools, control (controls) or loop, as in the README's table in 1.2.
- **Configuration**: the items a harness reads, in the order it reads them (a list); as a set, its members.
- **Agent Plugins 1.0 package**: items whose kinds are only skills and MCP servers, the standard's "exactly two
  component types" (S7).
- **Coverage**: which kinds AGENTS.md, Agent Skills, MCP and Agent Plugins define; Agent Skills' `allowed-tools` is a
  permission, marked experimental as the specification marks it (S2).
- **Prompt**: the guidance items' texts in reading order, as the harness concatenates them (V1, V2).
- **Resolution**: a setting's value is the one at the highest scope that sets it (V1), for any precedence order.

## What is proved

| Theorem | In words |
|---|---|
| `plugin_has_no_control` | An Agent Plugins 1.0 package contains no control. |
| `config_not_within_plugin` | A configuration that holds a control is never contained in a plugin. |
| `installed_plugin_proper_subset` | After installing a plugin P into a configuration C that holds a control, P ⊆ C ∪ P and C ∪ P ⊄ P. |
| `plugins_never_cover` | No family of plugins, of any size, covers a configuration that holds a control. |
| `standards_define_no_stable_control` | No stable part of AGENTS.md, Agent Skills, MCP or Agent Plugins defines a control. |
| `only_control_is_allowed_tools` | The only control any of them defines is Agent Skills' experimental `allowed-tools`. |
| `guidance_depends_on_order` | The same set of instruction files, read in another order, gives the model another input. |
| `controls_independent_of_order` | With one setting per scope and key, every reading order resolves every setting alike. |
| `managed_setting_wins` | In an order that puts managed first, a managed setting's value is the result, whatever else is read. |
| `plugins_cannot_override_managed` | Items installed at plugin scope never change a managed setting, in any reading order. |

`find?_perm_of_unique` is a lemma the order theorem uses. Section 4 of the file is a worked example: an organization's
managed `model` setting, a user's own, two conflicting instruction files and a plugin with a skill and an MCP server.
Lean evaluates the resolved `model` setting for two reading orders and gets the managed value both times.

## What Lean does not check

Lean checks that each theorem follows from the definitions. The definitions themselves are premises taken from the
sources: which harness part each kind belongs to (V1–V3, P5), what each standard defines (S1–S4, S7) and how settings
are resolved (V1). The measured counts in the README, for example that 26 of the 27 agents name a settings file (so
that their configurations hold a control), are measurements, not theorems. Lists that merge across scopes, such as
`permissions.allow`, and hooks, which run from every scope, are outside the resolution function.

## Checking it yourself

```sh
PATH="$(sh install-lean.sh):$PATH"   # Lean 4.36.0 for Linux x86_64, checked against the release's SHA-256
lake build                           # checks every theorem
python3 -I check.py                  # axioms, and the mutants below
```

`check.py` prints the axioms each theorem rests on (only `propext`, `Classical.choice` and `Quot.sound`, Lean's
standard ones; no `sorry`). It then changes one premise at a time and confirms that each change makes the model fail
to check: plugins that carry hooks, an Agent Plugins that defines hooks, a stable `allowed-tools`, skills as controls,
the lowest scope winning, and guidance sorted instead of read in order. A premise whose change still checked would be
one the theorems do not depend on.
