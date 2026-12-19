# Union3 online verification record — 2026-11-10

The single authoritative provenance record for the Union3 fixtures,
referenced by `scripts/verify-union3-data.cjs`, the README, and PR
#2390's description. It supplements (does not replace) the offline
CI step `npm run verify:union3`.

## Context

- Date/time: 2026-11-10 12:39:19 Israel Standard Time (UTC+02:00)
- Host: a GAL Runtime workstation
- Node: `v24.21.0`
- Worktree branch: `feat/imagined-cosmos-sne` (PR #2390 round 6)
- Upstream: `CobayaSampler/sn_data` commit
  `61d96434cafc2770928322c38e5a750e686368ae`, path `Union3/`
- Pins: `UNION3_UPSTREAM` in `src/lib/physics/sne.ts`
  (`lcparam_full.txt` sha256 `a840fe71c606bda11b869dbfcacc21c0199a5dc393f3790d10a7b58de97deae7`;
  `mag_covmat.txt` sha256 `64c79abd24bf5154bc1e38ad0c031e31dd6247cdcc5ca930829698169809a146`)

## Command and output (verbatim)

```text
$ npm run verify:union3 -- --online

> imagined-cosmos@0.1.0 verify:union3
> node scripts/verify-union3-data.cjs --online

OK   lcparam_full.txt: sha256 matches pinned digest (downloaded)
OK   mag_covmat.txt: sha256 matches pinned digest (downloaded)
OK   all 22 points and 484 covariance entries identical to upstream.
```

Exit code: `0`
