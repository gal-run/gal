# Amendment 1: seven more questions

23 December 2026, before anything in the protocol was measured. The founder asked seven more questions. They get these measurements.

| | Question | Answered by |
|---|---|---|
| Q11 | Do people need an easy way to connect to our service? | J, E |
| Q12 | Does it help someone who uses only one agent? | C, and the read tests of [007](../007-the-foundation/) |
| Q13 | Should we write skills for it? | J |
| Q14 | Should we write a plugin, and offer it in the makers' marketplaces? | J |
| Q15 | Is memory part of configuration? | K |
| Q16 | Are policies part of configuration? | K |
| Q17 | How does NVIDIA's OpenShell relate to this? | L |

**J. Ways in.** From the tables of [004](../004-what-is-portable/) and [005](../005-who-standardizes-what/): how many of the 27 agents take a skill, a tool server and a plugin as
written. For the agents with a public marketplace: who may list, what is reviewed, and whether a plugin may carry a permission rule. One live cell is added to C, with the same two ways and five runs each:

| Cell | Managed file | Project | Expected reads, file tool / Python |
|---|---|---|---|
| C7 | none | a plugin for Claude Code whose settings deny reading the file | 5 / 5 |

*If C7 is 5 / 5*, a plugin can carry our skill and our command, but not the rule itself; that has to be written to a settings file.

**K. Memory and policies.** No new count. Study [002](../002-what-are-the-parts/) says which of the 27 agents have a memory and a managed policy, [H003](../H003-where-memory-lives/) who writes a memory, and
[G001](../G001-from-risk-decision-to-enforcement/) how a policy becomes a rule. The answer applies one test to each: who writes it, when, and can it hold as a control.

**L. OpenShell.** Its own documentation and policy schema, at one commit. For each of our rule kinds: can OpenShell express it, and is it stricter or looser. If it can be run on our server
without changing the server, the two read tests are repeated inside it.
