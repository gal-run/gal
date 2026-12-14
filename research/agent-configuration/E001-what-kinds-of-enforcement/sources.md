# Sources for question E001

**Citations:** the keys below are the keys of [references.bib](references.bib), which
[`scripts/source_check.py`](../scripts/source_check.py) writes from what Crossref and the arXiv API return; rerun it
rather than editing the file. Every identifier was resolved on 14 December 2026 between 07:42 and 07:44 UTC, and the
records are stored in [`data/sources-checked-20261214.json`](data/sources-checked-20261214.json).

**Abstract checked** means that what the README says about the work was compared with the abstract the registry holds.
Crossref holds no abstract for six of the founding works; for them the README rests on the title and the work's
standard result (README, Limitations). The twelve 2026 papers were read only through their abstracts, which
measurement M9 stores in [`data/enforce-usage-20261214.json`](data/enforce-usage-20261214.json) (arXiv metadata is
released under CC0).

## Computer security: the reference monitor and what a monitor can enforce

| Key | Authors | Year | Work | Published in | Abstract checked |
|---|---|---|---|---|---|
| `Saltzer1975` | J.H. Saltzer, M.D. Schroeder | 1975 | [The protection of information in computer systems](https://doi.org/10.1109/PROC.1975.9939) | Proceedings of the IEEE 63(9), 1278-1308 | no (none deposited) |
| `Schneider2000` | Fred B. Schneider | 2000 | [Enforceable security policies](https://doi.org/10.1145/353323.353382) | ACM Transactions on Information and System Security 3(1), 30-50 | yes |
| `Ligatti2005` | Jay Ligatti, Lujo Bauer, David Walker | 2005 | [Edit automata: enforcement mechanisms for run-time security policies](https://doi.org/10.1007/s10207-004-0046-8) | International Journal of Information Security 4(1-2), 2-16 | no (none deposited) |
| `Hamlen2006` | Kevin W. Hamlen, Greg Morrisett, Fred B. Schneider | 2006 | [Computability classes for enforcement mechanisms](https://doi.org/10.1145/1111596.1111601) | ACM Transactions on Programming Languages and Systems 28(1), 175-205 | yes |
| `Basin2013` | David Basin, Vincent Jugé, Felix Klaedtke et al. | 2013 | [Enforceable Security Policies Revisited](https://doi.org/10.1145/2487222.2487225) | ACM Transactions on Information and System Security 16(1), 1-26 | yes |
| `Falcone2011` | Yliès Falcone, Laurent Mounier, Jean-Claude Fernandez et al. | 2011 | [Runtime enforcement monitors: composition, synthesis, and enforcement abilities](https://doi.org/10.1007/s10703-011-0114-4) | Formal Methods in System Design 38(3), 223-262 | no (none deposited) |
| `Alpern1985` | Bowen Alpern, Fred B. Schneider | 1985 | [Defining liveness](https://doi.org/10.1016/0020-0190(85)90056-0) | Information Processing Letters 21(4), 181-185 | no (none deposited) |

## Control theory

| Key | Authors | Year | Work | Published in | Abstract checked |
|---|---|---|---|---|---|
| `Maxwell1868` | James Clerk Maxwell | 1868 | [I. On governors](https://doi.org/10.1098/rspl.1867.0055) | Proceedings of the Royal Society of London(16), 270-283 | yes |
| `Ramadge1987` | P. J. Ramadge, W. M. Wonham | 1987 | [Supervisory Control of a Class of Discrete Event Processes](https://doi.org/10.1137/0325013) | SIAM Journal on Control and Optimization 25(1), 206-230 | yes |

## Law and economics

| Key | Authors | Year | Work | Published in | Abstract checked |
|---|---|---|---|---|---|
| `Lessig1999` | Lawrence Lessig | 1999 | [The Law of the Horse: What Cyberlaw Might Teach](https://doi.org/10.2307/1342331) | Harvard Law Review 113(2), 501 | no (none deposited) |
| `Becker1968` | Gary S. Becker | 1968 | [Crime and Punishment: An Economic Approach](https://doi.org/10.1086/259394) | Journal of Political Economy 76(2), 169-217 | no (none deposited) |
| `Polinsky2000` | A. Mitchell Polinsky, Steven Shavell | 2000 | [The Economic Theory of Public Enforcement of Law](https://doi.org/10.1257/jel.38.1.45) | Journal of Economic Literature 38(1), 45-76 | yes |

## AI: training, guardrails, shields, agent runtime enforcement

| Key | Authors | Year | Work | Published in | Abstract checked |
|---|---|---|---|---|---|
| `Ouyang2022` | Long Ouyang, Jeff Wu, Xu Jiang et al. | 2022 | [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155) | arXiv, 2022-03-04 | yes |
| `Bai2022` | Yuntao Bai, Saurav Kadavath, Sandipan Kundu et al. | 2022 | [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073) | arXiv, 2022-12-15 | yes |
| `Alshiekh2017` | Mohammed Alshiekh, Roderick Bloem, Ruediger Ehlers et al. | 2017 | [Safe Reinforcement Learning via Shielding](https://arxiv.org/abs/1708.08611) | arXiv, 2017-08-29 | yes |
| `Inan2023` | Hakan Inan, Kartikeya Upasani, Jianfeng Chi et al. | 2023 | [Llama Guard: LLM-based Input-Output Safeguard for Human-AI Conversations](https://arxiv.org/abs/2312.06674) | arXiv, 2023-12-07 | yes |
| `Rebedea2023` | Traian Rebedea, Razvan Dinu, Makesh Sreedhar et al. | 2023 | [NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications with Programmable Rails](https://arxiv.org/abs/2310.10501) | arXiv, 2023-10-16 | yes |
| `Debenedetti2025` | Edoardo Debenedetti, Ilia Shumailov, Tianqi Fan et al. | 2025 | [Defeating Prompt Injections by Design](https://arxiv.org/abs/2503.18813) | arXiv, 2025-03-24 | yes |
| `Wang2025` | Haoyu Wang, Christopher M. Poskitt, Jun Sun | 2025 | [AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents](https://arxiv.org/abs/2503.18666) | arXiv, 2025-03-24 | yes |
| `Shi2025` | Tianneng Shi, Jingxuan He, Zhun Wang et al. | 2025 | [Progent: Securing AI Agents with Privilege Control](https://arxiv.org/abs/2504.11703) | arXiv, 2025-04-16 | yes |

## AI agents, 2026: the closest work, from measurement M9's sample

| Key | Authors | Year | Work | Published in | Abstract checked |
|---|---|---|---|---|---|
| `Tzitzikas2026` | Yannis Tzitzikas, Grigorios Tsagkatakis | 2026 | [How Humans Could Tame AI Agents: Contract-Based, Ontology-Grounded and Verifiable Governance of LLM Agents](https://arxiv.org/abs/2612.18321) | arXiv, 2026-12-11 | yes |
| `Moon2026` | Royce Moon, Lav R. Varshney | 2026 | [Containment Verification: AI Safety Guarantees Independent of Alignment](https://arxiv.org/abs/2605.09045) | arXiv, 2026-05-09 | yes |
| `Soldani2026` | David Soldani | 2026 | [Claude Code Complete User Handbook](https://arxiv.org/abs/2608.26742) | arXiv, 2026-08-27 | yes |
| `Shim2026` | Minsun Shim, Ramisha Raida Karim, Ruthwik Jakkula et al. | 2026 | [Confuse the Model, Control the Flow: Understanding and Mitigating Privacy Leakage from LLM Agents with Information Flow Control](https://arxiv.org/abs/2609.14003) | arXiv, 2026-09-12 | yes |
| `Tran2026` | Van Tran, Taveesh Sharma, Tajveer Singh Dhesi et al. | 2026 | [Rethinking Agent Security as a Networking Problem](https://arxiv.org/abs/2608.12172) | arXiv, 2026-08-12 | yes |
| `Lv2026` | Lijia Lv, Xuehai Tang, Biyu Zhou et al. | 2026 | [RudderBench: Benchmarking Loss of Control in Autonomous Task Execution by LLM Agents](https://arxiv.org/abs/2612.09477) | arXiv, 2026-12-06 | yes |
| `Karunanithi2026` | Karthik Karunanithi | 2026 | [Per-Attack Blocking Hides Catalog Vulnerability: A Weakest-Link Analysis of Tool Manifests](https://arxiv.org/abs/2611.31338) | arXiv, 2026-11-23 | yes |
| `Xiao2026` | Xinhua Xiao | 2026 | [When the Gate Fails: Failure Semantics and the Limits of Pre-Tool Mediation in AI Agents](https://arxiv.org/abs/2612.16477) | arXiv, 2026-12-10 | yes |
| `Wang2026` | Yang Wang | 2026 | [Approval Laundering: Systematizing Approval--Execution Binding Failures in AI Coding-Agent Harnesses](https://arxiv.org/abs/2609.38983) | arXiv, 2026-09-30 | yes |
| `Manji2026` | Adam Manji | 2026 | [Who Approved This? Coding Agents, Human Accounts, and Merge-Gate Evidence at a Fintech Startup](https://arxiv.org/abs/2610.28683) | arXiv, 2026-10-19 | yes |
| `Agarwal2026` | Rohit Agarwal, Joshua Lin, Mark Braverman et al. | 2026 | [AI Alignment via Incentives and Correction](https://arxiv.org/abs/2605.01643) | arXiv, 2026-05-02 | yes |
| `Okamoto2026` | Mika Okamoto, Ansel Kaplan Erol, Kutluhan Erol | 2026 | [Why Do AI Agents Break Rules? How Framing, Context, and Social Signals Shape Compliance](https://arxiv.org/abs/2608.12323) | arXiv, 2026-05-29 | yes |
