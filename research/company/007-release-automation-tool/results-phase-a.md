# Phase A results (static, from each repository's own files): 21 December 2026

Registered in `prereg.md` (commit 1eca981df9bc) before any candidate was read. Everything below is counted by script from a blobless depth-1 clone of each
repository's default branch on 21 December 2026 (head and date in the table). No candidate was run. This phase tests only the repository half of H1
and facts that bear on H5.

## Amendment to the method (dated, before any phase B result)

The preregistration says each candidate runs "in a container". The seat has no container runtime (no Podman, no Docker). Phase B therefore runs each candidate
natively on the seat with Go 1.26.11, Postgres 16.15 and Node 24.19 from the user's home folder, every platform adapter stubbed, no real credentials. Redis is not
installed; a candidate that needs it is run with a Redis from the user's home folder or reported as "not runnable here". Hypotheses, controls and the decision
rule are unchanged.

## Table

| Candidate | Head | Licence text in the repository root | Our 8 platforms with provider code | Notes |
|---|---|---|---|---|
| Postiz | 98d02c1, 2026-12-21 | GNU AGPL-3.0 | 8 of 8 (`linkedin`, `facebook`, `instagram`, `bluesky`, `x`, `threads`, `tiktok`, `youtube`; 36 providers in all) | passes the repository half of H1 |
| TryPost | a4eb1d1, 2026-12-21 | GNU AGPL-3.0 | 8 of 8 (15 publishers in all) | passes the repository half of H1 |
| OpenPost | fae012c, 2026-12-21 | GNU AGPL-3.0 | 8 of 8 (`internal/platform/<name>.go`) | passes the repository half of H1; Go, single server |
| Mixpost | 41f3dcc, 2026-12-18 | GNU AGPL-3.0 | 4 of 8 (provider code for Bluesky, Mastodon, Meta, Pixelfed, Twitter; the other platforms appear only as icons) | **fails H1** (fewer than 6) |
| n8n (arm 2) | d3f5889, 2026-12-21 | "Portions of this software are licensed as follows" (a source-available licence plus an enterprise licence; not an OSI licence) | 4 of 8 (LinkedIn, Facebook, X/Twitter, YouTube nodes; no Instagram, Bluesky, Threads or TikTok) | **fails H1** (licence and count) |
| Activepieces (arm 2) | 9fac8f0, 2026-12-21 | MIT for the community part, a separate enterprise licence for the rest | 6 of 8 (`linkedin`, `facebook-pages`, `instagram-business`, `bluesky`, `twitter`, `youtube`; no Threads, no TikTok) | workflow tool; meets the count only as a workflow arm |

OpenQuok was named by a search result and no repository address was verified, so it is **not evaluated** in this phase.

## What the search results got wrong (they were names only, as registered)

Two listicles reported Mixpost Lite and OpenPost as MIT. Both repositories carry the AGPL-3.0 text. A third claim, that Mixpost's API is a paid Pro feature, is
consistent with the repository containing provider code for only part of the platform list, but this phase did not test it.

## What is not tested yet

The "no paid tier holds the API" half of H1, and H2 to H5 for every candidate. The AGPL-3.0 network clause is a question for the licence reading only if we
modify and offer the tool to outside users; running an unmodified copy for our own releases is the case we expect.

## Next (phase B)

OpenPost first (a Go server, runnable here today), then Postiz, then TryPost, each against the harness (baseline echo service, the two negative controls).
