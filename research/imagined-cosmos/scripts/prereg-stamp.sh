#!/usr/bin/env bash
# Timestamp a pre-registration note so its date cannot be disputed: a signed git tag (SSH signature, namespace "git")
# plus an OpenTimestamps proof of the note's SHA-256. Only the hash leaves the machine (to the OTS calendar servers);
# nothing is published and the repository stays private.
#
#   scripts/prereg-stamp.sh NOTE TAG KEYFILE [verify]
#
# NOTE     the note to stamp, relative to research/imagined-cosmos (it must already be committed)
# TAG      the signed tag to create, for example prereg/euclid-dr1-v0
# KEYFILE  the SSH private key used for signing (kept outside the repository; its public half is in prereg/allowed_signers)
# verify   instead of stamping, verify the tag signature and the OpenTimestamps proof
#
# Needs: git >= 2.34, ssh-keygen, `ots` (pip install opentimestamps-client).
set -euo pipefail

note="${1:?note path}"; tag="${2:?tag}"; key="${3:?ssh key file}"; mode="${4:-stamp}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
signers="$root/prereg/allowed_signers"

if [[ "$mode" == "verify" ]]; then
  git -c gpg.ssh.allowedSignersFile="$signers" tag -v "$tag"
  tagsum="$(git show "$tag:research/imagined-cosmos/$note" | sha256sum | cut -d' ' -f1)"
  cursum="$(sha256sum "$note" | cut -d' ' -f1)"
  echo "note in the signed tag: $tagsum"; echo "note on disk:            $cursum"
  [[ "$tagsum" == "$cursum" ]] || echo "WARNING: the note on disk differs from the tagged version"
  ots info "${note}.ots"
  ots verify "${note}.ots" 2>&1 || echo "(a pending attestation verifies once the Bitcoin block is out; run 'ots upgrade ${note}.ots' later)"
  exit 0
fi

git diff --quiet -- "$note" && git diff --cached --quiet -- "$note" || { echo "commit the note first"; exit 1; }
sum="$(sha256sum "$note" | cut -d' ' -f1)"
echo "note sha256: $sum"
git -c gpg.format=ssh -c user.signingkey="$key" tag -s "$tag" -m "Pre-registration: $note (sha256 $sum)"
ots stamp "$note"            # writes ${note}.ots; calendar attestation first, Bitcoin attestation after confirmation
echo "tag $tag signed; proof ${note}.ots written (run 'ots upgrade ${note}.ots' after a few hours)"
