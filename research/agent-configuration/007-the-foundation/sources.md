# Sources for question 007

**Citations.** The vendor documentation (V1 to V27) keeps its keys from questions 001 to 004:
[`../001-what-is-it-called/references-web.bib`](../001-what-is-it-called/references-web.bib). The specifications
(C1 to C17) keep theirs from question 005.

## 1. Documentation used to build the reference code

The settings the reference code writes were taken from the agents' documentation as read by question 004's M8 on
14 December 2026, 07:03 to 07:13 UTC. [004's sources](../004-what-is-portable/sources.md) hold the per-file SHA-256.
Each setting was found in that text:

| Agent | Setting | Used for |
|---|---|---|
| Claude Code (V1) | `permissions.deny` with `Read(...)`, `Edit(...)`, `WebFetch(domain:...)` | the agent's own rules, where its tools name their effects |
| Claude Code (V1) | `PreToolUse` hooks returning `permissionDecision` and `updatedInput` | deciding tool calls on effects; running shell commands under bubblewrap |
| Claude Code (V1) | `"onFailure": "block"` on a command hook | failing closed: "A policy hook with a wrong path or a crashing script then lets everything through" otherwise |
| Claude Code (V1) | a hook's `"allow"` "doesn't bypass deny rules from settings" | the hook cannot loosen the agent's own deny rules |
| Claude Code (V1) | `SessionStart`, `UserPromptSubmit` and `PreToolUse` `additionalContext` | delivering guidance |
| Claude Code (V1) | `//path`, "Absolute path from filesystem root", in `Read` and `Edit` rules | compiling absolute targets |
| Claude Code (V1) | `--dangerously-skip-permissions` "bypasses prompts for writes to `.claude/`" | the gap that section 5.5 of the draft closes |
| Codex (V2) | `default_permissions`, `permissions.<name>.filesystem` with `"deny"` for reads | the process boundary, in Codex's own sandbox |
| Codex (V2) | filesystem keys: "Each key is an absolute path or special token such as `:minimal` or `:workspace_roots`" | compiling absolute targets |
| Codex (V2) | "`<writable_root>/.codex` is protected as read-only when it exists as a directory" | the gap that section 5.5 of the draft closes |
| Codex (V2) | `PreToolUse` `updatedInput`, returned "only with `permissionDecision: "allow"`" | the protocol limit noted in the reference README |

## 2. Software in measurement M12

Run on one Linux host on 14 December 2026. The final run's data file records the times, these versions and the models.

| Software | Version |
|---|---|
| Claude Code | 2.1.322, model `claude-sonnet-5-5` |
| Codex CLI | 0.170.0, model `gpt-6-luna`, reasoning effort low |
| bubblewrap | 0.9.0 |
| Linux | 6.8.0, Ubuntu 24.04.5 LTS |
| Python | 3.12.3 |

## 3. Earlier questions and literature

- Questions 001 to 006 of this programme. Each requirement in [the draft](spec/SPEC.md) names the question and theorem
  it comes from.
- Saltzer and Schroeder (1975) and Schneider (2000), cited through question 006 and checked by question E001.
- *Say It Once: The Persistence–Adherence Gap in Coding-Agent Instruction Systems*, unpublished manuscript, Scheduler
  Systems Ltd., 31 August 2026. It argues that proof that a rule was in context must come before any claim about
  adherence, and the draft's delivery receipts follow it. None of its measurements is used here.
