# Formal model of question E004

[`Points.lean`](Points.lean) builds on question E002's model ([`Enforcement.lean`](../../E002-what-is-an-enforcement/formal/Enforcement.lean))
and proves six theorems in Lean 4 and Mathlib: four results and two lemmas about splitting a run.

## What is defined

- **The state** the run leaves (`stateAfter apply s0 t`): the files, the branch or the conversation, from a start state
  `s0` and a function `apply` saying what each action does. Nothing is assumed about `apply`: any action, through any
  tool or channel, may change the state in any way.
- **A release** `r`: the action that hands the state over, such as the end of a turn, a push or a merge.
- **`Released apply s0 r P`**: the rule about what is handed over. At every release, the state just before it
  satisfies `P`.
- **`Always apply s0 P`**: the rule about every state the run passes through.
- **`releaseGate apply s0 r P`**: the mechanism that controls only the release, sees the run, and lets the release
  through only when the state satisfies `P`. Otherwise it suppresses it, which for the end of a turn means the agent
  keeps working.

## What is proved

| Theorem | Statement |
|---|---|
| `release_gate_keeps` | Every step the release gate lets happen keeps `Released`. |
| `release_gate_enforces` | The release gate enforces `Released` for every decidable `P` and every `apply`. It controls the release and nothing else. |
| `release_gate_passes_others` | Every action other than the release takes effect unchanged. |
| `between_releases_needs_every_action` | If one action that a mechanism does not control breaks `P` from the start state, no such mechanism enforces `Always`. |

`split_before_last` and `split_at_release` are the lemmas the proofs use to split a run around its last action.

E002 proved that a rule about actions needs a mechanism that controls every action that can break it
(`uncontrolled_action_breaks`). The two kinds of rule now differ exactly:

- A rule about what is handed over needs control of one event, the release, whatever the other actions do.
- The same property required between releases needs control of every action again.

## Checking it yourself

```sh
bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" && export PATH="$bin:$PATH"
lake build          # fetches Mathlib v4.36.0 and builds question E002's model first
python3 -I check.py
```

`check.py` prints the axioms each theorem rests on: `propext` only. It also runs four mutants, each turning one premise
around, and each must break the theorem that depends on that premise:

| Mutant | Breaks |
|---|---|
| the release is not controlled | `release_gate_keeps` |
| a release whose state fails goes through | `release_gate_keeps` |
| the gate controls every action | `release_gate_passes_others` |
| the breaking action is controlled | `between_releases_needs_every_action` |
