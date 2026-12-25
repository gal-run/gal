#!/usr/bin/env python3
"""The version of each paper, as VERSIONS.md explains it.

    python3 papers/version.py                                    checks that no paper has changed without a new version
    python3 papers/version.py configuration 1.0.1 "What changed."   gives a paper its next version, with today's date
"""
import datetime, hashlib, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; LIST = HERE / "VERSIONS.md"
PAPERS = {"configuration": ("guidance-and-controls", "agent-configuration")}  # the paper and its supplement
VERSION = r"\d+\.\d+\.\d+(?:-rc\.\d+)?"; BYLINE = rf"(?m)^(Shay Panuilov · .+? · \S+@\S+) · (\d+ \w+ \d{{4}}) · Version ({VERSION})$"


def files(which): return [HERE / f"{name}.md" for name in PAPERS[which]]
def mark(which): return hashlib.sha256(b"\0".join(f.read_bytes() for f in files(which))).hexdigest()
def order(version): numbers, _, rc = version.partition("-rc."); return [int(n) for n in numbers.split(".")], int(rc or 10**9)  # 1.0.0-rc.2 comes before 1.0.0


def last(which):
    """The newest entry of a paper: version, day and the mark of its texts."""
    part = LIST.read_text().partition(f"\n## {which.capitalize()}\n")[2]; return re.search(rf"### ({VERSION}), (.+)\n(?:.*\n)*?`sha256 (\w{{64}})`", part).groups()


def check():
    for which in PAPERS:
        version, day, texts = last(which)
        for f in files(which): assert re.search(BYLINE, f.read_text()).groups()[1:] == (day, version), f"{f.name} doesn't say version {version} of {day}"
        assert texts == mark(which), f"The paper on {which} has changed since version {version}. Give it a new one: python3 papers/version.py {which} NEW \"What changed.\""
        print(f"{which}: version {version} of {day}")


def new(which, version, what):
    assert re.fullmatch(VERSION, version) and order(version) > order(last(which)[0]), f"{version} doesn't come after {last(which)[0]}"
    day = f"{datetime.date.today():%-d %B %Y}"
    for f in files(which): f.write_text(re.sub(BYLINE, rf"\1 · {day} · Version {version}", f.read_text(), count=1))
    head = f"\n## {which.capitalize()}\n"; LIST.write_text(LIST.read_text().replace(head, f"{head}\n### {version}, {day}\n\n{what}\n\n`sha256 {mark(which)}`\n", 1))


if __name__ == "__main__":
    if len(sys.argv) > 1: new(*sys.argv[1:4])
    check()
