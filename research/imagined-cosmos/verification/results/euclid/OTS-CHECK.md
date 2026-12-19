# Euclid pre-registration: OpenTimestamps upgrade and independent block check (21 Nov 2026)

Read-only on the stamped artifacts. The committed proof `whitepaper/prereg-euclid-dr1-v0-20261117.md.ots` and the note were NOT modified
(`cmp` against the pre-run copy: identical). The proof was upgraded on a COPY (`ots upgrade`, which contacts only the four calendars
recorded inside the proof and sends only the commitment), saved here as `prereg-euclid-dr1-v0-20261117.md.ots.upgraded`.

Note SHA-256 (from `ots info`): b7445c3ad1826d99fdb13c34feab129947a3df5b98c0adfee73e5b2b7f168523 = the stamped hash.

The upgraded copy adds four Bitcoin block attestations. `ots verify` was run with `--no-bitcoin` (no local node on the seat), which prints the
merkle root each block must have; those roots were compared with a public block explorer (only a block height was sent):

| block | merkle root in the proof | explorer merkle root | block time (UTC) |
|---|---|---|---|
| 976316 | `25429d19826075ffb9cf5e1f3231dd4552ae4c642512fa523ef142b5386b31e5` | equal | 2026-11-17 20:07 |
| 976320 | `f9594bb0eb768769e47eae76ca338caa54807978398b44406b7f0398431045b9` | equal | 2026-11-17 20:48 |
| 976325 | `34eee520504b5a921f8ee33a91f78993531e17e52e1d2c4fdeaffc1a20d36607` | equal | 2026-11-17 21:41 |
| 976355 | `c4f2b1e84821ebb154bcd44df8b9f56706e4aad84c801f30e147a7c7f7743011` | equal | 2026-11-18 00:59 |

The earliest attested block (976316, 2026-11-17 about 20:07 UTC) is after the signed tag's date (2026-11-17 17:32:08 UTC), as it must be.
What this establishes and what it does not: the note with this exact SHA-256 existed by that block; the explorer is a third party
(the check is "two independent parties agree", not a full-node verification); the founder has still not confirmed the signing key's
fingerprint (stated in `prereg/euclid-dr1-v0.stamp.md`). The stamp file says to commit the upgraded proof once the Bitcoin
attestation exists: that replacement is a one-line follow-up for the owner of the stamp and is **not done here**, to keep the stamped
target untouched.
