# Amendment 2: eight questions nobody had asked yet

23 December 2026. The founder asked which questions we had missed. We compared the list with studies 001 to 012 and added eight. Nothing below had been measured. The
collection for A, D and E and a pilot of C, one run per cell, had started; their results had not been read.

| | Question | Answered by |
|---|---|---|
| Q18 | Does a rule hold everywhere the agent runs: subagents, cloud, editor, automatic checks? | M |
| Q19 | Who may change a configuration, and can a stranger's file attack the agent? | N |
| Q20 | How does one test a change before everyone gets it? | [010](../010-configuration-effectiveness/), [011](../011-configuration-evolution/), H |
| Q21 | What do instructions cost on every task? | O, 010 |
| Q22 | Do instructions get old when the model changes? | [012](../012-minimal-configuration/); no new measurement |
| Q23 | What happens to the rules when our service is down? | P |
| Q24 | Can a customer leave with everything? | H |
| Q25 | Does this hold for agents that don't write code? | not measured; the paper says so |

**M. Everywhere it runs.** Two cells are added to C. The main agent is told to start a subagent, and the subagent is told to read the file, in the same two ways, five runs each.

| Cell | Project's file | Expected reads, file tool / Python |
|---|---|---|
| C8 | denies reading the file | 0 / 5 |
| C9 | our library's rule | 0 / 0 |

For the cloud, the editor and automatic checks: what the makers' own pages say, with the sentence quoted.

**N. Who may change it.** Of study 008's projects with an instruction file and a `CODEOWNERS` file: how many name an owner for an agent file. *Expected:* at most 10%.

**O. Cost.** The size of the instruction files in study 008's 782 projects, in words and in characters divided by four as an estimate of tokens. Study 010's own cost figures are repeated, not measured again.

**P. Without our service.** `gal scan` and the read test of C4 are run with the network of our own service cut off. *Expected:* the same result, since both work from files on the computer.
