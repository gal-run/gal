# Formal model of question 007

[`Foundation.lean`](Foundation.lean) states the foundation's guarantee over the two boundaries an agent has. It proves
six theorems in Lean 4, on top of question 006's model, which it imports unchanged
([`../../006-what-must-a-standard-guarantee/formal/Guarantee.lean`](../../006-what-must-a-standard-guarantee/formal/Guarantee.lean)).

## What is defined

- **An agent** has two decision points, each a harness in question 006's sense:
  - the **tool-call boundary** decides on the tool calls the model makes; its effects are what a tool call does
    itself, as a file tool reads a file;
  - the **process boundary** decides on the system calls of the processes a tool call starts; its effects are what
    a system call does.
  - `spawns a s` says that system call `s` is made by a process that tool call `a` starts.
- **The guarantee** (`Holds A R X d`) has two parts, and both must hold in every configuration that contains `R`:
  - every tool call that has an effect in `X` itself is decided `d` or stricter;
  - on every route through a process, the stricter of the two decisions (the tool call's and the system call's) is
    `d` or stricter: either point can stop the route.
- **`MeetsFour`** bundles question 006's four requirements for one boundary: mediation, coverage, a protocol that
  carries the decision, and a monotone law, with rules that each decide `d`.
- **`strictest`** is the reference code's law: the strictest decision of the rules that apply.

## What is proved

| Theorem | Statement |
|---|---|
| `two_boundaries_suffice` | If each boundary meets the four requirements for the effects it observes, the guarantee holds on every route, whatever else is added. |
| `every_route_needs_a_boundary` | A route through a tool call and a system call that neither boundary asks about breaks every guarantee stricter than allow. |
| `tool_boundary_alone_fails` | A tool-call boundary that meets the four requirements for its own effects, with no process boundary, does not carry the guarantee through a shell command's process. |
| `strictest_monotone` | Adding rules never loosens the strictest decision. |
| `strictest_single` | Alone, a rule decides what it says. |
| `strictest_meets_law` | A boundary whose law is the strictest has a monotone law that decides `d` for rules that each say `d`: two of the four requirements. |

Read together:

- **Section 1** proves what question 006 argued but did not prove: a guarantee holds when every route is covered by
  one of the two boundaries.
- **Section 2** is the case measurement M12 tests on real agents. Claude Code's own `Read` deny rule meets the four
  requirements for its file tool. It does not reach a script that the shell runs.
- **Section 3** ties the reference code's law to the requirements.

## What Lean does not check

Lean checks that each theorem follows from the definitions. It does not check:

- that a real agent's boundaries ask, match, carry out and combine as stated (M12 tests two agents on one host);
- that a sandbox observes every system call of every process (the reference code relies on bubblewrap's mount
  namespace, and Codex on its own sandbox);
- that the routes listed outside both boundaries are all the routes there are.

## Checking it yourself

On Linux x86_64, with question 001's installer. Question 006's model is built first, as a dependency:

```sh
bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" && export PATH="$bin:$PATH"   # Lean 4.36.0, checked against the release's SHA-256
lake exe cache get Mathlib.Data.Finset.Lattice.Fold Mathlib.Order.Fin.Basic Mathlib.Order.Monotone.Basic
lake build                                                # checks question 006's model, then every theorem here
python3 -I check.py                                       # axioms, and the mutants below
```

`check.py` uses question 001's checker. It prints the axioms each theorem rests on: only `propext`, `Classical.choice`
and `Quot.sound`, Lean's standard ones, and no `sorry`. It then changes one premise at a time to its opposite and
confirms that Lean rejects the theorem named for it:

| Mutant | Rejected |
|---|---|
| a process route passes when either point allows | `two_boundaries_suffice`, `every_route_needs_a_boundary` |
| the guarantee says nothing of routes through processes | `tool_boundary_alone_fails`, and the two theorems above |
| the tool-call boundary's requirements also cover processes | `two_boundaries_suffice` |
| the shell's processes are asked about | `tool_boundary_alone_fails` |
| the law takes the most lenient rule | `strictest_monotone`, `strictest_single` |

A mutant that still checked would show a theorem that does not depend on the premise it is said to be about. Run on 14
December 2026, all five were rejected where expected.
