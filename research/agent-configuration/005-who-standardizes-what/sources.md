# Sources for question 005

**Citations:** the vendor documentation (V1 to V27) is the source of questions 001 to 004 and keeps its keys:
[`../001-what-is-it-called/references-web.bib`](../001-what-is-it-called/references-web.bib). Question 005 adds the
seventeen candidate specifications (C1 to C17), read from their own repositories.

"Read" means the text was fetched by measurement M10 (`scripts/standards.py`) at the pinned commit, and the quoted
sentence was found in it by `code_standards.py check` (for the quotes in the coded file) or by a search of the same
text (for the quotes in the README). The specifications' text is not stored here; the SHA-256 of every file read is, in
[`data/standards-20261214.json`](data/standards-20261214.json).

## 1. The candidate specifications, as read by M10

Read on 14 December 2026 between 09:11 and 09:13 UTC; C1 again at 09:13 and C6 at 09:16 (reasons in the data file).
"Found by" is the census source (README, section 1). "Steward" is from the repository's own governance files, or for
C1 to C4 from question 001 (S1 to S6). Files and characters count the normative text and the governance files.

| Key | Standard | Steward | Version, status | Found by | Repository, pinned commit | Files read | Characters |
|---|---|---|---|---|---|---:|---:|
| C1 | AGENTS.md | Agentic AI Foundation (Linux Foundation) | no version | AAIF list; agents | [agentsmd/agents.md@d001185d79](https://github.com/agentsmd/agents.md/tree/d001185d792eb6402a58e4cbef1c228b309ec25d) | 7 | 24,137 |
| C2 | Agent Skills | Agentic AI Foundation (Linux Foundation); contributed by Anthropic | specification page | AAIF list; agents | [agentskills/agentskills@83021e2be4](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e) | 4 | 29,984 |
| C3 | Model Context Protocol | Agentic AI Foundation (Linux Foundation) | 2026-07-28 | AAIF list; agents | [modelcontextprotocol/modelcontextprotocol@e913a6032f](https://github.com/modelcontextprotocol/modelcontextprotocol/tree/e913a6032fb7dcb9862ddf25953f07cbc6f2c563) | 34 | 1,090,453 |
| C4 | Agent Plugins | community project under a technical charter; steering committee of AWS, Cursor, Microsoft, OpenAI, Vercel (001, S4) | 1.1.0, Working Draft (1.0.0 released) | agents | [agentplugins/agent-plugins-spec@a22c4937fb](https://github.com/agentplugins/agent-plugins-spec/tree/a22c4937fb463d79e4a9d361580aa56d2116a631) | 4 | 128,074 |
| C5 | Agent Client Protocol | maintainers at Zed and JetBrains | protocol v1 | agents | [agentclientprotocol/agent-client-protocol@6cfd016aa6](https://github.com/agentclientprotocol/agent-client-protocol/tree/6cfd016aa671d049c7ae35a0354f09b68168050c) | 27 | 513,660 |
| C6 | Language Server Protocol | Microsoft | 3.18 | agents | [microsoft/language-server-protocol@92a229db04](https://github.com/microsoft/language-server-protocol/tree/92a229db0487739e0fbfccb604c6faf5118ac999) | 94 | 454,542 |
| C7 | Development Containers | Dev Containers organization; issues in a Microsoft repository | reference (devcontainer.json) | agents | [devcontainers/spec@c95ffeed1d](https://github.com/devcontainers/spec/tree/c95ffeed1d059abfe9ffbe79762dc2fa4e7c2421) | 3 | 56,262 |
| C8 | Agent Hooks Protocol | independent project, maintainer decision when consensus fails | draft | search | [agenthooksprotocol/agent-hooks-protocol@a5b426cb50](https://github.com/agenthooksprotocol/agent-hooks-protocol/tree/a5b426cb5049067d9b266c7abcb98f49038a75dd) | 32 | 180,610 |
| C9 | Agent Hooks (AGENT-HOOKS-0.1) | editors: Responsible AI / Agent Governance Toolkit; one maintainer with decision authority | 0.1, Released 22 Oct 2026 | search | [responsibleai/agent-hooks@b8f4440b95](https://github.com/responsibleai/agent-hooks/tree/b8f4440b95539e0d2fd71c8875426ad5a86bbb5e) | 3 | 111,001 |
| C10 | Agent Control Standard | OWASP (GenAI Security Project) | v0.1.0 | search | [GenAI-Security-Project/agent-control-standard@4faed70b3f](https://github.com/GenAI-Security-Project/agent-control-standard/tree/4faed70b3f2cf44d0709521b2e9aececbd705900) | 14 | 179,920 |
| C11 | AgentHook | Agentic Thinking Limited, under a binding charter | 0.2, draft (pre-1.0) | search | [agentic-thinking/agenthook@c599973bba](https://github.com/agentic-thinking/agenthook/tree/c599973bba8173bdd65ed74aead1a3aa237ee313) | 4 | 75,734 |
| C12 | Open Agent Specification | Oracle | 26.3.1 | search | [oracle/agent-spec@89e49ed81c](https://github.com/oracle/agent-spec/tree/89e49ed81c1a788d5bc40a6e0f4409149c6fbc00) | 2 | 156,209 |
| C13 | Standard Agent Specification | Standard Agents (independent) | 0.2.0 | search | [standardagents/spec@d6c0325b03](https://github.com/standardagents/spec/tree/d6c0325b03a1351d99e7ff06ac28b3757bdc6e15) | 21 | 312,741 |
| C14 | agent-perms | one maintainer (ExaDev) | npm releases | search | [Mearman/agent-permissions@6ec260a2e8](https://github.com/Mearman/agent-permissions/tree/6ec260a2e86496acaacdb3f9267ec9dda083aac2) | 4 | 84,797 |
| C15 | Portable Memory | MacPaw, as steward of a proposal | v1.2 | search | [MacPaw/portable-memory@c8f9f68855](https://github.com/MacPaw/portable-memory/tree/c8f9f6885536e7ad98f9c0ab32f09e45e48b08b7) | 3 | 42,564 |
| C16 | policy-mcp | Microsoft | policy version 1.0 | search | [microsoft/policy-mcp@186e58128f](https://github.com/microsoft/policy-mcp/tree/186e58128fa38da3df6ae2636782e820fe5d3da6) | 3 | 15,844 |
| C17 | Agent Identity Protocol | independent project (maintainer consensus) | v1alpha3 | search | [openagentidentityprotocol/agentidentityprotocol@9a22036935](https://github.com/openagentidentityprotocol/agentidentityprotocol/tree/9a22036935beb05eed7d54257f9722275dde5a45) | 3 | 113,490 |

## 2. Other sources

| # | What | Source | Link |
|---|---|---|---|
| O1 | The Agentic AI Foundation's ten projects on 10 Dec 2026, the first source of candidates | 001, S6 | [aaif.io/projects](https://aaif.io/projects) |
| O2 | The 27 agents' documentation as read on 14 Dec 2026 between 07:03 and 07:13 UTC: the text searched for the standards each names, and coded for adoption | 004, measurement M8 | [../004-what-is-portable/sources.md](../004-what-is-portable/sources.md) |
| O3 | Adoption of `AGENTS.md`, Agent Skills, MCP and Agent Plugins 1.0 by the 27 agents, 10 Dec 2026 | 001, measurement M4 | [../001-what-is-it-called/data/standard-adoption-coded-20261210.tsv](../001-what-is-it-called/data/standard-adoption-coded-20261210.tsv) |
| O4 | Agent Plugins 1.1.0's history: "Start the 1.1.0 working draft" (15 Aug 2026); "Define the `tool.before` hook" (6 Nov 2026), the commit that brought hooks into the draft | Agent Plugins repository, GitHub API, read 14 Dec 2026 | [spec/1.1.0.md history](https://github.com/agentplugins/agent-plugins-spec/commits/main/spec/1.1.0.md) |
| O5 | "Agent Plugins 1.1.0 (adds portable hooks.json, including UserPromptSubmit): Supported in Antigravity App v2.39.0 and later." The same table lists the Antigravity CLI for 1.0.0 only | Antigravity documentation (V14), in the text read by M8 | [V14 in 004's sources](../004-what-is-portable/sources.md) |

## 3. Searches made on 14 December 2026

Web searches for a specification of each kind and requirement that the first two sources leave without one. They are
recorded by topic and result; the exact query strings were not kept.

| Topic | Read (candidate) | Found, not read |
|---|---|---|
| hooks for agents, and Microsoft's AGENT-HOOKS | C8 Agent Hooks Protocol, C9 AGENT-HOOKS-0.1, C10 Agent Control Standard, C11 AgentHook | |
| the Agentic AI Foundation's working groups; ACP's permission requests | (C5, already a candidate) | |
| whole-agent specifications | C12 Open Agent Specification, C13 Standard Agent Specification | |
| permission rules across agents | C14 agent-perms, C16 policy-mcp, C17 Agent Identity Protocol | an `agent-permissions.json` format (las-wg) |
| memory across agents | C15 Portable Memory | OKF, PLUR, OAMP, `me.md`; two IETF Internet-Drafts (ApertoMemory, PAMSPEC) |
| sandboxes for agents | | no specification; implementations only: TanStack, Codex, Copilot CLI, NVIDIA OpenShell, Sandlock |

Of the seven proposals found and not read, only OKF is named in any of the 27 agents' documentation (O2): once, in a
list of third-party extensions (Gemini CLI). OpenShell, a sandbox runtime, is named by two (Devin Desktop and Pi), as a
place to run the agent.
