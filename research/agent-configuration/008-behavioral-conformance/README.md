# 008. What reaches the client?

A repository can contain a rule that never appears in a request. Even when a client finds
the file, a byte limit can cut the clause. We measured the ordered text that survives,
then asked two native policy evaluators a separate question about conflicting rules.

[Try the override example](example.md) · [Protocol](PROTOCOL.md) · [Observations](data/observations-20261215.jsonl) ·
[Boundary probes](data/boundaries-20261215.json) · [Summary](data/summary-20261215.json)

## M40. Discovery

The fixture has seven possible sites. At the root, 0 is `AGENTS.md`, 1 is its override and
2 is `CLAUDE.md`. Site 3 is `src/AGENTS.md`. Sites 4, 5 and 6 repeat the root choices in
`src/sample`. A digit in the table denotes a marker observed from `src/sample`, in order.
The 128 layouts cover all subsets. The counts use the vector of readings from root, `src`,
`src/sample` and the parallel `tests` directory. A nonempty layout has a marker somewhere
in that vector. Two layout vectors are distinct if any of the four sequences differs.

| Profile and interface | Three ordinary files | All sites | Nonempty / 128 | Distinct vectors |
|---|---|---|---:|---:|
| Codex CLI 0.177.4, first request | 034 | 135 | 124 | 18 |
| Pi 1.10.0, project context loader | 034 | 135 | 127 | 32 |
| Kimi CLI 1.52.0, merged text | 034 | 034 | 112 | 8 |
| Mistral Vibe 3.2.3, trusted walk | 034 | 034 | 112 | 8 |
| OpenHands SDK 1.71.1, unconditional project skills | 4 | 46 | 124 | 32 |
| Gemini CLI Core 0.73.0, configured memory | 034 | 034 | 112 | 8 |

All primary profiles saw a lone root file at root and leaf. A lone leaf file reached no
sibling. Only Pi and OpenHands saw a lone root `CLAUDE.md`. Only Codex and Pi selected
the project override over the ordinary name. These agree with the anchor predictions.
Default Gemini ignored all seven sites and saw the `GEMINI.md` positive control. The
configured mode added `AGENTS.md` and retained the native name. This option matters when
comparing products. Codex 0.170.0 had the same marker sequences as 0.177.4 in all 532
observations per pass, with a model metadata warning in every older call. The recorder
returned a fixed acknowledgement. There was no live model decision in this study.

The five extra layouts add 20 observations per profile. In the long-file pair, one file
carries its ordinary marker followed by 40,000 filler bytes and terminal marker 8.
The lexical check renames `src` to `0src`. Neither this check nor the native-name pair
enters the 128-layout denominator.

| Leaf view | Long root and short leaf | Short root and long leaf | Three ordinary files under lexical change |
|---|---|---|---|
| Codex | 0 | 04 | 034 |
| Pi | 084 | 048 | 034 |
| Kimi | 04 | 4 | 034 |
| Vibe | 084 | 048 | 034 |
| OpenHands | 4 | 48 | 4 |
| Configured Gemini | 084 | 048 | 340 |

The configured Gemini observation changed order when the directory spelling changed.
Kimi and Vibe, indistinguishable on the 128 small layouts, separated on long input.
A marker at the start of a file cannot establish that its last clause survived.

### Follow-up on project overrides and the byte limit

The [Codex guide](https://developers.openai.com/codex/guides/agents-md/) describes
skipping empty files and a default combined 32 KiB limit. We separated the choice of
a filename from the inclusion of text. In eight additional 0.177.4 probes repeated twice,
an empty, space-only or blank-line project override hid the colocated ordinary file.
A nonempty override contributed its own marker. These measurements concern project
files only. For a 31,000-byte root and a 2,000-byte descendant, the diagnostic reported
1,768 bytes of the descendant and 32,770 bytes after assembly. With 32,767 root bytes
only one byte of the descendant was read. With 32,768 or 32,769 it was skipped.
The initial recorder rejected the extra diagnostic messages on the long fixture.
We added explicit handling of those diagnostics and repeated the measurement, keeping
the warnings. The extra eight probes are exploratory.

## M41. Rule decisions

Use the order allow, ask, deny from least to most restrictive. There are 120 nonempty
words of length at most four over these labels. Among them, 39 words admit three possible
one-rule extensions, giving 117 comparisons. A reversed word is counted for each original
word, including palindromes. For Gemini the priority ranks are distinct, so reversing
the word at fixed ranks also reverses which end has highest priority.

| Evaluator | Strictest / 120 | Decision changed by reversal / 120 | Weaker after extension / 117 | Stronger / 117 | No match |
|---|---:|---:|---:|---:|---|
| Codex 0.177.4 | 120 | 0 | 0 | 17 | No decision |
| Codex 0.170.0 | 120 | 0 | 0 | 17 | No decision |
| Gemini, highest rank last | 59 | 78 | 39 | 39 | Ask |
| Gemini, highest rank first | 59 | 78 | 0 | 0 | Ask |

For example, add allow after deny. Both Codex evaluators still returned deny. The Gemini
engine returned allow if the addition carried the higher priority. In the opposite rank
order it kept deny. The tested action was inert. Each result is a decision label from a
rule API. This cannot establish whether an operation would execute, prompt or be blocked
by another layer.

## Replication and limits

Across eight loader profiles, 8 × (512 + 20) = 4,256 paired observations agreed in the
two orders. All 4 × (120 + 1) = 484 policy pairs agreed. A separate reconstruction of
the pinned packages reproduced both passes and the extra project boundary observations.
The unit is a deterministic fixture. Repetition tests stability on this machine.
The five library interfaces omit full client startup, trust negotiation, model behavior
and other sources. The Codex recorder reaches the first assembled request only. No claim
about the frequency of these cases in real repositories follows.

Run the small offline checks from this directory with `bash check.sh` using Python 3.12.
[009](../009-configuration-equivalence/) analyzes the same observations independently.
For a fresh measurement, use an isolated Linux x86-64 machine with user namespaces,
Bubblewrap, Git, Python 3.12, uv, npm and Node 24.19.0. Supply two separate Linux
binary directories each containing `codex`, `codex-code-mode-host` and `codex-exec-server`
for 0.177.4 and 0.170.0. The exact digests of both sets, Node and seven loader inputs
are in [collect.py](study/collect.py). Use new directories for the lab and output.

```sh
python3 -IB study/prepare.py --download "$LAB"
python3 -IB study/repeat.py "$LAB" "$OUT" "$BIN_01774" "$BIN_01700" --workers 4
```

Preparation downloads the pinned sample file, integrity-locked npm packages with install
scripts disabled, hashed Python wheels and a single checked module from a source archive.
The observer has a fresh home and no external network route. The Codex recorder uses
loopback inside that namespace. Replay also verifies the renamed layouts from 009. No
credentials or provider subscription are needed. The package entry points live in
[inside.py](study/inside.py) and [observe.mjs](study/observe.mjs). Changing an entry point
or a pinned binary creates a new experiment.
