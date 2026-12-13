# Sources for question 002

**Citations:** the vendor documentation (V1 to V27) and the papers (P4, P5) are the sources of question 001 and keep
its keys: [`../001-what-is-it-called/references-web.bib`](../001-what-is-it-called/references-web.bib) and
[`../001-what-is-it-called/references-arxiv.bib`](../001-what-is-it-called/references-arxiv.bib). Question 002 adds no
new source; it reads the same agents' documentation again, more widely, on a later day.

"Read" means the text was fetched by measurement M6 and the quoted sentence was found in it by
`code_mechanisms.py check` (for the quotes in the coded file) or by a search of the same text (for the quotes in the
README). The documentation text itself is not stored here; its SHA-256 is, per file, in
[`data/mechanisms-20261213.json`](data/mechanisms-20261213.json).

## Vendor documentation, as read by M6

Read on 13 December 2026 between 20:46 and 20:56 UTC. "Index" is the agent's `llms.txt`, from which the linked pages
on configuration were followed (001's filter, widened to hooks, permissions, sandboxes, policies, commands, workflows
and modes). Three agents document themselves in their repository; for them the index is the repository's file tree and
the pages are its Markdown files.

| # | Agent | Read from | What was read | Characters |
|---|---|---|---|---:|
| V1 | Claude Code | [https://code.claude.com/docs/llms-full.txt](https://code.claude.com/docs/llms-full.txt) | `llms-full.txt`, read whole | 11,411,971 |
| V2 | OpenAI Codex | [https://learn.chatgpt.com/docs/llms-full.txt](https://learn.chatgpt.com/docs/llms-full.txt) | `llms-full.txt`, read whole | 2,947,121 |
| V3 | GitHub Copilot | [https://docs.github.com/llms.txt](https://docs.github.com/llms.txt) | index and 61 linked pages | 1,755,137 |
| V4 | VS Code | [https://code.visualstudio.com/llms.txt](https://code.visualstudio.com/llms.txt) | index and 60 linked pages | 1,130,144 |
| V5 | Gemini CLI | [https://geminicli.com/llms.txt](https://geminicli.com/llms.txt) | index and 60 linked pages | 10,493,787 |
| V6 | Kiro | [https://kiro.dev/llms.txt](https://kiro.dev/llms.txt) | index and 60 linked pages | 749,348 |
| V7 | Devin Desktop | [https://docs.devin.ai/llms-full.txt](https://docs.devin.ai/llms-full.txt) | `llms-full.txt`, read whole | 4,208,787 |
| V8 | Cline | [https://docs.cline.bot/llms-full.txt](https://docs.cline.bot/llms-full.txt) | `llms-full.txt`, read whole | 690,553 |
| V9 | Amp | [https://ampcode.com/llms.txt](https://ampcode.com/llms.txt) | index and 23 linked pages | 441,900 |
| V10 | Zed | [https://zed.dev/docs/llms.txt](https://zed.dev/docs/llms.txt) | index and 42 linked pages | 549,261 |
| V11 | goose | [https://goose-docs.ai/llms.txt](https://goose-docs.ai/llms.txt) | index and 8 linked pages | 395,574 |
| V12 | OpenCode | [https://opencode.ai/docs/llms.txt](https://opencode.ai/docs/llms.txt) | index and 25 linked pages | 760,173 |
| V13 | Factory | [https://docs.factory.com/llms-full.txt](https://docs.factory.com/llms-full.txt) | `llms-full.txt`, read whole | 6,199,968 |
| V14 | Antigravity CLI | [https://antigravity.google/llms.txt](https://antigravity.google/llms.txt) | index and 60 linked pages | 1,155,822 |
| V15 | Grok Build | [https://docs.grok.com/llms.txt](https://docs.grok.com/llms.txt) | index and 60 linked pages | 371,753 |
| V16 | Muse Code | [https://dev.meta.ai/llms.txt](https://dev.meta.ai/llms.txt) | index and 7 linked pages | 129,762 |
| V17 | DeepSeek Harness | [github.com/deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) | repository tree and 40 Markdown files | 596,881 |
| V18 | Mistral Vibe | [https://docs.mistral.ai/llms/vibe/code/llms-full.txt](https://docs.mistral.ai/llms/vibe/code/llms-full.txt) | `llms-full.txt`, read whole | 301,357 |
| V19 | Pi | [github.com/earendil-works/pi](https://github.com/earendil-works/pi) | repository tree and 40 Markdown files | 540,038 |
| V20 | ZCode | [https://zcode.z.ai/llms.txt](https://zcode.z.ai/llms.txt) | index and 12 linked pages | 185,246 |
| V21 | Kimi Code CLI | [https://moonshotai.github.io/kimi-cli/llms-full.txt](https://moonshotai.github.io/kimi-cli/llms-full.txt) | `llms-full.txt`, read whole | 529,718 |
| V22 | Qwen Code | [https://qwenlm.github.io/qwen-code-docs/llms.txt](https://qwenlm.github.io/qwen-code-docs/llms.txt) | index and 16 linked pages | 675,503 |
| V23 | mini-swe-agent | [github.com/SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) | repository tree and 40 Markdown files | 107,580 |
| V24 | Hermes Agent | [https://hermesagent.com/docs/llms-full.txt](https://hermesagent.com/docs/llms-full.txt) | `llms-full.txt`, read whole | 6,958,030 |
| V25 | Kilo Code | [https://kilo.ai/docs/llms.txt](https://kilo.ai/docs/llms.txt) | index and 60 linked pages | 2,631,144 |
| V26 | Oh My Pi | [https://omp.sh/llms-full.txt](https://omp.sh/llms-full.txt) | `llms-full.txt`, read whole | 707,717 |
| V27 | OpenHands | [https://docs.openhands.dev/llms-full.txt](https://docs.openhands.dev/llms-full.txt) | `llms-full.txt`, read whole | 3,506,339 |

## Papers

| # | Paper | Used for |
|---|---|---|
| P4 | Galster, Mohsenimofidi, Lulla, Abubakar, Treude, Baltes. *Harness Engineering for Agentic AI Coding Tools: An Exploratory Study* (v5, 30 Jun 2026), [arXiv:2602.14690](https://arxiv.org/abs/2602.14690) | its table of configuration mechanisms, whose "Rules" row lists Codex's `.codex/rules/` and Cursor's `.cursor/rules/` together (section 2.4); a taxonomy by mechanism (section 3.4) |
| P5 | de Macedo. *What makes a harness a harness: necessary and sufficient conditions for an agent harness*, [arXiv:2606.10106](https://arxiv.org/abs/2606.10106) | the harness parts T1 to T4 that group the 19 kinds (section 1) |

## Measurements made for this question

| # | What | File |
|---|---|---|
| M6 | For each of the 27 agents, a marker count and up to five snippets for each of 19 kinds of configuration mechanism, from the agent's documentation; SHA-256 of every file read | [`data/mechanisms-20261213.json`](data/mechanisms-20261213.json) by [`scripts/mechanisms.py`](../scripts/mechanisms.py) |
| M6 coding | Each (agent, kind) pair coded `yes`, `built-in` or `no` against a written codebook by two coders; coder A's file holds the agent's name for each mechanism, where it is written, a verbatim quote, and the settled code with its reason for every disagreement | codebook [`scripts/codebook-mechanisms.md`](../scripts/codebook-mechanisms.md); coder A, settled [`data/mechanisms-coded-20261213.tsv`](data/mechanisms-coded-20261213.tsv); coder B [`data/mechanisms-coder-b-20261213.tsv`](data/mechanisms-coder-b-20261213.tsv) and its first run [`data/mechanisms-coder-b-first-run-20261213.tsv`](data/mechanisms-coder-b-first-run-20261213.tsv); all by [`scripts/code_mechanisms.py`](../scripts/code_mechanisms.py) |

To rerun (from `research/agent-configuration`; the text is kept outside the repository):

```sh
python3 scripts/mechanisms.py --out /tmp/m6.json --keep-text /tmp/m6-text
python3 scripts/code_mechanisms.py sheet /tmp/m6.json > /tmp/m6-sheet.jsonl
python3 scripts/code_mechanisms.py code /tmp/m6-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m6-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_mechanisms.py agree 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv /tmp/m6-coder-b.tsv
python3 scripts/code_mechanisms.py tally 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv
```

Checking coder A's quotes needs the text of the same day: `check` compares them with the text kept by `--keep-text`,
so a rerun on a later day tests the quotes against the documentation as it is then.
