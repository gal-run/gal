# Phase B results, candidate 1: OpenPost (21 December 2026, 22:07 IST)

Candidate: OpenPost `fae012c` (2026-12-21), AGPL-3.0-only, Go server plus Postgres. Built from `apps/server` with the toolchain its `go.mod` pins (Go 1.27.5, fetched
by Go itself), run natively on the seat (no container runtime exists there; see the amendment in `results-phase-a.md`) against Postgres 16.15, selfhost edition, no
licence key, no real platform credentials. Harness: `harness/harness.py` (stdlib Python), run against the candidate through its documented HTTP API with a bearer token.

## Two build deviations (recorded so nobody reads these results as a test of the web interface)

1. The server embeds its web front end from `cmd/openpost/public/`. That folder is not in the source, so it was built API-only with a one-line placeholder page and a
   one-route manifest (`{"schema_version":1,"routes":["/"]}`), which the server's own loader requires. No front-end behaviour was tested.
2. The Go build cache and a Debian-package Postgres needed local library paths. No source file of the candidate was changed.

## Harness self-check (before any tool result was trusted)

- First run: **the self-check failed.** The negative control for H3 (a service that normalises Unicode on storage) did not fail the Hebrew-with-combining-points
  test, because my test string was already in canonical order, so normalising did not change it and the control was blind. Fixed by using a string with the marks out
  of canonical order (shin, shin dot, patah) plus a decomposed Latin letter, and the harness now asserts at start-up that NFC changes the string.
- Second run: baseline echo service passes H2 and H3 and fails H4 as it must; the normalising control fails H3 on the combining-points text and so is flagged. Self-check passed.

## Results (what was measured)

| Hypothesis | Result | Evidence |
|---|---|---|
| H1, licence | **AGPL-3.0-only**, OSI-approved; the API, token creation and drafts all worked on the selfhost edition with no licence key, so no paid tier held them for what we used | repository root; this run |
| H1, platforms | 8 of 8 target platforms have adapters (phase A) | `results-phase-a.md` |
| H2, from CI, no browser | **pass.** Login, an API token (scope `api:write`), and `POST /api/v1/publications` created drafts with a bearer token and an `Idempotency-Key`; one draft was created from a text file | harness, 3 creates, all 201 |
| H3, Hebrew survives storage | **pass.** Both test strings read back identical as strings and as UTF-8 bytes, including marks out of canonical order and a decomposed Latin letter | harness; the normalising control fails the same check |
| H4, draft state | **pass for the state itself.** API-created posts have `status: "draft"`, `creation_source: "api"`, `revision: 1` | harness |
| H5, secrets | **partial, from source, not run.** Every configuration key has a `*_FILE` companion and a direct or `_FILE` value is authoritative over values stored in the database, so app-level credentials and keys can come from files. Per-account tokens from the connect flow are stored encrypted in its database | `internal/config/config.go` |

## What could NOT be measured here, and why

- **H3, the outbound payload at a provider adapter** and **H4, "nothing is sent until publish"**: both need a connected provider that this seat can observe. Every route to
  a local stand-in was checked and is closed for an unmodified build: custom-server providers (Mastodon family) must be `https` on port 443 and the seat cannot bind 443
  without root (unprivileged user namespaces are disabled); Bluesky servers are found by real DNS lookups; Discord webhooks are locked to discord.com; and the built-in
  provider named `devnull` is a real network (dev-null.sh), not a sink, so it was not used. A stub Mastodon server and a local certificate were built and the connect step
  was tried (it refused `http`, then a custom port); the stub is not part of the results.
- These two halves need either an environment where port 443 can be bound or a patched build, which would be a different arm of the study.

## Not yet decided

The decision rule needs all candidates measured (Postiz and TryPost next). One result is not a decision.
