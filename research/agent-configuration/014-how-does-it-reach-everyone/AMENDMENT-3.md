# Amendment 3: the pilot, and what it changed

23 December 2026, before the real run of C. The pilot ran cells C1 to C7 once. It is not part of the count. It changed three cells and one counter.

| Cell | What the pilot showed | Change |
|---|---|---|
| C2, C3 | "Only managed rules count" also dropped the test's own permission to run a command, so Python was refused for the wrong reason. | The managed file now also allows `Read` and `Bash`, as an organisation would. |
| C4 | The library's whole file, moved to the managed place, made Claude Code loop until we stopped it, in three of three runs. The library's gate looks for its rules in the project's file only. It didn't find them and refused every step. | Reported as a fault of our product. The cell now moves only the rule and the sandbox, without the gate. |
| C6 | We had used Codex's older `managed_config.toml`. A flag on the command line overrode it. | The rule now goes into `requirements.toml`, which OpenAI's page says users can't override. |

**I.** The first counter was right for 21 of 40 lines read by hand. It was made stricter before any count was looked at, and 40 new hits and 40 new misses were drawn with seed 20261224.
**A.** GitLab limits how fast one can read. The same list is read more slowly.
