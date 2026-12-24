#!/usr/bin/env python3
"""Check a patch, or a series of patches, before a person reads it. The counterpart of the kernel's scripts/checkpatch.pl.

  python3 -I scripts/check_patch.py FILE...                    patches as `git format-patch` writes them
  python3 -I scripts/check_patch.py --git BASE..HEAD           the commits of a range, as format-patch would send them
  python3 -I scripts/check_patch.py --as-agent FILE...         the patch is written by an agent of GAL (see docs/process/agents-and-ai.md)

Exit status: 0 when there is no error, 1 when there is one, 2 for a usage problem. Warnings never fail the check.
What it checks, and why each rule exists, is in docs/process/checklist.md. It reads text only: it never applies a patch, runs
anything a patch contains, or opens a link. Standard library only.
"""
from __future__ import annotations

import argparse
import email
import email.policy
import re
import subprocess
import sys
import unicodedata

TRAILERS = {"signed-off-by", "co-developed-by", "reviewed-by", "acked-by", "tested-by", "reported-by", "suggested-by", "fixes", "closes",
            "link", "cc", "co-authored-by"}
# Files that set instructions or settings for an agent: a patch that adds or changes one is code to review, never to load
# (AGENTS.md of this repository). The root AGENTS.md and GEMINI.md are the only ones that may exist.
AGENT_CONFIG = re.compile(r"(^|/)(CLAUDE\.md|.+/(AGENTS|GEMINI)\.md|\.claude/|\.mcp\.json|\.cursorrules|\.cursor/|\.windsurfrules|\.codex/|\.gemini/|\.kiro/|"
                          r"\.github/copilot-instructions\.md|\.github/instructions/|AGENTS\.override\.md)")
# Files only a maintainer changes, and only when asked for that exact change (AGENTS.md of this repository).
MAINTAINER_ONLY = ("AGENTS.md", "GEMINI.md", "scripts/check_hidden_text.py", ".githooks/")
SUBJECT_MAX, BODY_MAX, BIG_PATCH = 75, 75, 2000
FROM_LINE = re.compile(r"^From [0-9a-f]{40} Mon Sep 17 00:00:00 2001$", re.M)


class Finding:
    def __init__(self, level: str, code: str, message: str):
        self.level, self.code, self.message = level, code, message

    def __str__(self) -> str:
        return f"{self.level}: {self.code}: {self.message}"


def split_series(text: str) -> list[str]:
    marks = [m.start() for m in FROM_LINE.finditer(text)]
    if not marks:
        return [text]
    return [text[a:b] for a, b in zip(marks, marks[1:] + [len(text)])]


def hidden_characters(text: str) -> list[str]:
    """Control, format (zero-width, direction-changing, tag), private-use and unassigned characters; newline, tab and return are fine."""
    return sorted({f"U+{ord(ch):04X}" for ch in text if ch not in "\n\t\r" and unicodedata.category(ch) in ("Cc", "Cf", "Co", "Cn")})


def trailers_of(body: str) -> list[tuple[str, str]]:
    last = body.rstrip("\n").split("\n\n")[-1]
    out = []
    for line in last.split("\n"):
        key, sep, value = line.partition(":")
        if sep and re.fullmatch(r"[A-Za-z][A-Za-z-]*", key.strip()):
            out.append((key.strip().lower(), value.strip()))
    return out


AGENT_NAME = re.compile(r"claude|codex|gemini|copilot|gpt|llm|\bbot\b|-bot|agent|assistant|anthropic\.com|openai\.com|sashiko", re.I)


def looks_like_agent(value: str) -> bool:
    """A name or address that belongs to an AI agent or a bot (a GitHub users.noreply address is a person's)."""
    return bool(AGENT_NAME.search(value)) and "users.noreply.github.com" not in value


def prose_of(desc: str) -> str:
    """The description without its trailer block."""
    paras = desc.strip("\n").split("\n\n")
    if paras and paras[-1].strip() and all(re.fullmatch(r"[A-Za-z][A-Za-z-]*:\s.*", ln) for ln in paras[-1].split("\n")):
        paras = paras[:-1]
    return "\n\n".join(paras).strip()


def identity(value: str) -> str:
    m = re.search(r"<([^>]+)>", value)
    return (m.group(1) if m else value).strip().lower()


def check(patch: str, as_agent: bool = False) -> list[Finding]:
    f: list[Finding] = []
    msg = email.message_from_string(patch, policy=email.policy.default)
    subject = " ".join(str(msg.get("Subject", "")).split())
    author = identity(str(msg.get("From", "")))
    if msg.is_multipart():
        return [Finding("error", "plain-text", "the patch is not plain text (a MIME message with parts); send it as plain text")]
    body = msg.get_content()
    if "<html" in body[:2000].lower():
        f.append(Finding("error", "plain-text", "the patch looks like HTML; send plain text"))
    text_part, _, diff = body.partition("\n---\n")
    clean_subject = re.sub(r"^\s*(\[[^\]]*\]\s*)+", "", subject)
    if not clean_subject:
        f.append(Finding("error", "subject", "no subject"))
    else:
        if len(clean_subject) > SUBJECT_MAX:
            f.append(Finding("warn", "subject-length", f"the subject is {len(clean_subject)} characters; keep it to {SUBJECT_MAX}"))
        if clean_subject.endswith("."):
            f.append(Finding("warn", "subject-period", "the subject ends in a period"))
    desc = text_part.strip("\n")
    changed = sum(1 for line in diff.split("\n") if line[:1] in "+-" and line[:3] not in ("+++", "---"))
    if not prose_of(desc) and changed > 5:
        f.append(Finding("error", "no-description", "a change of more than five lines needs a description: say why, not only what"))
    for line in desc.split("\n"):
        if len(line) > BODY_MAX and not re.match(r"^\s*(\S+:\s*)?https?://", line) and not line.startswith(("    ", "\t")):
            f.append(Finding("warn", "line-width", f"a description line is {len(line)} characters; wrap at {BODY_MAX}"))
            break
    tr = trailers_of(desc)
    for key, value in tr:
        if key not in TRAILERS:
            f.append(Finding("warn", "unknown-trailer", f"`{key}:` is not one of the trailers in docs/process/trailers.md"))
    signer_values = [v for k, v in tr if k == "signed-off-by"]
    signers = [identity(v) for v in signer_values]
    agents = [v for k, v in tr if k == "co-authored-by" and looks_like_agent(v)]
    if as_agent:
        if signers:
            f.append(Finding("error", "agent-signed-off", "an agent never adds Signed-off-by (docs/process/agents-and-ai.md); remove it"))
        if not agents:
            f.append(Finding("warn", "agent-not-named", "an agent's commit should name the agent in a Co-Authored-By trailer"))
    else:
        if not signers:
            f.append(Finding("error", "no-signoff", "no Signed-off-by: add `git commit -s` (the Developer Certificate of Origin, docs/process/submitting-patches.md)"))
        elif author and author not in signers:
            f.append(Finding("error", "signoff-not-author", "the author is not among the Signed-off-by lines; the person who wrote it certifies it"))
        if any(looks_like_agent(v) for v in signer_values) or looks_like_agent(str(msg.get("From", ""))) and signers:
            f.append(Finding("error", "agent-signed-off", "an agent's identity is in Signed-off-by or is the author of a signed patch; only a person signs"))
    hidden = hidden_characters(patch)
    if hidden:
        f.append(Finding("error", "hidden-characters", "invisible or direction-changing characters: " + ", ".join(hidden)))
    files = re.findall(r"^\+\+\+ b/(.+)$", diff, re.M) + re.findall(r"^diff --git a/\S+ b/(\S+)$", diff, re.M)
    for path in sorted(set(files)):
        if AGENT_CONFIG.search(path) and path not in ("AGENTS.md", "GEMINI.md"):
            f.append(Finding("error", "agent-config", f"{path} sets instructions or settings for an agent; such files are not accepted from patches"))
        elif path in MAINTAINER_ONLY or any(path.startswith(p) for p in MAINTAINER_ONLY if p.endswith("/")):
            f.append(Finding("warn", "maintainer-only", f"{path} is changed only by a maintainer, on request; say who asked"))
        if re.search(r"\.(exe|dll|so|dylib|zip|tar|gz|jar|pyc)$", path):
            f.append(Finding("warn", "binary", f"{path} looks like a binary or an archive; patches carry text"))
    if changed > BIG_PATCH:
        f.append(Finding("warn", "big-patch", f"{changed} changed lines; split it into steps a person can review"))
    if re.search(r"^\+.*(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)", diff, re.M):
        f.append(Finding("error", "secret", "the diff adds something shaped like a secret; remove it and rotate the secret if it was real"))
    return f


def read_git(rng: str) -> str:
    done = subprocess.run(["git", "format-patch", "--stdout", rng], capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"git format-patch failed: {done.stderr.strip()}")
    return done.stdout


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--git", metavar="RANGE")
    ap.add_argument("--as-agent", action="store_true")
    args = ap.parse_args(argv)
    if not args.files and not args.git:
        ap.print_usage(sys.stderr)
        return 2
    texts = []
    for name in args.files:
        with open(name, encoding="utf-8", errors="replace") as fh:
            texts += split_series(fh.read())
    if args.git:
        texts += split_series(read_git(args.git))
    errors = 0
    for i, t in enumerate(texts, 1):
        subject = " ".join(str(email.message_from_string(t).get("Subject", "")).split())
        findings = check(t, args.as_agent)
        print(f"[{i}/{len(texts)}] {subject or '(no subject)'}")
        for finding in findings:
            print("  " + str(finding))
        errors += sum(x.level == "error" for x in findings)
        if not findings:
            print("  ok")
    print(f"{errors} error(s) in {len(texts)} patch(es)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
