# Reference code for question E006

[`enforce.py`](enforce.py) implements the [draft](../spec/SPEC.md) for Claude Code, in standard-library Python
(3.11 or later, for `tomllib`). [`test_enforce.py`](test_enforce.py) holds 26 tests.

```sh
python3 -I enforce.py check rules.toml                 # each rule's outcome, and the document's problems
python3 -I enforce.py place rules.toml call call-hook after process host   # an agent without an end gate
python3 -I enforce.py compile rules.toml WORKSPACE     # writes WORKSPACE/.claude/settings.json, merging what is there
python3 -I test_enforce.py                             # the tests
```

What it does, by section of the draft:

| Section | Code |
|---|---|
| 4.1, 4.2 outcomes, refusing rules not yet exact | `outcome`, `problems`; `compile` refuses a document with problems |
| 4.3, 4.4 placement | `place`; `place` prints NO POINT and exits 1 for a rule with no point |
| 5.1 a gate on commands | `call_gate`, a `PreToolUse` hook on the shell. It decides on the command text, so it sees commands, not the programs they start |
| 5.2, 5.3 a gate at the release | `release_gate`, a `Stop` hook. It reads the workspace and the reply, never the channel. It refuses on every attempt while a rule is broken, and `compile` sets `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` to `0`, which lifts Claude Code's default cap of 8 refusals in a row |
| 5.5 failing closed | a gate that cannot decide exits 2, which Claude Code treats as a refusal |
| 6 the law | `tighten`: a refusal by any gate or advisor wins |
| 7 advisors | `advise`: a judge's refusal is added, and its approval never releases a state a check refuses |
| 8 protection | `compile` denies Claude Code's file tools on `.claude/` (which holds the setting that lifts the cap), `.enforce/` and the rule document. A separate process boundary must also protect all these paths and the hook itself |
| 9 receipts | `.enforce/receipts.jsonl`, one line per decision |

The tests cover:
- each outcome, and a rule not yet exact;
- placement with every point, with no end gate, and with the host only;
- the release gate catching a breach written by the file tool, `echo`, a Python one-liner and a script, the
  unit-level form of E004's `release_gate_enforces`;
- that the gate is uncapped, reads the reply, and leaves receipts;
- that an advisor that passes never releases a refused state, that one that refuses adds a refusal, and what a judge
  that cannot run does;
- the call gate;
- compiling, merging and failing closed.

## Scope of the demonstration

Use [the placement checker](../CHECKS.md) before considering a target. The compiler emits two example hooks only.
It does not install process, host or after-call mechanisms. Guidance needs a separate delivery mechanism.
Run only trusted, read-only judges and checks on stable snapshots. A judge's exit status can only add a refusal,
but a subprocess with write access could change the snapshot. No production assurance follows from this experiment.
