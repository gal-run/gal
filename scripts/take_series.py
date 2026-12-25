#!/usr/bin/env python3
"""An accepted patch series as a branch that can join main: what its author sent, carried onto today's main, each commit linked to the archive.

  git clone --mirror https://patches.gal.run/list.git LIST/list.git        the public archive, once; later `git -C LIST/list.git fetch`
  python3 -I scripts/take_series.py LIST MSGID REPO [--onto origin/main] [--credit MSGID]...

MSGID is the cover letter or one of the patches. The command adds one new branch to the git repository REPO and touches nothing else there; when
it refuses, it adds nothing. It works in a scratch clone:

1. The series must be complete, and the newest version its thread holds.
2. It is applied on the commit its author worked from: the `base-commit` it names, or else the newest commit in ONTO's history that holds the files
   the patches start from. Every file must come out with the ids the author's git wrote into the mail, so nothing changed on the way.
3. Each commit is carried onto ONTO by a merge, so a change keeps its place when the lines around it moved. A conflict is refused with the names of the
   files: the author sends a new version.
4. Each commit gets a `Link:` to its own message in the archive. The `Reviewed-by:`, `Acked-by:` and `Tested-by:` lines that people wrote in answer to
   this version, with the address the answer came from, are listed and not added: a mail does not prove who sent it. A maintainer who is sure of
   an answer names it with `--credit '<its message id>'`, and its lines go into the patches it answers. A patch can also name anyone itself, so what
   it says about who did something is listed too: every such line of its message, in any spelling, and an author who is not its sender. Only the
   sender's own sign-off is left out.

Author, date and message stay the author's; the committer is whoever runs this. It never adds a `Signed-off-by:`, runs nothing of the patch, sends
nothing and pushes nothing. What comes next is in docs/process/running-the-intake.md.
"""
from __future__ import annotations

import argparse
import email.utils
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_pages as pages  # noqa: E402
import intake_series as se  # noqa: E402

CREDIT = re.compile(r"^((?:Reviewed-by|Acked-by|Tested-by): [^<>\n]{1,100} <([^<>\s]{1,200})>)[ \t\r]*$", re.M)   # the line and the address in it
SAYS_WHO = re.compile(r"^.*by[^\S\n]*:.*$", re.I | re.M)   # wider than what git takes for a review: `reviewed-BY :` is one to git
IDS = re.compile(r"^index ([0-9a-f]{7,64})\.\.([0-9a-f]{7,64})", re.M)


def sent_ids(mail: str) -> list[tuple[str, str]]:
    """(id before, id after) of every file a mailed patch changes, as the author's git wrote them."""
    parts = re.split(r"^(?=diff --git )", mail, flags=re.M)[1:]
    found = [IDS.search(part) for part in parts]
    if not parts or any(not f and re.search(r"^(@@ |GIT binary patch)", part, re.M) for f, part in zip(found, parts)):
        raise SystemExit("not taken: a patch names no file ids, so it cannot be checked: the author sends what `git format-patch` writes")
    return [f.groups() for f in found if f]


def came_out_as_sent(work: str, commit: str, ids: list[tuple[str, str]]) -> bool:
    lines = se.git(work, "diff-tree", "-r", "--no-commit-id", "--no-renames", "--no-abbrev", commit).splitlines()
    files = [line.split()[2:4] for line in lines]
    return all(any(b.startswith(old) for b, _ in files) and any(a.startswith(new) for _, a in files) for old, new in ids)


def bases(work: str, onto: str, named: str | None, sent: list[list[tuple[str, str]]]):
    """The commits the author may have worked from: the named one, or else those of ONTO's history, newest first, that hold every file the series starts from."""
    if named:
        if se.run_git(work, "merge-base", "--is-ancestor", named, onto).returncode:
            raise SystemExit(f"not taken: the series is based on {named[:12]}, which is not in the history of {onto[:12]}: the author sends it again on today's main")
        yield named
        return
    start, made = set(), set()
    for old, new in (pair for ids in sent for pair in ids):
        if old.strip("0") and old not in made:
            start.add(old)
        made.add(new)
    for commit in se.git(work, "rev-list", onto).split():
        files = se.git(work, "ls-tree", "-r", commit)
        if all(f" blob {old}" in files for old in start):
            yield commit


def apply_as_sent(series_dir: str, work: str, onto: str, named: str | None, sent: list[list[tuple[str, str]]]) -> tuple[str, list[str]]:
    """The series on the commit its author worked from: (that commit, the applied commits)."""
    why = "no commit in the history of main holds the files the series starts from: the author sends it again on today's main"
    for base in bases(work, onto, named, sent):
        se.git(work, "checkout", "-q", "--detach", base)
        try:
            se.apply_series(series_dir, work)
        except SystemExit as refusal:
            why = str(refusal).removeprefix("not applied: ")
            continue
        commits = se.git(work, "rev-list", "--reverse", f"{base}..HEAD").split()
        if all(came_out_as_sent(work, c, ids) for c, ids in zip(commits, sent)):
            return base, commits
        why = "a file did not come out as the author's git named it in the mail: something changed on the way"
    raise SystemExit(f"not taken: {why}")


def makers(work: str, commit: str, sender: str) -> set[str]:
    """The addresses of everyone who made a patch: its sender, its author (a mail can name another one) and those who signed it."""
    author, *signers = se.git(work, "log", "-1", "--format=%ae%n%(trailers:key=Signed-off-by,key=Co-developed-by,valueonly)", commit).splitlines()
    return {a.lower() for a in (email.utils.parseaddr(sender)[1], author, *re.findall(r"<([^<>\s]+)>", "\n".join(signers)))}


def said_in_the_patch(work: str, commit: str, sender: str) -> list[str]:
    """What a patch itself says about who did something: the lines of its message, and an author who is not its sender; not the sender's own sign-off."""
    name, address, message = se.git(work, "log", "-1", "--format=%an%n%ae%n%B", commit).split("\n", 2)
    said = SAYS_WHO.findall(re.sub(r"\n[ \t]+", " ", message))   # to git, an indented line belongs to the one before
    if (name, address) != email.utils.parseaddr(sender):
        return [f"From: {name} <{address}>", *said]
    return [line for line in said if line != f"Signed-off-by: {name} <{address}>"]


def written(msgs: dict, info: dict, made_by: dict[int, set[str]]) -> list[dict]:
    """The trailers others wrote in answer to this version, each with its message and the patches that answers: all of them for the cover letter."""
    own = {p["msgid"]: [p["index"]] for p in info["patches"]}
    if info["cover"]:
        own[info["cover"]] = [p["index"] for p in info["patches"]]
    out = []
    for mid in info["thread"]:
        up, seen = mid, set()
        while up in msgs and up not in own and up not in seen and not msgs[up].parsed:   # a patch of another version ends the climb
            seen.add(up)
            up = msgs[up].parent
        writer = email.utils.parseaddr(msgs[mid].sender)[1].lower()
        if up not in own:
            continue
        for line, address in CREDIT.findall(msgs[mid].body):
            if address.lower() != writer or not line.isprintable():
                continue
            patches = [index for index in own[up] if writer not in made_by[index]]
            if patches:
                out.append({"message": mid, "line": line, "patches": patches})
    return out


def carry(work: str, onto: str, commits: list[str], lines: list[list[str]], who: dict[str, str]) -> str:
    """The commits on ONTO, each with its trailers: the new head."""
    se.git(work, "checkout", "-q", "--detach", onto)
    for n, (commit, trailers) in enumerate(zip(commits, lines), 1):
        if se.run_git(work, "cherry-pick", "--no-commit", commit).returncode:
            files = ", ".join(se.git(work, "diff", "--name-only", "--diff-filter=U").split("\n")[:-1])
            raise SystemExit(f"not taken: patch {n} does not fit main at {onto[:12]} any more ({files}): the author sends a new version")
        if not se.run_git(work, "diff", "--cached", "--quiet").returncode:
            raise SystemExit(f"not taken: patch {n} changes nothing on main at {onto[:12]}: is it in already?")
        se.git(work, "-c", "trailer.ifexists=addIfDifferent", "commit", "-q", "--no-verify", "--cleanup=verbatim", "-C", commit,
               *[f"--trailer={line}" for line in trailers], env=who)
    return se.git(work, "rev-parse", "HEAD").strip()


def committer(repo: str) -> dict[str, str]:
    """The name and address git has for whoever runs this; never one that git made up from the machine's name."""
    run = subprocess.run(["git", "-C", repo, "-c", "user.useConfigOnly=true", "var", "GIT_COMMITTER_IDENT"], capture_output=True, text=True, timeout=60)
    found = re.fullmatch(r"(.+) <(.+)> \d+ [+-]\d{4}", run.stdout.strip())
    if not found:
        raise SystemExit("not taken: git does not know your name and address: set user.name and user.email")
    return {"GIT_COMMITTER_NAME": found[1], "GIT_COMMITTER_EMAIL": found[2]}


def take(root: str, msgid: str, repo: str, onto: str = "origin/main", credit: tuple[str, ...] = ()) -> dict:
    raws = se.raw_messages(root)
    series, msgs = se.assemble(raws), se.load(raws)
    info = se.select(series, msgid)
    newest = max(s["version"] for s in series if s["root"] == info["root"])
    if info["version"] != newest:
        raise SystemExit(f"not taken: this is version {info['version']}, and version {newest} is in the archive")
    name = pages.slug(info["root"])
    thread, branch = f"{pages.SITE}t/{name}.html", f"series/{name}-v{newest}"
    onto = se.git(repo, "rev-parse", "--verify", onto + "^{commit}").strip()
    if not se.run_git(repo, "show-ref", "--verify", "--quiet", f"refs/heads/{branch}").returncode:
        raise SystemExit(f"not taken: {repo} has a branch {branch} already")
    who = committer(repo)
    with tempfile.TemporaryDirectory(prefix="take-series-") as tmp:
        series_dir, work = os.path.join(tmp, "series"), os.path.join(tmp, "work")
        se.export(root, msgid, series_dir)
        sent = [sent_ids(msgs[p["msgid"]].body) for p in info["patches"]]
        se.git(repo, "clone", "-q", "--shared", "--no-checkout", "--no-tags", os.path.abspath(repo), work)
        base, commits = apply_as_sent(series_dir, work, onto, info["base_commit"], sent)
        found = written(msgs, info, {p["index"]: makers(work, c, p["sender"]) for p, c in zip(info["patches"], commits)})
        if unknown := set(credit) - {f["message"] for f in found}:
            raise SystemExit(f"not taken: no answer to this version with a line to add: {', '.join(sorted(unknown))}")
        lines = [[f"Link: {thread}#m-{pages.slug(p['msgid'])}", *(f["line"] for f in found if f["message"] in credit and p["index"] in f["patches"])]
                 for p in info["patches"]]
        said = [{"line": line, "patch": p["index"]} for p, c in zip(info["patches"], commits) for line in said_in_the_patch(work, c, p["sender"])]
        head = carry(work, onto, commits, lines, who)
        paths = se.git(work, "diff", "--name-only", onto, head).splitlines()
        se.git(repo, "fetch", "-q", "--no-tags", "--no-write-fetch-head", work, f"{head}:refs/heads/{branch}")
    return {"subject": info["subject"], "thread": thread, "branch": branch, "head": head, "onto": onto, "base": base, "commits": len(commits), "paths": paths,
            "not_added": [f for f in found if f["message"] not in credit], "said_in_the_patch": said}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root", metavar="LIST")
    ap.add_argument("msgid", metavar="MSGID")
    ap.add_argument("repo", metavar="REPO")
    ap.add_argument("--onto", default="origin/main")
    ap.add_argument("--credit", action="append", default=[], metavar="MSGID", help="an answer in the thread whose writer you are sure of")
    a = ap.parse_args(argv)
    print(json.dumps(take(a.root, a.msgid, a.repo, a.onto, tuple(a.credit)), indent=1))   # plain ASCII: a character that hides or turns text shows as its code
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
