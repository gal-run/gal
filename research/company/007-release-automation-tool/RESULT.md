# Study 007 result: which open-source tool should publish a release to every platform we use (21 December 2026)

Registered in `prereg.md` (commit `1eca981df9bc`) before any candidate was read; amended once, before any phase B result, for the missing container runtime (`results-phase-a.md`). This file applies the decision rule
to what was measured. It is a result, not a decision to adopt: adopting a tool is a release with its own post.

## What was measured

| | OpenPost | Postiz | TryPost |
|---|---|---|---|
| Licence | AGPL-3.0-only | AGPL-3.0 | AGPL-3.0 |
| Target platforms with provider code (of 8) | 8 | 8 | 8 (static only) |
| Latest commit | 2026-12-21 | 2026-12-21 | 2026-12-21 |
| H2, draft through the HTTP API with a token, no browser | **pass** | **pass** | not run |
| H3, Hebrew stored and read back byte for byte | **pass** | **pass** | not run |
| H4, a draft state exists and API-created posts can land in it | **pass** (create always makes a draft) | **pass** (the caller chooses `draft`, `schedule` or `now`) | not run |
| H5, credentials from environment or files | environment and `*_FILE` | environment only | not run |
| What it needs to run | Postgres | Postgres, Redis, a Temporal server, Node | PHP 8.4 (not available on the seat) |

The harness's self-check passed for every run (baseline echo passes H2 and H3 and fails H4; the Unicode-normalising control fails H3). Mixpost (4 of 8) and n8n (non-OSI licence, 4 of 8) failed H1 in phase A.

## Decision rule applied

Among the candidates measured, both OpenPost and Postiz satisfy every hypothesis that could be measured, on the same platform count. The tie-breaks in order: licence (both AGPL-3.0, tie); a release in the last 90 days (both, tie);
smaller footprint: **OpenPost** (one server and Postgres) against Postiz (Postgres, Redis, Temporal, a 3.1 GB dependency tree and, for publishing, two more services). The rule selects **OpenPost** among the measured candidates.
The rule's intent that a person decides before anything is sent also favours it: a mistaken create call cannot publish.

## What this does not show (read before relying on it)

- **Two halves were not measured for any candidate:** the payload actually sent to a platform (H3), and that nothing is sent before an explicit publish (H4). Both need a connected platform that this seat cannot observe (reasons in `results-phase-b-openpost.md`). They need an environment where port 443 can be bound, or a patched build, which would be a different arm.
- TryPost was not run, so it is not ruled out; it matches on paper.
- Nothing here tests real platform behaviour (OAuth review for our developer apps, rate limits, X's suspension, accounts we do not have), platforms' terms on automated posting, or the e-mail, tag and CI/CD steps. Each is its own study.
- AGPL-3.0: the network clause matters only if we modify the tool and offer it to outside users. Running an unmodified copy for our own releases is the case assumed.

## Next studies this result opens (not started)

1. The real-provider arm for the chosen tool in an environment that can observe outbound calls (H3 and H4 halves).
2. Whether each platform permits the automated posting we intend (a legal-reading study).

## Added 22 December 2026

The two halves listed above as not measured were measured for OpenPost against a local recorder (`prereg-amendment-2.md`, `prereg-amendment-3.md`, `data/observed-20261222.json`).
The choice did not change. The current summary is `README.md`.
