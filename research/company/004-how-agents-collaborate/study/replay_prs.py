#!/usr/bin/env python3
"""Measure hypothesis H6 of study 004: can a list-and-patch record hold what a pull request holds?

  python3 -I study/replay_prs.py STORE_DIR OUT.json [--repo galvc/enterprise] [--prs 100]

Takes the last N merged pull requests of a GAL VC repository (read-only, through `galvc api`), re-expresses each as a patch
series, and stores the messages in a git repository laid out as public-inbox lays out a list: one commit for each message,
the message in a file named `m`. A series is a cover letter (the pull request's description, `[PATCH 0/k]`), one message for
each commit (`[PATCH i/k]`, the commit's message), and one message for each comment or review with text, a reply to the cover
letter. Diffs are not stored: H6 is about what a pull request holds as text.

It then reads the store back, parses every message, follows `In-Reply-To`, and checks, for each pull request:
  * the description is the cover letter's body, byte for byte after trailing newlines are trimmed;
  * every comment and review text is a message, with the same text, a reply to that series' cover letter.
H6a is the share of descriptions and comments found that way. H6b compares the store's size, the larger of the bytes of its
message files and the size of its packed repository, with the bytes of the text it was made from.

STORE_DIR must not be inside a public repository: the text of a closed repository's pull requests is copied into it. The output
file holds counts and ratios only. Standard library only; needs git and, for the API, the `galvc` command.
"""
from __future__ import annotations

import argparse
import datetime
import email.utils
import json
import os
import re
import subprocess
import sys
import time
from email import message_from_string

THRESHOLDS = {"H6a": 0.95, "H6b_max_ratio": 3.0}
DOMAIN = "vc.gal.run"


# ---- the forge (replaced by a fake in the tests) ----
class Galvc:
    def __init__(self, repo: str, delay: float = 0.3):
        self.repo, self.delay, self.calls = repo, delay, 0

    def get(self, endpoint: str):
        if self.calls:
            time.sleep(self.delay)
        self.calls += 1
        done = subprocess.run(["galvc", "api", f"repos/{self.repo}/{endpoint}"], capture_output=True, text=True, check=True)
        return json.loads("\n".join(l for l in done.stdout.splitlines() if "vault token" not in l))

    def merged_prs(self, n: int) -> list[dict]:
        out, page = [], 1
        while len(out) < n and page <= 12:
            batch = self.get(f"pulls?state=closed&sort=recentupdate&limit=50&page={page}")
            if not batch:
                break
            out += [p for p in batch if p.get("merged")]
            page += 1
        out.sort(key=lambda p: p.get("merged_at") or "", reverse=True)
        return out[:n]

    def comments(self, n: int) -> list[dict]:
        return self.get(f"issues/{n}/comments")

    def reviews(self, n: int) -> list[dict]:
        return self.get(f"pulls/{n}/reviews")

    def commits(self, n: int) -> list[dict]:
        return self.get(f"pulls/{n}/commits")


# ---- the series ----
def mid(kind: str, n: int, k=None) -> str:
    return f"<pr{n}-{kind}{'' if k is None else '-' + str(k)}@{DOMAIN}>"


def rfc_date(iso: str) -> str:
    when = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")) if iso else datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)
    return email.utils.format_datetime(when)


def render(headers: dict[str, str], body: str) -> str:
    head = "".join(f"{k}: {v}\n" for k, v in headers.items() if v)
    return f"{head}\n{body.rstrip(chr(10))}\n"


def commit_sender(c: dict) -> str:
    """The commit's own author as git recorded it (name and address). The forge's `author` account is empty for an identity that
    has no account on the forge, which is the case for every bot that writes to this repository."""
    a = c["commit"].get("author") or {}
    name = " ".join((a.get("name") or "").split()) or (c.get("author") or {}).get("login") or "unknown"
    return f"{name} <{a.get('email') or name.replace(' ', '.') + '@' + DOMAIN}>"


def series_messages(pr: dict, comments: list[dict], reviews: list[dict], commits: list[dict]) -> list[tuple[str, str]]:
    """The messages of one series, in order: (message-id, text). Comments and reviews with no text are not messages."""
    n, title = pr["number"], " ".join((pr.get("title") or "").split())
    commits = [c for c in commits]
    k = len(commits)
    sender = lambda login: f"{login} <{login}@{DOMAIN}>"  # noqa: E731
    out = [(mid("cover", n), render({
        "Message-ID": mid("cover", n), "Date": rfc_date(pr.get("created_at", "")), "From": sender(pr["user"]["login"]),
        "Subject": f"[PATCH 0/{k}] {title}", "X-Pull-Request": str(n)}, pr.get("body") or ""))]
    for i, c in enumerate(commits, 1):
        text = c["commit"]["message"]
        subject, _, rest = text.partition("\n")
        out.append((mid("patch", n, i), render({
            "Message-ID": mid("patch", n, i), "In-Reply-To": mid("cover", n), "Date": rfc_date(c["commit"].get("author", {}).get("date", "")),
            "From": commit_sender(c), "Subject": f"[PATCH {i}/{k}] {' '.join(subject.split())}",
            "X-Commit": c.get("sha", "")}, rest.lstrip("\n"))))
    for c in comments:
        if (c.get("body") or "").strip():
            out.append((mid("c", n, c["id"]), render({
                "Message-ID": mid("c", n, c["id"]), "In-Reply-To": mid("cover", n), "Date": rfc_date(c.get("created_at", "")),
                "From": sender(c["user"]["login"]), "Subject": f"Re: [PATCH 0/{k}] {title}"}, c["body"])))
    for r in reviews:
        if (r.get("body") or "").strip():
            out.append((mid("r", n, r["id"]), render({
                "Message-ID": mid("r", n, r["id"]), "In-Reply-To": mid("cover", n), "Date": rfc_date(r.get("submitted_at", "")),
                "From": sender(r["user"]["login"]), "Subject": f"Re: [PATCH 0/{k}] {title}"}, r["body"])))
    return out


def git(path: str, *args: str, data: str | None = None) -> str:
    return subprocess.run(["git", "-C", path, *args], input=data, capture_output=True, text=True, check=True).stdout


def build_store(store: str, series: list[list[tuple[str, str]]]) -> int:
    """One commit for each message, the message in a file `m`, as public-inbox lays out a list. Returns the message count."""
    os.makedirs(store, exist_ok=True)
    git(store, "init", "-q", "-b", "master")
    stream, t, count = [], 1_700_000_000, 0
    for msgs in series:
        for _, text in msgs:
            count += 1
            t += 1
            data = text.encode("utf-8")
            stream.append(f"commit refs/heads/master\ncommitter list <list@{DOMAIN}> {t} +0000\ndata 1\nm\n"
                          f"M 100644 inline m\ndata {len(data)}\n")
            stream.append(text + "\n")
    subprocess.run(["git", "-C", store, "fast-import", "--quiet"], input="".join(stream).encode("utf-8"), check=True)
    return count


def read_store(store: str) -> dict[str, tuple[str | None, str]]:
    """Every message in the store as {message-id: (in-reply-to, body)}, parsed from the stored text."""
    commits = git(store, "log", "--format=%H").split()
    batch = subprocess.run(["git", "-C", store, "cat-file", "--batch"], input="".join(f"{c}:m\n" for c in commits).encode(),
                           capture_output=True, check=True).stdout
    out, pos = {}, 0
    while pos < len(batch):
        end = batch.index(b"\n", pos)
        header = batch[pos:end].decode().split()
        size = int(header[2])
        text = batch[end + 1:end + 1 + size].decode("utf-8")
        pos = end + 1 + size + 1
        msg = message_from_string(text)
        body = text.split("\n\n", 1)[1] if "\n\n" in text else ""
        out[msg["Message-ID"]] = (msg["In-Reply-To"], body.rstrip("\n"))
    return out


def fidelity(prs: list[dict], comments: dict, reviews: dict, store_msgs: dict) -> dict:
    wanted = found = 0
    for pr in prs:
        n = pr["number"]
        cover = store_msgs.get(mid("cover", n))
        wanted += 1
        found += bool(cover and cover[1] == (pr.get("body") or "").rstrip("\n"))
        for kind, items in (("c", comments[n]), ("r", reviews[n])):
            for c in items:
                if not (c.get("body") or "").strip():
                    continue
                wanted += 1
                m = store_msgs.get(mid(kind, n, c["id"]))
                found += bool(m and m[1] == c["body"].rstrip("\n") and m[0] == mid("cover", n))
    return {"units": wanted, "found": found, "H6a": (found / wanted) if wanted else None}


def text_bytes(prs, comments, reviews, commits) -> int:
    total = 0
    for pr in prs:
        n = pr["number"]
        total += len((pr.get("body") or "").encode()) + len((pr.get("title") or "").encode())
        total += sum(len((c.get("body") or "").encode()) for c in comments[n])
        total += sum(len((r.get("body") or "").encode()) for r in reviews[n])
        total += sum(len(c["commit"]["message"].encode()) for c in commits[n])
    return total


def packed_bytes(store: str) -> int:
    git(store, "gc", "-q", "--aggressive")
    stats = dict(l.split(": ") for l in git(store, "count-objects", "-v").strip().splitlines())
    return (int(stats["size-pack"]) + int(stats["size"])) * 1024


def run(forge, store: str, n_prs: int) -> dict:
    prs = forge.merged_prs(n_prs)
    comments = {p["number"]: forge.comments(p["number"]) for p in prs}
    reviews = {p["number"]: forge.reviews(p["number"]) for p in prs}
    commits = {p["number"]: forge.commits(p["number"]) for p in prs}
    series = [series_messages(p, comments[p["number"]], reviews[p["number"]], commits[p["number"]]) for p in prs]
    count = build_store(store, series)
    msgs = read_store(store)
    fid = fidelity(prs, comments, reviews, msgs)
    raw = sum(len(t.encode("utf-8")) for s in series for _, t in s)
    text = text_bytes(prs, comments, reviews, commits)
    packed = packed_bytes(store)
    ratio = max(raw, packed) / text if text else None
    result = {
        "prs": len(prs), "messages": count, "messages_read_back": len(msgs), "comments": sum(len(v) for v in comments.values()),
        "reviews_with_text": sum(1 for v in reviews.values() for r in v if (r.get("body") or "").strip()),
        "commits": sum(len(v) for v in commits.values()), **fid,
        "text_bytes": text, "message_file_bytes": raw, "packed_repo_bytes": packed, "H6b_ratio": ratio,
        "supported": {"H6a": fid["H6a"] is not None and fid["H6a"] >= THRESHOLDS["H6a"],
                      "H6b": ratio is not None and ratio <= THRESHOLDS["H6b_max_ratio"]},
    }
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("store")
    ap.add_argument("out")
    ap.add_argument("--repo", default="galvc/enterprise")
    ap.add_argument("--prs", type=int, default=100)
    ap.add_argument("--delay", type=float, default=0.3)
    args = ap.parse_args()
    if os.path.exists(os.path.join(args.store, ".git")) or (os.path.isdir(args.store) and os.listdir(args.store)):
        sys.exit("STORE_DIR must not exist or must be empty")
    result = {"study": "004", "hypothesis": "H6", "repo": args.repo, "thresholds": THRESHOLDS,
              "measured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    result.update(run(Galvc(args.repo, args.delay), args.store, args.prs))
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    print(f"{result['prs']} PRs, {result['messages']} messages ({result['comments']} comments, {result['reviews_with_text']} reviews, "
          f"{result['commits']} commits); H6a {result['found']}/{result['units']} = {result['H6a']}; H6b ratio {result['H6b_ratio']:.2f}; "
          f"supported {result['supported']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
