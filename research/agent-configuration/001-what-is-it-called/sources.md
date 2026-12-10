# Sources for question 001

**Citations:** every source below has a BibTeX entry under the same key (P1, S2, W3 and so on).
[`references-arxiv.bib`](references-arxiv.bib) holds the papers and is generated from arXiv's own metadata by
[`scripts/arxiv_bibtex.py`](../scripts/arxiv_bibtex.py); [`references-web.bib`](references-web.bib) holds the standards,
documentation and practitioner writing.

Read between 08:00 and 08:45 UTC on 10 December 2026. "Read" means the page was opened and the quoted sentence was found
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

P6 to P9 were found through the sample titles of measurement M1 and only their arXiv abstracts were read.

## Standards and specifications

| # | Specification | Steward | Read at |
|---|---|---|---|
| S1 | AGENTS.md, "a README for agents" | Agentic AI Foundation (Linux Foundation) | [agents.md](https://agents.md/) |
| S2 | Agent Skills (SKILL.md), progressive disclosure | Agentic AI Foundation, contributed by Anthropic on 22 Oct 2026 | [agentskills.io/specification](https://agentskills.io/specification), [AAIF announcement](https://aaif.io/news/agentic-ai-foundation-announces-four-new-projects) |
| S3 | Model Context Protocol, version 2026-07-28; its overview: hosts "must obtain explicit user consent before invoking any tool", but "MCP itself cannot enforce these security principles at the protocol level" | Agentic AI Foundation | [overview](https://modelcontextprotocol.io/specification/2026-07-28), [tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) |
| S4 | Agent Plugins 1.0.0 (plugin.json + skills/ + mcp.json), 6 Aug 2026 | Independent technical steering committee, no foundation named | [agent-plugins.org](https://agent-plugins.org/), [spec repository](https://github.com/agentplugins/agent-plugins-spec) |
| S5 | AAIF formation (MCP, goose, AGENTS.md), Dec 2025 | Linux Foundation | [press release](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation) |
| S6 | AAIF project list: ten projects on 10 Dec 2026 (Agent Router, Agent Skills, Agent2Agent, AGENTS.md, agentgateway, Goose, MCP, Open Responses, OpenEnv, OpenSandbox) | Agentic AI Foundation | [aaif.io/projects](https://aaif.io/projects) |
| S7 | J. Hefner, *Introducing Agent Plugins*, Vercel blog, 6 Aug 2026: "a common format for packaging Agent Skills and MCP servers into distributable plugins"; "Other components, such as commands, hooks, and agents, remain with clients"; refined with AWS, Anysphere, GitHub, Microsoft and OpenAI | Vercel (announcement of S4) | [vercel.com/blog/introducing-agent-plugins](https://vercel.com/blog/introducing-agent-plugins) |
| S8 | *Introducing the Model Context Protocol*, 25 Nov 2024 (specification repository created 24 Sep 2024) | Anthropic | [anthropic.com/news/model-context-protocol](https://www.anthropic.com/news/model-context-protocol) |
| S9 | *Introducing Agent Skills*, 16 Oct 2025; update of 18 Dec 2025: published as "an open standard for cross-platform portability" (repository created 16 Dec 2025) | Anthropic | [anthropic.com/news/skills](https://www.anthropic.com/news/skills) |
| S10 | *Agentic AI Foundation Announces Four New Projects: Agent Skills, Open Responses, OpenEnv, and OpenSandbox*, Oct 2026 | Agentic AI Foundation | [aaif.io/news](https://aaif.io/news/agentic-ai-foundation-announces-four-new-projects) |
| S11 | agentgateway: proxy for agent-to-LLM, agent-to-tool and agent-to-agent traffic, "fine-grained RBAC with CEL policy engine" | Agentic AI Foundation project | [github.com/agentgateway/agentgateway](https://github.com/agentgateway/agentgateway) |
| S12 | OpenSandbox: sandbox platform with per-sandbox egress policies and OpenAPI contracts for its runtime | Agentic AI Foundation project | [github.com/opensandbox-group/OpenSandbox](https://github.com/opensandbox-group/OpenSandbox) |

## Vendor primary documentation (how configuration is loaded, and the umbrella word)

| # | Vendor | Pages |
|---|---|---|
| V1 | Anthropic Claude Code | [memory](https://code.claude.com/docs/en/memory), [settings](https://code.claude.com/docs/en/settings), [hooks guide](https://code.claude.com/docs/en/hooks-guide), [skills](https://code.claude.com/docs/en/skills), [subagents](https://code.claude.com/docs/en/sub-agents), [plugins](https://code.claude.com/docs/en/plugins), [Extend Claude Code](https://code.claude.com/docs/en/features-overview) |
| V2 | OpenAI Codex (docs moved to learn.chatgpt.com) | [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [config basics](https://learn.chatgpt.com/codex/config-file/config-basic), [customization overview](https://learn.chatgpt.com/codex/customization/overview) |
| V3 | GitHub Copilot | [customization cheat sheet](https://docs.github.com/en/copilot/reference/customization-cheat-sheet), [comparing customization features](https://docs.github.com/en/copilot/concepts/customizations/comparing-customizations) |
| V4 | VS Code | [agent customizations overview](https://code.visualstudio.com/docs/copilot/customization/overview) (search result; the fetch of a second URL returned 404) |
| V5 | Gemini CLI | [docs](https://geminicli.com/docs) |
| V6 | Kiro | [docs](https://kiro.dev/docs), [configuration scopes](https://kiro.dev/docs/configuration/), [steering](https://kiro.dev/docs/steering/) |
| V7 | Devin Desktop (formerly Windsurf) | [customizations](https://docs.devin.ai/desktop/devin-local/customizations) |
| V8 | Cline | [rules](https://docs.cline.bot/customization/cline-rules) |
| V9 | Amp | [manual](https://ampcode.com/manual) |
| V10 | Zed | [AI](https://zed.dev/docs/ai) |
| V11 | goose | [context engineering](https://goose-docs.ai/docs/guides/context-engineering/) |
| V12 | OpenCode | [config](https://opencode.ai/docs/config), [instructions](https://opencode.ai/docs/instructions) |
| V13 | Factory | [docs](https://docs.factory.com/) |
| — | Cursor, JetBrains | NOT CODED: on the first reading cursor.com/docs answered 308 to another host and jetbrains.com/help returned no content; the M3 snapshot later fetched both, but they return too little text to code (about 4,000 to 5,000 characters, rendered by JavaScript). Not counted. |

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
| B1 | Artificial Analysis, [Coding Agents: Coding Agent Index v2.1](https://artificialanalysis.ai/agents/coding-agents) | the same model in 13 harnesses: GLM-5.3-Flash 38.9 (Claude Code) to 27.8 (Codex), GPT-6 Luna 25.9 (Codex) to 17.2 (Qwen Code); reasoning effort moves Claude Code with Claude Fable 5.2 from 48.0 (low) to 58.5 (xhigh) and Codex with GPT-6.2 Astra from 35.6 (low) to 53.5 (max) |
| B2 | Artificial Analysis, [Coding Agent Index Methodology](https://artificialanalysis.ai/methodology/coding-agents-benchmarking) | "Each public row is an agent variant, not a model. We report settings that change behavior, including reasoning settings, as separate rows." "We run each harness with its default settings". Describes no instruction files, skills or tool servers |

## Measurements made for this question

| # | What | File |
|---|---|---|
| M1 | Phrase counts in arXiv (computer science), Hacker News and GitHub repositories, 20 candidate terms | [`data/term-usage-20261210.json`](data/term-usage-20261210.json), made by [`scripts/term_usage.py`](../scripts/term_usage.py) |
| M2 | Every 2025 and 2026 arXiv entry behind six umbrella phrases (378 entries, 372 unique; CC0 metadata), and the sense of each of the 329 literal uses, coded by two coders against a written codebook, then adjudicated | [`data/arxiv-entries-20261210.json`](data/arxiv-entries-20261210.json) by [`scripts/arxiv_entries.py`](../scripts/arxiv_entries.py); codebook [`scripts/codebook-sense.md`](../scripts/codebook-sense.md); labels [`data/senses-coder-a-20261210.tsv`](data/senses-coder-a-20261210.tsv), [`data/senses-coder-b-20261210.tsv`](data/senses-coder-b-20261210.tsv), [`data/senses-adjudicated-20261210.tsv`](data/senses-adjudicated-20261210.tsv); sheet and coder B by [`scripts/code_senses.py`](../scripts/code_senses.py) |
| M3 | Snapshot of the 13 vendors' documentation pages (22 pages, plus Cursor and JetBrains): SHA-256 of each page, word-family counts, and the headings that contain them; the pages themselves are not stored | [`data/vendor-docs-20261210.json`](data/vendor-docs-20261210.json) by [`scripts/vendor_docs.py`](../scripts/vendor_docs.py) |
| M4 | Adoption of AGENTS.md, Agent Skills, MCP and Agent Plugins by the 13 agents, from two sources: each standard's own client list (MCP no longer publishes one) and each agent's documentation (its `llms.txt` or `llms-full.txt`), with snippets kept as evidence; support coded from the snippets | [`data/standard-adoption-20261210.json`](data/standard-adoption-20261210.json) by [`scripts/standard_adoption.py`](../scripts/standard_adoption.py); coding [`data/standard-adoption-coded-20261210.tsv`](data/standard-adoption-coded-20261210.tsv) |
