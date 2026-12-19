# DESI DR2 online verification record — 2026-11-10

Manual upstream-byte check for the committed DESI DR2 fixtures.
This supplements (does not replace) the offline CI step
`npm run verify:desi`, which verifies the same pinned digests
without network access.

## Context

- Date/time: 2026-11-10 10:26:20 Israel Standard Time (UTC+02:00)
- Host: a GAL Runtime workstation
- Node: `v24.21.0`
- Worktree branch: `feat/imagined-cosmos-dr2-bao` (PR #2385 round 6)
- Upstream: `CobayaSampler/bao_data` commit
  `bb0c1c9009dc76d1391300e169e8df38fd1096db`, path `desi_bao_dr2/`
- Pins: `tests/fixtures/desi-manifest.json`

## Command and output

```text
$ npm run verify:desi -- --online

> imagined-cosmos@0.1.0 verify:desi
> node scripts/verify-desi-data.cjs --online

OK mean fixture sha256 9ac154ab583c…
OK cov fixture sha256 252a143274c8…
OK mean fixture byte-identical to upstream@bb0c1c90
OK cov fixture byte-identical to upstream@bb0c1c90
DESI provenance verified (offline pins + upstream bytes)
```

Exit code: `0`
