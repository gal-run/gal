# Online fixture verification record — 2026-11-10

This record makes the manual upstream-byte checks cited by the
whitepaper digest guard traceable. It is evidence about the pinned
fixture bytes and digests; it does not replace the offline CI steps
(`npm run verify:desi` and `npm run verify:union3`).

## Context

- Date/time: 2026-11-10 10:01:05 Israel Standard Time (UTC+02:00)
- Host: a GAL Runtime workstation
- Node: `v24.21.0`
- Worktree branch: `feat/imagined-cosmos-whitepaper` (PR #2391; run at round 5, fixtures unchanged since)
- DESI upstream: `CobayaSampler/bao_data` commit
  `bb0c1c9009dc76d1391300e169e8df38fd1096db`, path `desi_bao_dr2/`
- Union3 upstream: `CobayaSampler/sn_data` commit
  `61d96434cafc2770928322c38e5a750e686368ae`, path `Union3/`

The DESI verifier itself prints 12-hex digest prefixes followed by
an ellipsis — those ellipses below are the script's own output, not
trimming by this record. Full pinned digests:
`desi_gaussian_bao_ALL_GCcomb_mean.txt` `9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585`;
`desi_gaussian_bao_ALL_GCcomb_cov.txt` `252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509`;
Union3 `lcparam_full.txt` `a840fe71c606bda11b869dbfcacc21c0199a5dc393f3790d10a7b58de97deae7`;
`mag_covmat.txt` `64c79abd24bf5154bc1e38ad0c031e31dd6247cdcc5ca930829698169809a146`.
Per-dataset records also live at
`tests/fixtures/desi-online-verification-2026-11-10.md` and
`tests/fixtures/union3-online-verification-2026-11-10.md`.

## DESI DR2

Command:

```text
$ npm run verify:desi -- --online
```

Output:

```text
> imagined-cosmos@0.1.0 verify:desi
> node scripts/verify-desi-data.cjs --online

OK mean fixture sha256 9ac154ab583c…
OK cov fixture sha256 252a143274c8…
OK mean fixture byte-identical to upstream@bb0c1c90
OK cov fixture byte-identical to upstream@bb0c1c90
DESI provenance verified (offline pins + upstream bytes)
```

Exit code: `0`

## Union3

Command:

```text
$ npm run verify:union3 -- --online
```

Output:

```text
> imagined-cosmos@0.1.0 verify:union3
> node scripts/verify-union3-data.cjs --online

OK   lcparam_full.txt: sha256 matches pinned digest (downloaded)
OK   mag_covmat.txt: sha256 matches pinned digest (downloaded)
OK   all 22 points and 484 covariance entries identical to upstream.
```

Exit code: `0`
