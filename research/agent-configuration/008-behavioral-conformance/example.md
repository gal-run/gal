# Which instructions get through?

[GAL · Agent Configuration Research · 008](README.md) · 15 December 2026

A rule can stay in the same file and disappear from a request. Try the links below to switch
between measured examples. Each file contains a different marker. You do not need an account
or a checkout to compare these tables.

## With an override

Start at the project root with `AGENTS.md`, `AGENTS.override.md` and `CLAUDE.md`. Follow the
marker in `AGENTS.md`. Codex and Pi select the override. The other four profiles keep the
original marker.

**[Remove the override](#without-an-override)** · [Try a nested folder](#nested-folder) · [Try one file](#one-file)

| Client profile | Markers in observed order |
|---|---|
| Codex CLI 0.177.4 | `AGENTS.override.md` |
| Pi 1.10.0 | `AGENTS.override.md` |
| Kimi CLI 1.52.0 | `AGENTS.md` |
| Mistral Vibe 3.2.3 (trusted) | `AGENTS.md` |
| OpenHands SDK 1.71.1 | `AGENTS.md` → `CLAUDE.md` |
| Gemini CLI Core 0.73.0 (AGENTS.md enabled) | `AGENTS.md` |

## Without an override

Keep the same working directory and both ordinary files. The original marker now appears
in every profile. OpenHands also includes the marker in `CLAUDE.md`.

**[Restore the override](#with-an-override)** · [Keep only CLAUDE.md](#one-file)

| Client profile | Markers in observed order |
|---|---|
| Codex CLI 0.177.4 | `AGENTS.md` |
| Pi 1.10.0 | `AGENTS.md` |
| Kimi CLI 1.52.0 | `AGENTS.md` |
| Mistral Vibe 3.2.3 (trusted) | `AGENTS.md` |
| OpenHands SDK 1.71.1 | `AGENTS.md` → `CLAUDE.md` |
| Gemini CLI Core 0.73.0 (AGENTS.md enabled) | `AGENTS.md` |

## One file

Leave only `CLAUDE.md` in the project root. Pi and OpenHands include its marker. The
filename here describes the input. Claude Code is outside this comparison.

**[Add AGENTS.md](#without-an-override)** · [Try nested files](#nested-folder)

| Client profile | Markers in observed order |
|---|---|
| Codex CLI 0.177.4 | None |
| Pi 1.10.0 | `CLAUDE.md` |
| Kimi CLI 1.52.0 | None |
| Mistral Vibe 3.2.3 (trusted) | None |
| OpenHands SDK 1.71.1 | `CLAUDE.md` |
| Gemini CLI Core 0.73.0 (AGENTS.md enabled) | None |

## Nested folder

Place the three root files above in both the root and `src/sample`. Add `src/AGENTS.md`.
Start in `src/sample`. Which local markers will remain if you move to `tests`?

**[Move to the sibling folder](#sibling-folder)** · [Return to the first layout](#with-an-override)

| Client profile | Markers in observed order |
|---|---|
| Codex CLI 0.177.4 | `AGENTS.override.md` → `src/AGENTS.md` → `src/sample/AGENTS.override.md` |
| Pi 1.10.0 | `AGENTS.override.md` → `src/AGENTS.md` → `src/sample/AGENTS.override.md` |
| Kimi CLI 1.52.0 | `AGENTS.md` → `src/AGENTS.md` → `src/sample/AGENTS.md` |
| Mistral Vibe 3.2.3 (trusted) | `AGENTS.md` → `src/AGENTS.md` → `src/sample/AGENTS.md` |
| OpenHands SDK 1.71.1 | `src/sample/AGENTS.md` → `src/sample/CLAUDE.md` |
| Gemini CLI Core 0.73.0 (AGENTS.md enabled) | `AGENTS.md` → `src/AGENTS.md` → `src/sample/AGENTS.md` |

## Sibling folder

Keep all seven files. Change only the working directory to `tests`. No profile now
includes a marker from `src/sample`.

**[Move back to src/sample](#nested-folder)** · [Return to the first layout](#with-an-override)

| Client profile | Markers in observed order |
|---|---|
| Codex CLI 0.177.4 | `AGENTS.override.md` |
| Pi 1.10.0 | `AGENTS.override.md` |
| Kimi CLI 1.52.0 | `AGENTS.md` |
| Mistral Vibe 3.2.3 (trusted) | `AGENTS.md` |
| OpenHands SDK 1.71.1 | `AGENTS.md` → `CLAUDE.md` |
| Gemini CLI Core 0.73.0 (AGENTS.md enabled) | `AGENTS.md` |

## Try another layout

From this study directory in a repository checkout, use Python 3.12 to look up any of
the 128 layouts in four working directories. Each name selects an entry in the public
data. The command does not open your instruction files, call an agent or send a request.

```sh
python3 -IB simulation/example.py --cwd src/sample AGENTS.md src/AGENTS.md src/sample/CLAUDE.md
```

Use `--help` for all seven names. Omitting the names selects the empty layout. To verify
this page against both recorded passes, run `python3 -IB simulation/example.py --check`.

## What the markers mean

For Codex the recorder observed the first assembled request. For the other five profiles
the study observed the loader or merged context. A marker only tells us that text was present
at the measured point. It cannot establish that a model followed an instruction or that
a release gate enforced it. The tables cover the short files and versions shown.

[Protocol](PROTOCOL.md) · [Recorded observations](data/observations-20261215.jsonl) ·
[Table generator](simulation/example.py) · [Limits and controls](README.md#replication-and-limits)
