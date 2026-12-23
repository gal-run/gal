# Amendment 1. The fault that was missed

*Written on 23 December 2026, after `gal scan` had learned to find misspelled settings.*

The first count found 11 of 12 planted faults. The missing one was a setting with a misspelled name. The product now compares the names of settings with those that Claude Code and Codex document ([study 024](../024-one-form-for-every-file/)). It tells a name that is one slip away from a documented one, or two for a name of eight letters and more.

**The same 14 projects again** ([study/head_to_head.py](study/head_to_head.py), [data](data/head-to-head-after.json)): 12 of 12, and no false alarm in the two projects without a fault. This isn't a fair test any more, because we built the part after we had seen the fault. The first count stays the honest comparison.

**A test for false alarms** ([study/spelling.py](study/spelling.py)): the settings of Claude Code in 105 public projects. All could be read. One name was told, `agents`, with the question whether it is `agent`. A tool by somebody else writes this table, and Claude Code's documentation doesn't have it. So it is true that the documentation doesn't name it, and the guess is wrong. That is why the report says "which its documentation doesn't name" and asks.

**What is still missed:** a wrong name that is far from every documented one. `codex doctor` finds those for Codex. Settings of Codex weren't in the 105 projects.
