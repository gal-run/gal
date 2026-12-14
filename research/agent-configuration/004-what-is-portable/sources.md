# Sources for question 004

**Citations:** the vendor documentation (V1 to V27) is the source of questions 001 to 003 and keeps its keys:
[`../001-what-is-it-called/references-web.bib`](../001-what-is-it-called/references-web.bib). Question 004 adds no new
source; it reads the same agents' documentation again, with a wider filter, on a later day.

"Read" means the text was fetched by measurement M8 and the quoted sentence was found in it by
`code_portability.py check` (for the quotes in the coded file) or by a search of the same text (for the quotes in the
README). The documentation text itself is not stored here; its SHA-256 is, per file, in
[`data/portability-20261214.json`](data/portability-20261214.json).

## Vendor documentation, as read by M8

Read on 14 December 2026 between 07:03 and 07:13 UTC. "Index" is the agent's `llms.txt`, from which the linked pages
on configuration were followed (M7's filter, widened to pages on compatibility, migration and importing). Three agents
document themselves in their repository; for them the index is the repository's file tree and the pages are its
Markdown files. "Not read" counts linked pages that did not load.

| # | Agent | Read from | What was read | Characters |
|---|---|---|---|---:|
| V1 | Claude Code | [https://code.claude.com/docs/llms-full.txt](https://code.claude.com/docs/llms-full.txt) | `llms-full.txt`, read whole | 11,411,971 |
| V2 | OpenAI Codex | [https://developers.openai.com/codex/llms-full.txt](https://developers.openai.com/codex/llms-full.txt) | `llms-full.txt`, read whole | 2,947,121 |
| V3 | GitHub Copilot | [https://docs.github.com/llms.txt](https://docs.github.com/llms.txt) | index and 71 linked pages | 2,013,170 |
| V4 | VS Code | [https://code.visualstudio.com/llms.txt](https://code.visualstudio.com/llms.txt) | index and 70 linked pages | 1,236,727 |
| V5 | Gemini CLI | [https://geminicli.com/llms.txt](https://geminicli.com/llms.txt) | index and 70 linked pages (14 not read) | 10,656,582 |
| V6 | Kiro | [https://kiro.dev/llms.txt](https://kiro.dev/llms.txt) | index and 70 linked pages | 874,725 |
| V7 | Devin Desktop | [https://docs.devin.ai/llms-full.txt](https://docs.devin.ai/llms-full.txt) | `llms-full.txt`, read whole | 4,208,629 |
| V8 | Cline | [https://docs.cline.bot/llms-full.txt](https://docs.cline.bot/llms-full.txt) | `llms-full.txt`, read whole | 690,553 |
| V9 | Amp | [https://ampcode.com/llms.txt](https://ampcode.com/llms.txt) | index and 26 linked pages | 448,521 |
| V10 | Zed | [https://zed.dev/docs/llms.txt](https://zed.dev/docs/llms.txt) | index and 50 linked pages | 655,376 |
| V11 | goose | [https://goose-docs.ai/llms.txt](https://goose-docs.ai/llms.txt) | index and 8 linked pages | 395,574 |
| V12 | OpenCode | [https://opencode.ai/docs/llms.txt](https://opencode.ai/docs/llms.txt) | index and 28 linked pages | 826,764 |
| V13 | Factory | [https://docs.factory.com/llms-full.txt](https://docs.factory.com/llms-full.txt) | `llms-full.txt`, read whole | 6,199,968 |
| V14 | Antigravity CLI | [https://antigravity.google/llms.txt](https://antigravity.google/llms.txt) | index and 70 linked pages | 1,504,291 |
| V15 | Grok Build | [https://docs.grok.com/llms.txt](https://docs.grok.com/llms.txt) | index and 70 linked pages | 525,520 |
| V16 | Muse Code | [https://dev.meta.ai/llms.txt](https://dev.meta.ai/llms.txt) | index and 7 linked pages | 129,762 |
| V17 | DeepSeek Harness | [github.com/deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) | repository tree and 40 Markdown files | 596,881 |
| V18 | Mistral Vibe | [https://docs.mistral.ai/llms/vibe/code/llms-full.txt](https://docs.mistral.ai/llms/vibe/code/llms-full.txt) | `llms-full.txt`, read whole | 301,357 |
| V19 | Pi | [github.com/earendil-works/pi](https://github.com/earendil-works/pi) | repository tree and 40 Markdown files | 540,893 |
| V20 | ZCode | [https://zcode.z.ai/llms.txt](https://zcode.z.ai/llms.txt) | index and 12 linked pages | 185,246 |
| V21 | Kimi Code CLI | [https://moonshotai.github.io/kimi-cli/llms-full.txt](https://moonshotai.github.io/kimi-cli/llms-full.txt) | `llms-full.txt`, read whole | 529,718 |
| V22 | Qwen Code | [https://qwenlm.github.io/qwen-code-docs/llms.txt](https://qwenlm.github.io/qwen-code-docs/llms.txt) | index and 16 linked pages | 675,503 |
| V23 | mini-swe-agent | [github.com/SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) | repository tree and 40 Markdown files | 107,580 |
| V24 | Hermes Agent | [https://hermesagent.com/docs/llms-full.txt](https://hermesagent.com/docs/llms-full.txt) | `llms-full.txt`, read whole | 6,958,468 |
| V25 | Kilo Code | [https://kilo.ai/docs/llms.txt](https://kilo.ai/docs/llms.txt) | index and 70 linked pages (5 not read) | 2,695,235 |
| V26 | Oh My Pi | [https://omp.sh/llms-full.txt](https://omp.sh/llms-full.txt) | `llms-full.txt`, read whole | 707,717 |
| V27 | OpenHands | [https://docs.openhands.dev/llms-full.txt](https://docs.openhands.dev/llms-full.txt) | `llms-full.txt`, read whole | 3,506,339 |

## Earlier questions used

| Question | Used for |
|---|---|
| [001](../001-what-is-it-called/) | the 27 agents; the standards in use (AGENTS.md, Agent Skills, MCP, Agent Plugins) |
| [002](../002-what-are-the-parts/) | the parts that the ten items follow and their effects; the `no-…` codes, from its settled coding of M6 |
| [003](../003-how-do-the-parts-compose/) | the law of each agent (strictest-wins, rank, any-block), crossed with the hook item in section 2.6; `block_holds` and the strictest-wins law in the formal model |
| [E001](../E001-what-kinds-of-enforcement/) | the senses *followed* and *enforced*, used in section 3.2 |

## Measurements made for this question

| # | What | File |
|---|---|---|
| M8 | For each of the 27 agents, a window count and up to six windows for each of ten items of portability, from the agent's documentation; SHA-256 of every file read | [`data/portability-20261214.json`](data/portability-20261214.json) by [`scripts/portability.py`](../scripts/portability.py) |
| M8 coding | Each (agent, item) pair coded against a written codebook by two coders; coder A's file holds what is read and from where, a verbatim quote, and the settled code with its reason for every disagreement | codebook [`scripts/codebook-portability.md`](../scripts/codebook-portability.md); settled [`data/portability-coded-20261214.tsv`](data/portability-coded-20261214.tsv); coder A before settling [`data/portability-coder-a-20261214.tsv`](data/portability-coder-a-20261214.tsv); coder B [`data/portability-coder-b-20261214.tsv`](data/portability-coder-b-20261214.tsv); all by [`scripts/code_portability.py`](../scripts/code_portability.py) |

To rerun (from `research/agent-configuration`; the text is kept outside the repository):

```sh
python3 scripts/portability.py --out /tmp/m8.json --keep-text /tmp/m8-text
python3 scripts/code_portability.py sheet /tmp/m8.json 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv > /tmp/m8-sheet.jsonl
python3 scripts/code_portability.py code /tmp/m8-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m8-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_portability.py agree 004-what-is-portable/data/portability-coder-a-20261214.tsv /tmp/m8-coder-b.tsv
python3 scripts/code_portability.py check 004-what-is-portable/data/portability-coded-20261214.tsv /tmp/m8-sheet.jsonl /tmp/m8-text
```

Checking coder A's quotes needs the text of the same day: `check` compares them with the text kept by `--keep-text`,
so a rerun on a later day tests the quotes against the documentation as it is then.
