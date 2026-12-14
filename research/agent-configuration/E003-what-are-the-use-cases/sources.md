# Sources for question E003

## 1. The frame

M13 draws from the replication package of Chatlatanagulchai et al., *Agent READMEs: An Empirical Study of Context
Files for Agentic Coding* (arXiv 2511.12884v2): <https://github.com/woraamy/Agent-Context-File-Analysis>, commit
`77b16a9a53c99efcda1c98c98c4afcd807f7227c`, folder `datasets/original`. The package has no license, so M13 does not
redistribute it. It reads only each listed file's repository and path. The study describes the frame: repositories in
the AIDev dataset (Li et al. 2025) with at least five stars, scanned for agent context files in their root.

## 2. The files

Each drawn file was read from GitHub on 14 December 2026 with read-only `gh api -X GET` calls. It is pinned to the
last commit that changed it, and the measurement file
([`data/rules-sample-20261214.json`](data/rules-sample-20261214.json)) records that commit and the SHA-256 of the file's content.
The units' text is not published: [`scripts/rule_units.py`](../scripts/rule_units.py) rebuilds it from those commits.

## 3. Prior studies read

| Study | Used for |
|---|---|
| Chatlatanagulchai et al. (2025), arXiv 2511.12884 | the frame, and the sixteen topic categories |
| arXiv 2604.11088, *Guardrails Beat Guidance* | 25,532 rules from 679 files, six categories, and the finding on negative constraints |
| arXiv 2603.00822, *ContextCov* | deterministic and semantic constraints, and checks at the source, the process and the architecture |
| arXiv 2510.21413, *Context Engineering for AI Agents in Open-Source Software* | the ways context is given: descriptive, prescriptive, prohibitive, explanatory, conditional |
| arXiv 2602.14690, *Harness Engineering for Agentic AI Coding Tools* | context files as the dominant configuration mechanism |
| arXiv 2605.10039, *Instruction Adherence in Coding Agent Configuration Files* | adherence to a rule falls within a session |

Each was read on 14 December 2026, through its arXiv abstract and, for the first three, its HTML full text.
