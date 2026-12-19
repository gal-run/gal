# G001 source register

Fetched 19 December 2026. Raw copies and the extraction scripts are in the private fetch folder
(`~/output/g001-fetch-20261219/`, not in this repository).

**Status:**
- `read`: the section used was read in the primary text, and the quoted line comes from it.
- `abstract`: only the current arXiv abstract (API record) was read. Use it for what the paper says it does, never for
  its results in detail.
- `located`: identity confirmed only. Do not use it in a finding.

## Standards and compliance automation

| ID | Source | Claim used, with the primary wording | Status |
|---|---|---|---|
| S01 | NIST, OSCAL layers and models. <https://pages.nist.gov/OSCAL/learn/concepts/layer/> | Three layers: control, implementation (SSP, component definition), assessment. | read |
| S02 | NIST, OSCAL assessment layer (page updated 10 June 2025). <https://pages.nist.gov/OSCAL/learn/concepts/layer/assessment/> | "The Assessment Results model represents information related to the findings of a periodic or continuous assessment of a specific system." The POA&M model "represents the known risks for a specific system, as well as the identified deviations, remediation plan, and disposition status of each risk." Results and POA&M "are designed to enable easy flow of risk information from the results to the POA&M." | read |
| S03 | OSCAL assessment results model reference v1.1.1. <https://pages.nist.gov/OSCAL-Reference/models/v1.1.1/assessment-results/json-definitions/> | Field-level mapping. Recheck the current model version before final mapping. | located |
| S04 | OSCAL Compass, Compliance-to-Policy (C2P) README. <https://github.com/oscal-compass/compliance-to-policy> | C2P "generates policies in native format of PVP from OSCAL Component Definitions, and turns the native assessment results of PVP into OSCAL Assessment Results and a control-level compliance posture." Plugins return "verdicts (pass/fail/error), reason, and/or resource name for each respective policy." Results are "collected from policy engines by a scheduled task or Kubernetes controller." Supported engines in the README list start with Kyverno. A C2P++ variant generates engine templates with an agent skill. | read |
| S05 | NIST slides, OSCAL Compass end to end (17 July 2024). <https://csrc.nist.gov/csrc/media/Projects/open-security-controls-assessment-language/images-media/7.17.2024_oscal-compass-End-to-End.pdf> | Policy validation and enforcement point (PVP/PEP) terminology. | located |
| S06 | ISACA, Governance as code (2026). <https://www.isaca.org/resources/news-and-trends/industry-news/2026/governance-as-code-applying-software-engineering-principles-to-grc-program-design> | Practitioner framing; not a standard. | located |

## GRC platform

| ID | Source | Claim used | Status |
|---|---|---|---|
| S10 | CISO Assistant Community README. <https://github.com/intuitem/ciso-assistant-community> | "Explicitly decouples compliance from cybersecurity controls"; "Developed with an API-first approach to support both UI interaction and external automation"; Kafka integration and MCP support listed; framework list includes the EU AI Act and "ISO 42001:2023 outline … including Annex A". | read |
| S11 | CISO Assistant documentation, compliance model. <https://intuitem.gitbook.io/ciso-assistant/model/compliance> | Evidence justifies a requirement status or proves a control is applied; one evidence item can link to several requirement assessments. The fetch returned 404; the search record is the only source. | located |
| S12 | CISO Assistant REST API, observed directly on a v4.3.2 deployment (private case). | Requirement assessments carry `result` and `status`; evidences link through the `evidences` list; applied controls carry status and ETA. Observed field behaviour, recorded in the private appendix. | read (private) |

## Runtime enforcement for agents

| ID | Source | Claim used | Status |
|---|---|---|---|
| S20 | Shi et al., *Progent: Securing AI Agents with Privilege Control*, arXiv:2504.11703v3 (updated 14 May 2026). | Privilege is "a security policy consisting of symbolic rules over tool names and arguments", checked "through a deterministic procedure". Policy updates are classified by an SMT solver as a narrowing (applied automatically) or an expansion (requiring approval), "ensuring that the agent's effective action space can only shrink without approval (monotonic confinement)". **Closest prior art for P3.** | abstract |
| S21 | Wang et al., *AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents*, arXiv:2503.18666v3; Proc. ICSE'26, pp. 2938–2950. | Rules with "triggers, predicates, and enforcement mechanisms"; millisecond overheads; LLM-generated rules evaluated for precision and recall. | abstract |
| S22 | Chen, Kang, Li, *ShieldAgent: Shielding Agents via Verifiable Safety Policy Reasoning*, arXiv:2503.22738v2; ICML 2025, PMLR 267:8313–8344. | Extracts "verifiable rules from policy documents" into "action-based probabilistic rule circuits"; checks the protected agent's action trajectory. This is the document-to-rule step G001 places in a reviewed register instead. | abstract |
| S23 | Palumbo et al., *Formal Policy Enforcement for Agentic Systems*, arXiv:2602.16708v4 (updated 12 October 2026; earlier versions titled *Policy Compiler for Secure Agentic Systems*, PCAS). | Policy in Datalog; enforced "at runtime by constructing event graphs"; each action is blocked or permitted "in light of the current system state and the history of past events". | abstract |
| S24 | Anthropic, Claude Code hooks reference. <https://code.claude.com/docs/en/hooks> | "Hook entries merge across settings levels"; `disableAllHooks` set outside managed settings "can't disable managed hooks"; `allowManagedHooksOnly` blocks user, project, local and plugin hooks; "Direct edits to hooks in settings files are normally picked up automatically by the file watcher"; a `ConfigChange` hook "Blocks the reload that follows the change (except `policy_settings`)". | read |
| S25 | OpenAI, Codex hooks guide. <https://developers.openai.com/codex/hooks> | "Non-managed hooks must be reviewed and trusted before they run"; trust is recorded "against the hook's current hash, so new or changed hooks are marked for review and skipped until trusted"; `--dangerously-bypass-hook-trust` runs "enabled hooks"; "A PreToolUse error, timeout, or malformed response can let the tool run"; managed hooks live in `requirements.toml`, and pinning `[features].hooks = true` enforces them "even for users who disabled hooks locally". | read |

## Policy languages

| ID | Source | Claim used | Status |
|---|---|---|---|
| S30 | Cutler et al., *Cedar: A New Language for Expressive, Fast, Safe, and Analyzable Authorization*, arXiv:2403.04651v2. | "sound and complete logical encoding, which enables precise policy analysis, e.g., to ensure that when refactoring a set of policies, the authorized permissions do not change"; modelled and proved in Lean. | abstract |
| S31 | Disselkoen et al., *How We Built Cedar: A Verification-Guided Approach*, arXiv:2407.01688. | Verification-guided development: executable model with proofs, differential random testing against production code, property-based testing; proofs found 4 validator bugs, testing found 21 more. G001's Lean-plus-tests method follows this pattern. | abstract |
| S32 | Open Policy Agent, Philosophy. <https://www.openpolicyagent.org/docs/philosophy> | OPA lets you "decouple policy from that software service so that the people responsible for policy can read, write, analyze, version, distribute, and in general manage policy separate from the service itself." | read |

## AI management standards

| ID | Source | Claim used | Status |
|---|---|---|---|
| S40 | NIST AI 100-1, *AI RMF 1.0* (2023). <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf> | GOVERN 1.5: "Ongoing monitoring and periodic review of the risk management process and its outcomes are planned …". MANAGE 2.4: "Mechanisms are in place and applied … to supersede, disengage, or deactivate AI systems that demonstrate performance or outcomes inconsistent with intended use." MANAGE 4.1: "Post-deployment AI system monitoring plans are implemented, including mechanisms for … appeal and override, decommissioning, incident response, recovery, and change management." | read |
| S41 | NIST, AI RMF to ISO/IEC 42001 crosswalk. <https://airc.nist.gov/docs/NIST_AI_RMF_to_ISO_IEC_42001_Crosswalk.pdf> | MANAGE 4.1 maps to 9.2.1, B.6.2.6 "AI system operation and monitoring", B.8.3 and B.10.4. MANAGE 4.2 maps to 9.3.3, B.6.2.4 and B.6.2.6. MANAGE 3.1 maps to B.10.3 "Suppliers" and B.10.2. Read from the extracted table; the column order was checked against neighbouring rows. | read |

## Terms monitoring

| ID | Source | Claim used | Status |
|---|---|---|---|
| S50 | Open Terms Archive engine README. <https://github.com/OpenTermsArchive/engine> | "a Node.js module enabling downloading, archiving and publishing versions of terms obtained online", usable independently of the wider ecosystem. A change in provider terms is a review trigger for the register, not a rule change. | read |

## Gaps to close before the manuscript

1. Full text of S20 and S23. Compare monotonic confinement (S20) and history-aware decisions (S23) against P3 and P4.
2. S03 field names against the current OSCAL release.
3. S11 from a working documentation URL or the backend serializers in S10.
