# Timestamp record: pre-registration draft v0 (Euclid DR1 cosmology release)

Note: `whitepaper/prereg-euclid-dr1-v0-20261117.md`
SHA-256 of the note: `b7445c3ad1826d99fdb13c34feab129947a3df5b98c0adfee73e5b2b7f168523`

| Evidence | Value |
|---|---|
| Signed git tag | `prereg/euclid-dr1-v0` (annotated, SSH signature, namespace `git`), tag object `d5c4eb07eec9ed44efd65930e52413d0c19011ef`, points to commit `fe1f59a99c955ad0b9fff21f99d3cd3190428e9c` |
| Tagger date in the tag | 2026-11-17 17:32:08 UTC = 19:32:08 IST (+0200) |
| Signer | `gal-research-agent`, ED25519, fingerprint `SHA256:LtojX+Jt3nvCeVrTEn0GUw3lRcwUDQMAcSu5fSwovkQ`; public key in `prereg/allowed_signers`; the private key stays on the host, outside the repository |
| OpenTimestamps proof | `whitepaper/prereg-euclid-dr1-v0-20261117.md.ots`, submitted 2026-11-17 19:32 IST to four calendars (a.pool.opentimestamps.org, b.pool.opentimestamps.org, a.pool.eternitywall.com, ots.btc.catallaxy.com); only the hash was sent |
| State of the proof | **Pending**: calendar attestations only. The Bitcoin attestation follows within hours; run `ots upgrade whitepaper/prereg-euclid-dr1-v0-20261117.md.ots` after that and commit the upgraded file. Until then the proof is as strong as the calendars' word, no stronger |

## Verify

```bash
pip install opentimestamps-client
scripts/prereg-stamp.sh whitepaper/prereg-euclid-dr1-v0-20261117.md prereg/euclid-dr1-v0 unused verify
# prints: Good "git" signature for gal-research-agent ..., the note hash inside the tag against the file on disk, and the OTS proof
```
Without the script: `git -c gpg.ssh.allowedSignersFile=prereg/allowed_signers tag -v prereg/euclid-dr1-v0`, then
`sha256sum whitepaper/prereg-euclid-dr1-v0-20261117.md` against the hash above, then `ots verify whitepaper/prereg-euclid-dr1-v0-20261117.md.ots`.

## What this does and does not establish

- It establishes that a note with exactly this SHA-256 existed by the time of the OpenTimestamps attestation (once Bitcoin-confirmed) and
  that the key `SHA256:LtojX+...` signed a tag naming it. It does not establish who holds the key: the key was created by the research agent on
  2026-11-17 for this purpose, and the founder has not yet confirmed the fingerprint. Confirming it (one line, in his own words, recorded
  next to this file) turns the signature into a statement of the founder's seat.
- The note's header says "drafted about 19:35 IST"; the stamp, 19:32:08 IST, is the authoritative time and the header time is the author's
  estimate. The note is not edited to correct it, because any edit changes the hash.
- v0 is a draft. A changed prediction or rule gets a new tag (`prereg/euclid-dr1-v1`) and a new proof; v0 stays as the earliest stamped
  statement. No Euclid cosmology product existed at the time of stamping (the release is expected June 2027; the date is unconfirmed).
- The repository is private and nothing was published: only the hash left the machine.
