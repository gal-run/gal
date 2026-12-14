# Sources for question E004

## 1. The agents' documentation

M14 reads no new text. It codes the documentation of the 27 agents as question 004's M8 read it on 14 December 2026:
each agent's documentation site or repository, listed with its address in [question 004's
sources](../004-what-is-portable/sources.md). The coded files quote at most 25 words per code. The sheet
([`data/points-sheet-20261214.jsonl`](data/points-sheet-20261214.jsonl)) keeps the windows of text that coder B was
given, as question 006 did for M11.

## 2. Earlier measurements and models used

| Source | Used for |
|---|---|
| Question 006, M11 ([data](../006-what-must-a-standard-guarantee/data/)) | the process boundary: a sandbox on a shell's files or network, per agent |
| Question 007, M12 ([data](../007-the-foundation/data/)) | a rule at the tool call leaking through the shell, and the process boundary stopping it, in two agents |
| Question E002 ([model](../E002-what-is-an-enforcement/formal/Enforcement.lean)) | the definition of a mechanism and of enforcement, and the theorems on actions, anchoring and advisors |
| Question E003, M13 ([data](../E003-what-are-the-use-cases/data/)) | the 104 exact rules and their forms and objects |

## 3. Prior work

| Work | Used for |
|---|---|
| Schneider (2000), *Enforceable security policies* | a mechanism that sees only the run so far enforces safety rules, and cannot make anything happen |
| Ligatti, Bauer and Walker (2005), *Edit automata* | insertion, the response a hook after a call uses to carry out the rule's own action |
| Saltzer and Schroeder (1975), *The protection of information in computer systems* | complete mediation: every access is checked, which section 3.1 asks of a point for rules about actions |

Full references are in [question E001's sources](../E001-what-kinds-of-enforcement/sources.md).
