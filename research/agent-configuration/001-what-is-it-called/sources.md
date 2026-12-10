# Sources for question 001

**Citations:** every source below has a BibTeX entry under the same key (P1, S2, W3 and so on).
[`references-arxiv.bib`](references-arxiv.bib) holds the papers and is generated from arXiv's own metadata by
[`scripts/arxiv_bibtex.py`](../scripts/arxiv_bibtex.py); [`references-web.bib`](references-web.bib) holds the standards,
documentation and practitioner writing.

Read on 10 December 2026: the papers, standards, V1 to V13 and the practitioner writing between 08:00 and 08:45 UTC;
the later reads are dated where they are listed. "Read" means the page was opened and the quoted sentence was found
in it. Where only part of a long page came back verbatim, the claim is marked **(summary only)** and should be checked
against the original before it is relied on.

## Peer-reviewed and preprint papers

| # | Paper | Where it appeared | What it calls the thing |
|---|---|---|---|
| P1 | Chatlatanagulchai, Thonglek, Reid, Kashiwa, Leelaprute, Rungsawang, Manaskasemsak, Iida. *On the Use of Agentic Coding Manifests: An Empirical Study of Claude Code.* [arXiv:2509.14744](https://arxiv.org/abs/2509.14744), 18 Sep 2025 | PROFES 2025, [doi:10.1007/978-3-032-12089-2_40](https://doi.org/10.1007/978-3-032-12089-2_40) | "Agentic Coding Manifests (ACMs)", also "configuration files" |
| P2 | Mohsenimofidi, Galster, Treude, Baltes. *Context Engineering for AI Agents in Open-Source Software.* [arXiv:2510.21413](https://arxiv.org/abs/2510.21413), 24 Oct 2025 (v4 5 Feb 2026) | MSR 2026, [doi:10.1145/3793302.3793350](https://doi.org/10.1145/3793302.3793350) | "AI context files"; the practice is "context engineering" |
| P3 | Chatlatanagulchai, Li, Kashiwa, Reid, Thonglek, Leelaprute, Rungsawang, Manaskasemsak, Adams, Hassan, Iida. *Agent READMEs: An Empirical Study of Context Files for Agentic Coding.* [arXiv:2511.12884](https://arxiv.org/abs/2511.12884), 17 Nov 2025 (v2 9 Aug 2026) | preprint | "agent context files"; the files "evolve like configuration code" |
| P4 | Galster, Mohsenimofidi, Lulla, Abubakar, Treude, Baltes. [arXiv:2602.14690](https://arxiv.org/abs/2602.14690). v1 (16 Feb 2026): *Configuring Agentic AI Coding Tools: An Exploratory Study*. v5 (30 Jun 2026): *Harness Engineering for Agentic AI Coding Tools: An Exploratory Study* | AIware 2026, [doi:10.1145/3805760.3814887](https://doi.org/10.1145/3805760.3814887) | "configuration mechanisms" and "configuration artifacts"; v5 frames the practice as "harness engineering" |
| P5 | de Macedo. *What makes a harness a harness: necessary and sufficient conditions for an agent harness.* [arXiv:2606.10106](https://arxiv.org/abs/2606.10106), 8 Jun 2026 | preprint | "agent harness", the runtime layer around the model (T1 loop, T2 tools, T3 context management, T4 control) |
| P6 | McMillan. *Instruction Adherence in Coding Agent Configuration Files: A Factorial Study of Four File-Structure Variables.* [arXiv:2605.10039](https://arxiv.org/abs/2605.10039), 11 May 2026 | preprint | "configuration files (CLAUDE.md, AGENTS.md, Cursor Rules)" (abstract) |
| P7 | Quessada-Vial. *Agentic Configuration Management (ACM): A Reference Configuration Model for Governed Agentic Systems.* [arXiv:2608.11166](https://arxiv.org/abs/2608.11166), 11 Aug 2026 | preprint | "configurations" of agents, prompts, tools, models, skills, policies and workflows; a configuration-governance model (abstract) |
| P8 | Lee, Cheon, Kim. *Who Delegates to AI? Evidence from Agent Configurations in Github.* [arXiv:2608.20425](https://arxiv.org/abs/2608.20425), 19 Aug 2026 | preprint | "agent configurations" in GitHub repositories (title) |
| P9 | Kapner, Soceanu, Petrunin, Gartner. *Scanning the Harness: Configuration Exposures in AI Coding-Agent Supply Chains.* [arXiv:2609.07360](https://arxiv.org/abs/2609.07360), 7 Sep 2026 | preprint | repository instructions, skills, hooks, tool-server declarations and subagent definitions as "configuration", reviewed as part of the agent supply chain (abstract) |
| P10 | Zeng, Zhao, Tian, Yang, Dai, Liu, Qiu, Luo, Li, Fu, Castro, Fu, Zhuang, Zhu, Luo. *Freehand: The Bitter Lesson Comes to Agent Harnesses.* [arXiv:2612.02442](https://arxiv.org/abs/2612.02442), 1 Dec 2026 (v2 9 Dec 2026); code at [github.com/microsoft/FreeHand](https://github.com/microsoft/FreeHand) | preprint | "agent harnesses"; what a harness fixes in advance are "presets": "For weaker models these presets are a crutch; for frontier models they become a cage." (abstract) |

P6 to P9 were found through the sample titles of measurement M1 and only their arXiv abstracts were read. P10 was found
through [a post on X](https://x.com/HowToPrompt__/status/2129838615664705902); only its arXiv abstract (v2) was read.

## Standards and specifications

| # | Specification | Steward | Read at |
|---|---|---|---|
| S1 | AGENTS.md, "a README for agents"; the format "emerged from collaborative efforts" across vendors | Agentic AI Foundation (Linux Foundation) | [agents.md](https://agents.md/) |
| S2 | Agent Skills (SKILL.md), progressive disclosure; its client guide: the specification "does not mandate where skill directories live (it only defines what goes inside them)" | Agentic AI Foundation, contributed by Anthropic on 22 Oct 2026 | [agentskills.io/specification](https://agentskills.io/specification), [client guide](https://agentskills.io/client-implementation/adding-skills-support), [AAIF announcement](https://aaif.io/news/agentic-ai-foundation-announces-four-new-projects) |
| S3 | Model Context Protocol, version 2026-07-28; its overview: hosts "must obtain explicit user consent before invoking any tool", but "MCP itself cannot enforce these security principles at the protocol level" | Agentic AI Foundation | [overview](https://modelcontextprotocol.io/specification/2026-07-28), [tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) |
| S4 | Agent Plugins 1.0.0 (plugin.json + skills/ + mcp.json), 6 Aug 2026; its specification (section 7): "exactly two component types: skills and MCP servers"; under Design Decisions, other components are "too client-specific for a stable portable contract" | Independent technical steering committee, no foundation named | [agent-plugins.org](https://agent-plugins.org/), [specification](https://agent-plugins.org/specification), [spec repository](https://github.com/agentplugins/agent-plugins-spec) |
| S5 | AAIF formation (MCP, goose, AGENTS.md), Dec 2025 | Linux Foundation | [press release](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation) |
| S6 | AAIF project list: ten projects on 10 Dec 2026 (Agent Router, Agent Skills, Agent2Agent, AGENTS.md, agentgateway, Goose, MCP, Open Responses, OpenEnv, OpenSandbox) | Agentic AI Foundation | [aaif.io/projects](https://aaif.io/projects) |
| S7 | J. Hefner, *Introducing Agent Plugins*, Vercel blog, 6 Aug 2026: "a common format for packaging Agent Skills and MCP servers into distributable plugins"; "Other components, such as commands, hooks, and agents, remain with clients"; clients keep "installation, distribution, policy, user experience, and client-specific capabilities"; refined with AWS, Anysphere, GitHub, Microsoft and OpenAI | Vercel (announcement of S4) | [vercel.com/blog/introducing-agent-plugins](https://vercel.com/blog/introducing-agent-plugins) |
| S8 | *Introducing the Model Context Protocol*, 25 Nov 2024 (specification repository created 24 Sep 2024) | Anthropic | [anthropic.com/news/model-context-protocol](https://www.anthropic.com/news/model-context-protocol) |
| S9 | *Introducing Agent Skills*, 16 Oct 2025; update of 18 Dec 2025: published as "an open standard for cross-platform portability" (repository created 16 Dec 2025) | Anthropic | [anthropic.com/news/skills](https://www.anthropic.com/news/skills) |
| S10 | *Agentic AI Foundation Announces Four New Projects: Agent Skills, Open Responses, OpenEnv, and OpenSandbox*, Oct 2026 | Agentic AI Foundation | [aaif.io/news](https://aaif.io/news/agentic-ai-foundation-announces-four-new-projects) |
| S11 | agentgateway: proxy for agent-to-LLM, agent-to-tool and agent-to-agent traffic, "fine-grained RBAC with CEL policy engine" | Agentic AI Foundation project | [github.com/agentgateway/agentgateway](https://github.com/agentgateway/agentgateway) |
| S12 | OpenSandbox: sandbox platform with per-sandbox egress policies and OpenAPI contracts for its runtime | Agentic AI Foundation project | [github.com/opensandbox-group/OpenSandbox](https://github.com/opensandbox-group/OpenSandbox) |

## Vendor primary documentation (how configuration is loaded, and the umbrella word)

| # | Vendor | Pages |
|---|---|---|
| V1 | Anthropic Claude Code | [memory](https://code.claude.com/docs/en/memory), [settings](https://code.claude.com/docs/en/settings), [hooks guide](https://code.claude.com/docs/en/hooks-guide), [skills](https://code.claude.com/docs/en/skills), [subagents](https://code.claude.com/docs/en/sub-agents), [plugins](https://code.claude.com/docs/en/plugins), [Extend Claude Code](https://code.claude.com/docs/en/features-overview); the AGENTS.md change of version 2.1.277 is in its [changelog](https://code.claude.com/docs/en/changelog), read through llms-full.txt |
| V2 | OpenAI Codex (docs moved to learn.chatgpt.com) | [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [config basics](https://learn.chatgpt.com/codex/config-file/config-basic), [customization overview](https://learn.chatgpt.com/codex/customization/overview) |
| V3 | GitHub Copilot | [customization cheat sheet](https://docs.github.com/en/copilot/reference/customization-cheat-sheet), [comparing customization features](https://docs.github.com/en/copilot/concepts/customizations/comparing-customizations) |
| V4 | VS Code | [agent customizations overview](https://code.visualstudio.com/docs/copilot/customization/overview) (search result; the fetch of a second URL returned 404) |
| V5 | Gemini CLI | [docs](https://geminicli.com/docs) |
| V6 | Kiro | [docs](https://kiro.dev/docs), [configuration scopes](https://kiro.dev/docs/configuration/), [steering](https://kiro.dev/docs/steering/) |
| V7 | Devin Desktop (formerly Windsurf) | [customizations](https://docs.devin.ai/desktop/devin-local/customizations); Devin CLI "shares the same agent harness as the Devin Local agent" ([Devin CLI controls](https://docs.devin.ai/cli/enterprise/controls), read through [llms-full.txt](https://docs.devin.ai/llms-full.txt)); plugins load in "the Devin CLI, and Devin Desktop (when using Devin Local)" ([plugin ecosystem](https://docs.devin.ai/product-guides/plugin-ecosystem)) |
| V8 | Cline | [rules](https://docs.cline.bot/customization/cline-rules) |
| V9 | Amp | [manual](https://ampcode.com/manual) |
| V10 | Zed | [AI](https://zed.dev/docs/ai) |
| V11 | goose | [context engineering](https://goose-docs.ai/docs/guides/context-engineering/) |
| V12 | OpenCode | [docs](https://opencode.ai/docs), [config](https://opencode.ai/docs/config), [instructions](https://opencode.ai/docs/instructions) |
| V13 | Factory | [docs](https://docs.factory.com/) |
| V14 | Antigravity CLI | [customization discovery](https://antigravity.google/docs/customization-discovery/), [agent settings](https://antigravity.google/docs/agent-settings/), [using the CLI](https://antigravity.google/docs/cli/using/), [docs](https://antigravity.google/docs) |
| V15 | Grok Build (formerly Cursor: cursor.com/docs answers 308 to docs.grok.com/build) | [customize](https://docs.grok.com/build/agents-window/customize-cursor), [docs](https://docs.grok.com/build) |
| V16 | Muse Code | [configuration](https://dev.meta.ai/docs/muse-code/configuration), [extending](https://dev.meta.ai/docs/muse-code/extending) |
| V17 | DeepSeek Harness | [repository](https://github.com/deepseek-ai/deepseek-harness): README.md and docs/, including [the configuration catalog](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/config-catalog.md) |
| V18 | Mistral Vibe | [configuration](https://docs.mistral.ai/vibe/code/cli/configuration), [docs](https://docs.mistral.ai/vibe/code) |
| V19 | Pi | [docs](https://docs.pi.dev/latest/), [repository](https://github.com/earendil-works/pi) (packages/coding-agent) |
| V20 | ZCode | [docs](https://zcode.z.ai/en/docs) |
| V21 | Kimi Code CLI | [configuration files](https://moonshotai.github.io/kimi-cli/en/configuration/config-files.html), [docs](https://moonshotai.github.io/kimi-cli/en/), [customization: MCP](https://moonshotai.github.io/kimi-cli/en/customization/mcp.html) (the first page of its "Customization" tab, whose navigation M3 stored) |
| V22 | Qwen Code | [settings](https://qwenlm.github.io/qwen-code-docs/en/users/configuration/settings/), [docs](https://qwenlm.github.io/qwen-code-docs/en/) |
| V23 | mini-swe-agent | [YAML configuration](https://mini-swe-agent.com/latest/advanced/yaml_configuration/), [repository](https://github.com/SWE-agent/mini-swe-agent) |
| V24 | Hermes Agent | [configuration](https://hermesagent.com/docs/user-guide/configuration), [docs](https://hermesagent.com/docs) |
| V25 | Kilo Code | [customize](https://kilo.ai/docs/customize), [docs](https://kilo.ai/docs) |
| V26 | Oh My Pi | [extend](https://omp.sh/docs/extend), [settings](https://omp.sh/docs/settings), [docs](https://omp.sh) |
| V27 | OpenHands | [repository customization](https://docs.openhands.dev/openhands/usage/customization/repository), [skills](https://docs.openhands.dev/overview/skills), [docs](https://docs.openhands.dev) |
| — | JetBrains | NOT CODED: jetbrains.com/help returned no content on the first reading; the M3 snapshot later fetched it, but it returns too little text to code (about 4,000 characters, rendered by JavaScript), so neither the word counts nor M4 and M5 could read it, and it is in neither B1 nor B3. Its page was rendered with the others and its navigation is stored in vendor-nav, but it was not coded. Not counted. |

V1 to V13 were read in the morning; V14 to V27 were read, and all 27 measured for M3 to M5, between 12:20 and 12:28
UTC. An independent check of the results that afternoon found that the first reads had missed Muse Code's "Extending"
page (which documents its skills) and mini-swe-agent's settings file (named after the agent, mini.yaml); both agents
were read again at 13:47 UTC by the same scripts, and the files record each re-read under "rereads".

## How the agents were chosen

The sample (section 2.1 of the README) is the 13 agents of the first reading, every harness in one benchmark's index,
the ten most-used coding harnesses in one usage ranking, and Antigravity CLI, added at the author's request. 19 of the
27 come from the index (B1) or the ranking (B3); the other 8 are in by choice: seven of the first reading (VS Code,
Gemini CLI, Kiro, Amp, Zed, goose, Factory) and Antigravity CLI. Two practitioner tier lists serve as a cross-check, not
as a source. B1, B3, W7, W8 and P10 were read on 10 December 2026 before 12:20 UTC.

A harness counts as a coding harness when its documentation describes loading a code repository's instruction files.
The rule decides which of the ranking's harnesses enter; every harness of the benchmark index is taken as the index
lists it, which is why mini-swe-agent, whose documentation names no instruction file, is in the sample. Two are read
through another name: the index's Devin CLI through Devin Desktop's documentation (V7), and the ranking's Cursor, whose
documentation now redirects to Grok Build's, as Grok Build (V15).
Hermes Agent, a general agent ("The self-improving AI agent built by Nous Research"), passes: "`AGENTS.md` is the
primary project context file", and "Hermes is compatible with Cursor IDE's `.cursorrules` file" (its
[context files](https://hermesagent.com/docs/user-guide/features/context-files) page). OpenClaw does not: its pages
describe "Your own AI assistant, running on your computer" that "meets you in the channels you already use" (its
[home page](https://openclaw.ai) and [README](https://github.com/openclaw/openclaw), checked at 13:50 UTC). Its full
documentation ([llms-full.txt](https://docs.openclaw.ai/llms-full.txt), 40.7 MB, SHA-256 4816f1952a5bbda5…, read at
14:28 UTC after an independent check asked for it) does load an AGENTS.md, but from the agent's own workspace, not from
a code repository: "The workspace bootstrap automatically injects `AGENTS.md`, `SOUL.md`, `IDENTITY.md`, `USER.md`,
`BOOTSTRAP.md`, and `MEMORY.md`", and "The workspace is the agent's home: the working directory used for file tools and
workspace context. Keep it private and treat it as memory." A hook can add further files, such as
`packages/*/AGENTS.md`, from inside that workspace. Admitting Hermes Agent and excluding OpenClaw on this rule selects
on what M4 and M5 measure; the README's limitations say so.

| # | Source | What it contributes |
|---|---|---|
| B1 | Artificial Analysis Coding Agent Index v2.1 (listed under "Benchmarks" below) | its 14 harnesses: Codex, mini-swe-agent, Grok Build, Muse Code, OpenCode, Claude Code, DeepSeek Harness, Mistral Vibe, Pi, GitHub Copilot, ZCode, Kimi Code CLI, Devin CLI (read through Devin's documentation, V7) and Qwen Code |
| B3 | HarnessRouter, [rankings](https://harnessrouter.ai/rankings), 30 days, snapshot "Dec 9, 2026, 4:54 PM UTC", "Source: OpenRouter public app attribution" | ranks 1 to 11 without OpenClaw (rank 8, not a coding harness by the rule above), which are the ten most-used coding harnesses: 1 Hermes Agent, 2 Claude Code, 3 Kilo Code, 4 Pi, 5 Codex, 6 DeepSeek Harness, 7 Oh My Pi, 9 OpenHands, 10 Cline, 11 Cursor (on the ranking's second page; it shows ten rows at a time). It counts only traffic routed through OpenRouter |
| W7 | rlaope, [a tier list of 62 coding-agent harnesses](https://x.com/rlaope/status/2092807949613969634) (an image), X, 27 Aug 2026 | cross-check; top tiers as read: S+ Hermes Agent, Oh My Pi, Claude Code, Codex; S Prime Agent, OpenCode, Cursor Agent, DeepSeek Harness, ZCode, Grok Build (it lists Cursor Agent and Grok Build apart; both are read here as V15) |
| W8 | sayodotfun, [a tier list of coding-agent harnesses](https://x.com/sayodotfun/status/2102098349746971103) (an image), X, 21 Sep 2026 | cross-check; top tiers as read: S Oh My Pi; A Factory Droid, Pi, Zed, fx |

The two tier lists' top tiers name two harnesses outside the sample, Prime Agent and fx; neither is in B1 or among
B3's ten, and neither was added.

## Practitioner writing on the practice words

| # | Source | Note |
|---|---|---|
| W1 | M. Hashimoto, [My AI Adoption Journey](https://mitchellh.com/writing/my-ai-adoption-journey), Feb 2026 | most often credited for "harness engineering"; attribution is disputed (see W3) |
| W2 | OpenAI, [Harness engineering](https://openai.com/index/harness-engineering/) | cited as following W1 within a week (secondary) |
| W3 | B. Böckeler, [Harness engineering for coding agent users](https://www.martinfowler.com/articles/exploring-gen-ai/harness-engineering.html), martinfowler.com | "Agent = Model + Harness" |
| W4 | A. Osmani, [Agent Harness Engineering](https://addyosmani.com/blog/agent-harness-engineering/) | credits V. Trivedy with the coinage |
| W5 | C. Lindley, [AI Harness Engineering Compatibility Matrix, November 2026](https://codylindley.github.io/ai-harness-engineering-compatibility-matrix/) | per-tool file locations for subagents and hooks |
| W6 | HashiCorp, [Terraform Language Documentation](https://developer.hashicorp.com/terraform/language) | "A Terraform configuration is a complete document in the Terraform language that tells Terraform how to manage a given collection of infrastructure." Used for the analogy in section 3.3 (search-result extract) |

## Benchmarks

Read on 10 December 2026. Their terms of use forbid scraping and republishing their data, so the figures are cited
with attribution and no data of theirs is stored in this repository.

| # | Source | Note |
|---|---|---|
| B1 | Artificial Analysis, [Coding Agents: Coding Agent Index v2.1](https://artificialanalysis.ai/agents/coding-agents) | as read before 12:20 UTC, the same two models in nearly all of the index's 14 harnesses (it has since added harnesses): GLM-5.3-Flash 38.9 (Claude Code) to 27.8 (Codex), GPT-6 Luna 25.9 (Codex) to 17.2 (Qwen Code); reasoning effort moves Claude Code with Claude Fable 5.2 from 48.0 (low) to 58.5 (xhigh) and Codex with GPT-6.2 Astra from 35.6 (low) to 53.5 (max) |
| B2 | Artificial Analysis, [Coding Agent Index Methodology](https://artificialanalysis.ai/methodology/coding-agents-benchmarking) | "Each public row is an agent variant, not a model. We report settings that change behavior, including reasoning settings, as separate rows." "We run each harness with its default settings". Describes no instruction files, skills or tool servers |

## Measurements made for this question

| # | What | File |
|---|---|---|
| M1 | Phrase counts in arXiv (computer science), Hacker News and GitHub repositories, 20 candidate terms | [`data/term-usage-20261210.json`](data/term-usage-20261210.json), made by [`scripts/term_usage.py`](../scripts/term_usage.py) |
| M2 | Every 2025 and 2026 arXiv entry behind six umbrella phrases (378 entries, 372 unique; CC0 metadata), and the sense of each of the 329 literal uses, coded by two coders against a written codebook, then adjudicated | [`data/arxiv-entries-20261210.json`](data/arxiv-entries-20261210.json) by [`scripts/arxiv_entries.py`](../scripts/arxiv_entries.py); codebook [`scripts/codebook-sense.md`](../scripts/codebook-sense.md); labels [`data/senses-coder-a-20261210.tsv`](data/senses-coder-a-20261210.tsv), coder B [`data/senses-coder-b-isolated-20261210.tsv`](data/senses-coder-b-isolated-20261210.tsv), coder B's first, non-isolated run [`data/senses-coder-b-20261210.tsv`](data/senses-coder-b-20261210.tsv), [`data/senses-adjudicated-20261210.tsv`](data/senses-adjudicated-20261210.tsv); sheet and coder B by [`scripts/code_senses.py`](../scripts/code_senses.py) |
| M3 | Snapshot of the 27 vendors' documentation pages (42 pages, plus JetBrains): SHA-256 of each page, word-family counts, and the headings that contain them; the pages themselves are not stored. 40 of the pages (not DeepSeek Harness's two Markdown files), Kimi Code CLI's "Customization" tab and JetBrains's page rendered in a headless Chrome (Chrome for Testing 159.0.8154.6, its sandbox off on this host; stored run 15:27:35 to 15:29:52 UTC, by the script as of commit 47c3085, whose later commits change only its exit status and docstring; a first run at 14:45:58 to 14:47:40 by an earlier version gave the same headings and navigation except one star count, and different llms.txt outlines, since the reading of llms.txt indexes was corrected in between): each first page's navigation (sidebar groups, the open tab), every page's h1 to h3 headings and each vendor's llms.txt index outline (up to where the whole documentation begins; for Gemini CLI, whose llms.txt is the whole documentation, its title only), labels and headings only. The candidates for each vendor's umbrella word, listed from that navigation with the kinds of mechanism each names, and the coding, with the rule and the items each cell rests on | [`data/vendor-docs-20261210.json`](data/vendor-docs-20261210.json) by [`scripts/vendor_docs.py`](../scripts/vendor_docs.py); [`data/vendor-nav-20261210.json`](data/vendor-nav-20261210.json) by [`scripts/vendor_nav.py`](../scripts/vendor_nav.py); [`data/umbrella-candidates-20261210.tsv`](data/umbrella-candidates-20261210.tsv) by [`scripts/umbrella_candidates.py`](../scripts/umbrella_candidates.py); coding [`data/umbrella-coded-20261210.tsv`](data/umbrella-coded-20261210.tsv) |
| M4 | Adoption of AGENTS.md, Agent Skills, MCP and Agent Plugins by the 27 agents, from two sources: each standard's own client list (MCP no longer publishes one) and each agent's documentation (its `llms.txt` or `llms-full.txt`), with snippets kept as evidence; support coded from the snippets | [`data/standard-adoption-20261210.json`](data/standard-adoption-20261210.json) by [`scripts/standard_adoption.py`](../scripts/standard_adoption.py); coding [`data/standard-adoption-coded-20261210.tsv`](data/standard-adoption-coded-20261210.tsv) |
| M5 | The eight most frequent instruction and settings file names of each kind in each of the 27 agents' documentation (the same documentation as M4), with counts and up to four snippets per name; each agent's own instruction file and settings file coded from the snippets, with a quote | [`data/agent-files-20261210.json`](data/agent-files-20261210.json) by [`scripts/agent_files.py`](../scripts/agent_files.py); coding [`data/agent-files-coded-20261210.tsv`](data/agent-files-coded-20261210.tsv) |
