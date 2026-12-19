#!/usr/bin/env python3
"""Data verdict for the Euclid pre-registration: read-only on the stamped note and its proof.
1. SHA-256 of the note equals the stamped hash (stamp.md and tolerances.euclid.note_sha256).
2. The signed tag prereg/euclid-dr1-v0 verifies against prereg/allowed_signers (ssh signature) and points at the pinned commit.
3. The decision-rule constants in the note equal the pinned ones, and the note's stated probabilities are recomputed.
4. OpenTimestamps: `ots info` on the committed proof; an upgrade is attempted on a COPY. Only calendar (pending) attestations
   -> data verdict `pending` (the stamp itself is intact; the Bitcoin anchor is not yet attached). A Bitcoin attestation
   found on the copy is reported with the block, and the committed proof is left untouched.
"""
from __future__ import annotations

import math
import os
import re
import shutil
import tempfile

from _common import guarded, run, sha256_file, which


def main(ctx) -> None:
    T = ctx.tol["euclid"]
    repo = ctx.repo
    note = os.path.join(repo, "whitepaper", "prereg-euclid-dr1-v0-20261117.md")
    proof = note + ".ots"
    ev: dict = {}
    problems: list[str] = []
    # 1 note hash
    h = sha256_file(note)
    ev["note_sha256"] = h
    stamp = open(os.path.join(repo, "prereg", "euclid-dr1-v0.stamp.md"), encoding="utf8").read()
    if h != T["note_sha256"] or T["note_sha256"] not in stamp:
        problems.append("note hash differs from the stamped hash")
    # 2 signed tag
    git = ["git", "-C", repo]
    signers = os.path.join(repo, "prereg", "allowed_signers")
    tag = T["tag"]
    have = run(git + ["rev-parse", "--verify", "-q", f"refs/tags/{tag}"], timeout=60)
    if have["code"] != 0:
        run(git + ["fetch", "--no-tags", "origin", f"+refs/tags/{tag}:refs/tags/{tag}"], timeout=300)
        have = run(git + ["rev-parse", "--verify", "-q", f"refs/tags/{tag}"], timeout=60)
    if have["code"] != 0:
        problems.append(f"tag {tag} not available locally or from origin")
    else:
        tagobj = have["out"].strip()
        target = run(git + ["rev-parse", f"{tag}^{{}}"], timeout=60)["out"].strip()
        v = run(git + ["-c", f"gpg.ssh.allowedSignersFile={signers}", "tag", "-v", tag], timeout=120)
        vt = (v["out"] + v["err"])
        ev.update({"tag_object": tagobj, "tag_target": target, "tag_verify_exit": v["code"], "tag_verify": vt.strip().splitlines()[:6]})
        if tagobj != T["tag_object"] or target != T["tag_target_commit"]:
            problems.append("tag object or target differs from the pinned ones")
        if v["code"] != 0 or "Good \"git\" signature" not in vt or T["signer_fingerprint"] not in vt:
            problems.append("tag signature did not verify against the pinned signer")
        # the tagged note equals the note on disk
        tagged = run(git + ["show", f"{tag}:research/imagined-cosmos/whitepaper/prereg-euclid-dr1-v0-20261117.md"], timeout=60)
        import hashlib
        if hashlib.sha256(tagged["out"].encode("utf8")).hexdigest() != h:
            problems.append("note on disk differs from the note in the signed tag")
    # 3 decision rule constants + recomputed probabilities
    text = open(note, encoding="utf8").read()
    R = T["decision_rule"]
    checks = {"11.83": R["h0_falsified_d2_lambda_ge"], "6.18": R["h1_falsified_d2_d_ge"]}
    for s, val in checks.items():
        if s not in text:
            problems.append(f"constant {s} not in the note")
    if not re.search(r"T\s*≤\s*−6", text) or not re.search(r"T\s*≥\s*\+6", text) or not re.search(r"s²\s*≥\s*4", text):
        problems.append("T <= -6 / T >= +6 / s^2 >= 4 not found in the note")
    p1 = math.exp(-R["p1_d2_lambda_lt"] / 2)  # P(chi2_2dof >= 6.18)
    p3 = math.exp(-R["h0_falsified_d2_lambda_ge"] / 2)
    Phi = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))  # noqa: E731
    pT = {s: Phi(-s / 2) for s in (2, 4, 6)}
    ev["recomputed"] = {"P(P1 fails) %": round(100 * p1, 2), "P(d2 >= 11.83) %": round(100 * p3, 2), "P(T<0) at s=2,4,6 %": {k: round(100 * v, 2) for k, v in pT.items()}}
    note_claims = {"P(P1 fails) %": (4.6, round(100 * p1, 1)), "P(d2 >= 11.83) %": (0.27, round(100 * p3, 2)), "P(T<0) s=2 %": (16, round(100 * pT[2])), "s=4 %": (2.3, round(100 * pT[4], 1)), "s=6 %": (0.1, round(100 * pT[6], 1))}
    for k, (want, got) in note_claims.items():
        if abs(want - got) > 1e-9:
            problems.append(f"note states {want} for {k}, recomputed {got}")
    # 4 OpenTimestamps
    ots = which("ots", "IC_OTS")
    status = "not-checked"
    if not ots:
        ev["ots"] = "ots client not found"
        status = "unavailable"
    else:
        info = run([ots, "info", proof], timeout=120)
        txt = info["out"] + info["err"]
        ev["ots_info_hash_matches_note"] = h in txt
        pend = re.findall(r"PendingAttestation\('([^']+)'\)", txt)
        btc = re.findall(r"BitcoinBlockHeaderAttestation\((\d+)\)", txt)
        ev["ots_committed_proof"] = {"pending_calendars": pend, "bitcoin_blocks": btc}
        if h not in txt:
            problems.append("OpenTimestamps proof is not for the note's hash")
        status = "bitcoin-attested" if btc else ("pending" if pend else "no-attestation")
        if not btc:
            tmp = tempfile.mkdtemp(prefix="ic-ots-")
            cp = os.path.join(tmp, "copy.md.ots")
            shutil.copyfile(proof, cp)
            up = run([ots, "upgrade", cp], timeout=300)
            ev["ots_upgrade_attempt_on_copy"] = {"exit": up["code"], "output": (up["out"] + up["err"]).strip()[-600:]}
            info2 = run([ots, "info", cp], timeout=120)
            btc2 = re.findall(r"BitcoinBlockHeaderAttestation\((\d+)\)", info2["out"] + info2["err"])
            if btc2:
                ev["ots_bitcoin_blocks_after_upgrade_on_copy"] = btc2
                status = "bitcoin-attestable (upgrade on a copy succeeded; the committed proof file is unchanged and still pending)"
                # keep the upgraded COPY as evidence next to the verdicts; the stamped proof is not replaced by this adapter
                keep_dir = os.path.join(os.path.dirname(os.path.dirname(ctx.out)), "euclid")
                os.makedirs(keep_dir, exist_ok=True)
                kept = os.path.join(keep_dir, os.path.basename(proof) + ".upgraded")
                shutil.copyfile(cp, kept)
                ev["ots_upgraded_copy"] = {"file": os.path.relpath(kept, ctx.root), "sha256": sha256_file(kept)}
            shutil.rmtree(tmp, ignore_errors=True)
    ev["ots_status"] = status
    ev["summary"] = f"note hash intact; tag {'verified' if not any('tag' in p for p in problems) else 'NOT verified'}; rule constants {'intact' if not any('constant' in p or 'T <=' in p or 'note states' in p for p in problems) else 'CHANGED'}; OpenTimestamps: {status}"
    if problems:
        ev["problems"] = problems
        ctx.finish({"data": "unreproduced", "evidence": ev})
    elif status.startswith("bitcoin-attested"):
        ctx.finish({"data": "reproduced", "evidence": ev})
    else:
        ctx.finish({"data": "pending", "evidence": ev})


if __name__ == "__main__":
    guarded(main)
