# Sources for question E006

## 1. The agent

M16 runs Claude Code on one Linux host on 14 December 2026. The version, the model and the host are recorded in the
data files ([data/](data/)). Its hooks are configured as its documentation describes them: a `PreToolUse` hook that
can deny a call, and a `Stop` hook that can keep the agent working by returning `decision: block` with a reason. E004's
M14 coded both from that documentation.

## 2. The agents' documentation on caps

Section 1.5 rereads, for the 17 agents with an end-of-turn hook that can keep the agent working, the documentation as
question 004's M8 read it on 14 December 2026. Each agent's documentation site or repository is listed with its
address in [question 004's sources](../004-what-is-portable/sources.md). The passages used are:
- Claude Code: the hooks reference, "Stop input", and the environment variables reference, `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`;
- Amp: the plugin documentation, "`agent.end`: Continue After a Turn Ends", and its `/goal` example;
- Grok Build: the hooks documentation, the `loop_limit` field;
- Factory: the hooks reference, "Stop continuations";
- Antigravity CLI: the hooks reference, the `Stop` hook's input fields.

[`data/caps-default-20261214.tsv`](data/caps-default-20261214.tsv) quotes at most 15 words for each cap.

## 3. Earlier questions used

| Source | Used for |
|---|---|
| Question 001 ([model](../001-what-is-it-called/formal/AgentConfiguration.lean)) | managed settings (spec, section 8) |
| Question 007 ([spec](../007-the-foundation/spec/SPEC.md), [reference](../007-the-foundation/reference/), M12) | controls on effects, the process boundary, receipts and protection, which this draft builds on |
| Question E002 ([model](../E002-what-is-an-enforcement/formal/Enforcement.lean)) | the definitions of section 2, and the theorems on uncontrolled actions, anchoring, advisors and reconfiguration |
| Question E004 ([README](../E004-which-rules-by-which-mechanism/), [model](../E004-which-rules-by-which-mechanism/formal/Points.lean), [caps](../E004-which-rules-by-which-mechanism/data/points-caps-20261214.tsv)) | the points, the placement table, the release gate, and the four caps it found |
| Question E003 ([data](../E003-what-are-the-use-cases/data/)) and E005 ([data](../E005-one-set-of-principles/data/)) | the rules and their outcomes, recounted under the agents' default caps (section 2.4) |
| Question E005 ([README](../E005-one-set-of-principles/), [model](../E005-one-set-of-principles/formal/Principles.lean)) | the outcomes, the six principles, and the law of section 6 |

## 4. Prior work

| Work | Used for |
|---|---|
| Schneider (2000), *Enforceable security policies* | the gate: a mechanism that sees the run so far and halts or refuses |
| Ligatti, Bauer and Walker (2005), *Edit automata* | rewriting and insertion, which section 6 orders before the gates |
| Saltzer and Schroeder (1975), *The protection of information in computer systems* | complete mediation (section 5.1) |
| Bradner (1997), RFC 2119 | MUST, SHOULD and MAY |

Full references for the first three are in [question E001's sources](../E001-what-kinds-of-enforcement/sources.md).
