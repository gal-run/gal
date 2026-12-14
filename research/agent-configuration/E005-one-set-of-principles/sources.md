# Sources for question E005

## 1. The rules

M15 reads no new text. It codes the 113 judged rules of question E003's measurement M13: units of CLAUDE.md,
AGENTS.md and copilot-instructions.md files in public repositories, drawn and pinned as [question E003's
sources](../E003-what-are-the-use-cases/sources.md) list them. The data files hold each rule's location and codes, not
its text, as E003's do. The sheet that coder B was given is rebuilt from E003's pinned sample (README, Reproduce). The
README quotes a few rules, each under 15 words.

## 2. Earlier measurements and models used

| Source | Used for |
|---|---|
| Question 001 ([model](../001-what-is-it-called/formal/AgentConfiguration.lean)) | managed settings that no other scope or plugin overrides (principle 6) |
| Question E002 ([model](../E002-what-is-an-enforcement/formal/Enforcement.lean)) | the mechanism, enforcement, the guard, gates, the advisor that may only tighten, and the reconfigurable mechanism |
| Question E003, M13 ([data](../E003-what-are-the-use-cases/data/)) | every rule's form, object and decision |
| Question E004, M14 ([data](../E004-which-rules-by-which-mechanism/data/), [model](../E004-which-rules-by-which-mechanism/formal/Points.lean)) | each agent's points, and the release gate |
| Question 006, M11 ([data](../006-what-must-a-standard-guarantee/data/)) | each agent's process boundary |

## 3. Prior work

| Work | Used for |
|---|---|
| Schneider (2000), *Enforceable security policies* | the security automaton: a mechanism that sees the run so far and halts it on a breach, the gate of principle 4 |
| Ligatti, Bauer and Walker (2005), *Edit automata* | rewriting and insertion as responses, whose composition with gates principle 4 orders |
| Saltzer and Schroeder (1975), *The protection of information in computer systems* | complete mediation: every access is checked (principle 3) |

Full references are in [question E001's sources](../E001-what-kinds-of-enforcement/sources.md).
