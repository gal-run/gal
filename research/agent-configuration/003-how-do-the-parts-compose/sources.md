# Sources for question 003

**Citations:** the vendor documentation (V1 to V27) is the source of questions 001 and 002 and keeps its keys:
[`../001-what-is-it-called/references-web.bib`](../001-what-is-it-called/references-web.bib). Question 003 adds no new
source; it reads the same agents' documentation again, with a wider filter, on a later day.

"Read" means the text was fetched by measurement M7 and the quoted sentence was found in it by
`code_composition.py check` (for the quotes in the coded file) or by a search of the same text (for the quotes in the
README). The documentation text itself is not stored here; its SHA-256 is, per file, in
[`data/composition-20261214.json`](data/composition-20261214.json).

## Vendor documentation, as read by M7

Read on 14 December 2026 between 06:15 and 06:25 UTC. "Index" is the agent's `llms.txt`, from which the linked pages
on configuration were followed (M6's filter, widened to pages on precedence, scopes, levels and administration). Three
agents document themselves in their repository; for them the index is the repository's file tree and the pages are its
Markdown files.

| # | Agent | Read from | What was read | Characters |
|---|---|---|---|---:|
| V1 | Claude Code | [https://code.claude.com/docs/llms-full.txt](https://code.claude.com/docs/llms-full.txt) | `llms-full.txt`, read whole | 11,411,971 |
| V2 | OpenAI Codex | [https://learn.chatgpt.com/docs/llms-full.txt](https://learn.chatgpt.com/docs/llms-full.txt) | `llms-full.txt`, read whole | 2,947,121 |
| V3 | GitHub Copilot | [https://docs.github.com/llms.txt](https://docs.github.com/llms.txt) | index and 61 linked pages | 1,747,534 |
| V4 | VS Code | [https://code.visualstudio.com/llms.txt](https://code.visualstudio.com/llms.txt) | index and 60 linked pages | 1,130,144 |
| V5 | Gemini CLI | [https://geminicli.com/llms.txt](https://geminicli.com/llms.txt) | index and 60 linked pages | 10,509,240 |
| V6 | Kiro | [https://kiro.dev/llms.txt](https://kiro.dev/llms.txt) | index and 60 linked pages | 749,348 |
| V7 | Devin Desktop | [https://docs.devin.ai/llms-full.txt](https://docs.devin.ai/llms-full.txt) | `llms-full.txt`, read whole | 4,208,629 |
| V8 | Cline | [https://docs.cline.bot/llms-full.txt](https://docs.cline.bot/llms-full.txt) | `llms-full.txt`, read whole | 690,553 |
| V9 | Amp | [https://ampcode.com/llms.txt](https://ampcode.com/llms.txt) | index and 26 linked pages | 448,521 |
| V10 | Zed | [https://zed.dev/docs/llms.txt](https://zed.dev/docs/llms.txt) | index and 43 linked pages | 552,070 |
| V11 | goose | [https://goose-docs.ai/llms.txt](https://goose-docs.ai/llms.txt) | index and 8 linked pages | 395,574 |
| V12 | OpenCode | [https://opencode.ai/docs/llms.txt](https://opencode.ai/docs/llms.txt) | index and 26 linked pages | 795,426 |
| V13 | Factory | [https://docs.factory.com/llms-full.txt](https://docs.factory.com/llms-full.txt) | `llms-full.txt`, read whole | 6,199,968 |
| V14 | Antigravity CLI | [https://antigravity.google/llms.txt](https://antigravity.google/llms.txt) | index and 60 linked pages | 1,217,810 |
| V15 | Grok Build | [https://docs.grok.com/llms.txt](https://docs.grok.com/llms.txt) | index and 60 linked pages | 371,753 |
| V16 | Muse Code | [https://dev.meta.ai/llms.txt](https://dev.meta.ai/llms.txt) | index and 7 linked pages | 129,762 |
| V17 | DeepSeek Harness | [github.com/deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) | repository tree and 40 Markdown files | 596,881 |
| V18 | Mistral Vibe | [https://docs.mistral.ai/llms/vibe/code/llms-full.txt](https://docs.mistral.ai/llms/vibe/code/llms-full.txt) | `llms-full.txt`, read whole | 301,357 |
| V19 | Pi | [github.com/earendil-works/pi](https://github.com/earendil-works/pi) | repository tree and 40 Markdown files | 540,893 |
| V20 | ZCode | [https://zcode.z.ai/llms.txt](https://zcode.z.ai/llms.txt) | index and 12 linked pages | 185,246 |
| V21 | Kimi Code CLI | [https://moonshotai.github.io/kimi-cli/llms-full.txt](https://moonshotai.github.io/kimi-cli/llms-full.txt) | `llms-full.txt`, read whole | 529,718 |
| V22 | Qwen Code | [https://qwenlm.github.io/qwen-code-docs/llms.txt](https://qwenlm.github.io/qwen-code-docs/llms.txt) | index and 16 linked pages | 675,503 |
| V23 | mini-swe-agent | [github.com/SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) | repository tree and 40 Markdown files | 107,580 |
| V24 | Hermes Agent | [https://hermesagent.com/docs/llms-full.txt](https://hermesagent.com/docs/llms-full.txt) | `llms-full.txt`, read whole | 6,958,468 |
| V25 | Kilo Code | [https://kilo.ai/docs/llms.txt](https://kilo.ai/docs/llms.txt) | index and 60 linked pages | 2,626,942 |
| V26 | Oh My Pi | [https://omp.sh/llms-full.txt](https://omp.sh/llms-full.txt) | `llms-full.txt`, read whole | 707,717 |
| V27 | OpenHands | [https://docs.openhands.dev/llms-full.txt](https://docs.openhands.dev/llms-full.txt) | `llms-full.txt`, read whole | 3,506,339 |

## Earlier questions used

| Question | Used for |
|---|---|
| [001](../001-what-is-it-called/) | the 27 agents; `guidance_not_determined_by_items`, `managed_setting_wins` and `only_control_is_allowed_tools` from its formal model |
| [002](../002-what-are-the-parts/) | the nine effects that the eight dimensions follow; the `no-…` codes, from its settled coding of M6; section 2.6, a control holds only where it is consulted |

## Measurements made for this question

| # | What | File |
|---|---|---|
| M7 | For each of the 27 agents, a window count and up to six windows for each of eight dimensions of composition, from the agent's documentation; SHA-256 of every file read | [`data/composition-20261214.json`](data/composition-20261214.json) by [`scripts/composition.py`](../scripts/composition.py) |
| M7 coding | Each (agent, dimension) pair coded against a written codebook by two coders; coder A's file holds the order of scopes or the scope that wins, a verbatim quote, and the settled code with its reason for every disagreement | codebook [`scripts/codebook-composition.md`](../scripts/codebook-composition.md); coder A, settled [`data/composition-coded-20261214.tsv`](data/composition-coded-20261214.tsv); coder B [`data/composition-coder-b-20261214.tsv`](data/composition-coder-b-20261214.tsv); all by [`scripts/code_composition.py`](../scripts/code_composition.py) |

To rerun (from `research/agent-configuration`; the text is kept outside the repository):

```sh
python3 scripts/composition.py --out /tmp/m7.json --keep-text /tmp/m7-text
python3 scripts/code_composition.py sheet /tmp/m7.json 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv > /tmp/m7-sheet.jsonl
python3 scripts/code_composition.py code /tmp/m7-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m7-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_composition.py agree 003-how-do-the-parts-compose/data/composition-coded-20261214.tsv /tmp/m7-coder-b.tsv
python3 scripts/code_composition.py check 003-how-do-the-parts-compose/data/composition-coded-20261214.tsv /tmp/m7-sheet.jsonl /tmp/m7-text
```

Checking coder A's quotes needs the text of the same day: `check` compares them with the text kept by `--keep-text`,
so a rerun on a later day tests the quotes against the documentation as it is then.
