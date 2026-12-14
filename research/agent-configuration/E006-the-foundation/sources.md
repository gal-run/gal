# Sources for question E006

## 1. The agent

M16 runs Claude Code on one Linux host on 14 December 2026. The version, the model and the host are recorded in the
data file ([data/](data/)). Its hooks are configured as its documentation describes them: a `PreToolUse` hook that
can deny a call, and a `Stop` hook that can keep the agent working by returning `decision: block` with a reason. E004's
M14 coded both from that documentation.

## 2. Earlier questions used

| Source | Used for |
|---|---|
| Question 001 ([model](../001-what-is-it-called/formal/AgentConfiguration.lean)) | managed settings (spec, section 8) |
| Question 007 ([spec](../007-the-foundation/spec/SPEC.md), [reference](../007-the-foundation/reference/), M12) | controls on effects, the process boundary, receipts and protection, which this draft builds on |
| Question E002 ([model](../E002-what-is-an-enforcement/formal/Enforcement.lean)) | the definitions of section 2, and the theorems on uncontrolled actions, anchoring, advisors and reconfiguration |
| Question E004 ([README](../E004-which-rules-by-which-mechanism/), [model](../E004-which-rules-by-which-mechanism/formal/Points.lean)) | the points, the placement table, and the release gate |
| Question E005 ([README](../E005-one-set-of-principles/), [model](../E005-one-set-of-principles/formal/Principles.lean)) | the outcomes, the six principles, and the law of section 6 |

## 3. Prior work

| Work | Used for |
|---|---|
| Schneider (2000), *Enforceable security policies* | the gate: a mechanism that sees the run so far and halts or refuses |
| Ligatti, Bauer and Walker (2005), *Edit automata* | rewriting and insertion, which section 6 orders before the gates |
| Saltzer and Schroeder (1975), *The protection of information in computer systems* | complete mediation (section 5.1) |
| Bradner (1997), RFC 2119 | MUST, SHOULD and MAY |

Full references for the first three are in [question E001's sources](../E001-what-kinds-of-enforcement/sources.md).
