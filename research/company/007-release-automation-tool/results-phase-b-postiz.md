# Phase B results, candidate 2: Postiz (21 December 2026, 22:16 IST)

Candidate: Postiz `98d02c1` (2026-12-21), AGPL-3.0, a Node and Nest monorepo. Backend built and run natively on the seat; harness `harness/harness.py` (same file, same
self-check as for OpenPost: baseline passes H2 and H3 and fails H4, normalising control fails H3; all true before this result was read).

## What it took to run (a real operating cost, so it is a result)

Postgres, **Redis**, and a **Temporal workflow server**. The backend refused to start without Temporal (`No connection established ... 127.0.0.1:7233`), which
OpenPost never needed (Postgres only). Redis 7.0.15 came from an unpacked Debian package, Temporal from the project's official development server (one binary, SQLite store).
The repository pins Node 22.24.0 and the seat has Node 24.19.0: install and build worked with the engine check relaxed. Only the backend was built and run; the front end,
the orchestrator (the Temporal worker that actually publishes) and the cron service were not, so **no publish path was exercised**.

## Deviations (so nobody reads this as a test of the web interface or of publishing)

1. Backend only; no front end, no orchestrator, no workers.
2. **The account was inserted by SQL.** Connecting an account goes through the platform, which cannot be reached here, so one `Integration` row (provider `bluesky`, a fake token)
   was inserted into the test database, and the public API then listed it. The tool's own code encrypts a token when it stores one; this row bypasses that, so nothing
   here says anything about token storage.
3. The API key was read from the `Organization` table of the test database (the tool shows it in its settings page, which was not built).

## Results

| Hypothesis | Result | Evidence |
|---|---|---|
| H1, licence | **AGPL-3.0**, OSI-approved; the public API, the API key and drafts worked in the repository as shipped, with no licence key | root licence text; this run |
| H1, platforms | 8 of 8 target platforms have providers (36 in all) | `results-phase-a.md` |
| H2, from CI, no browser | **pass.** `POST /public/v1/posts` with the key in the `Authorization` header created drafts (201); one from a text file | harness |
| H3, Hebrew survives | **pass.** Both test strings came back identical as text and as UTF-8 bytes through the API list call, including combining marks out of canonical order | harness; the same control fails the check |
| H4, draft state | **pass for the state.** API-created drafts are stored with state `DRAFT` | harness; database row |
| H5, secrets | **env only, from source.** The source reads configuration from plain environment variables (no `*_FILE` companions: zero files handle them), so a process can be started with values injected by Vault, but they cannot be mounted as files. Account tokens are encrypted by its repository code on save | source search; not run end to end |

## A difference that matters for a release pipeline (measured, not scored)

The create call takes `type` = `draft`, `schedule`, `now` or `update`, chosen by the caller. A script that sets `now`, or leaves a wrong default, publishes immediately with the same key.
OpenPost's create call always makes a draft and publishing is a separate call that carries the draft's revision number. H4 as registered asks only that a draft state exists and that
API-created posts can land in it, so both pass; the decision rule's "a person decides" intent favours the tool where a mistaken create cannot send.

## Not measured

Same as OpenPost: the payload sent to a platform, and "nothing is sent until publish" (no connected platform, and the publishing worker was not built).
