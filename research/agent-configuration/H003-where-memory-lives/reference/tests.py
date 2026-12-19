"""Tests of reference/placement.py against SPEC.md, then negative controls: each deliberate defect in the model must make
at least one named test fail. Prints one line per result."""
import importlib.util
import sys
import types
from pathlib import Path

SRC = Path(__file__).with_name("placement.py").read_text()

# The measured world (data/measurements-20261219.json, README "Setting"): six roles can read the code repository; the
# organization memory scope is meant for two of them.
READERS = {"founder", "seat-agent", "ci-runner", "code-review", "release-publisher", "model-reader"}
CODE_READERS = set(READERS)
ORG_MEMORY = {"founder", "seat-agent"}
PROJECT_MEMORY = {"founder"}


def load(src):
    m = types.ModuleType("placement_under_test")
    exec(compile(src, "placement.py", "exec"), m.__dict__)
    return m


def tests(p):
    results = {}

    def t(name, cond):
        results[name] = bool(cond)

    # Status quo: the memory log is a branch of the code monorepo.
    acc = {"monorepo": CODE_READERS}
    place = {"org": "monorepo"}
    ex = p.exposure(acc, place, {"org": ORG_MEMORY}, READERS)
    t("monorepo branch: four code-only roles read org memory",
      sorted(r for r, s, k in ex if k == "over") == ["ci-runner", "code-review", "model-reader", "release-publisher"])
    t("monorepo branch: not isolated", not p.isolated(acc, place, {"org": ORG_MEMORY}, READERS))

    # A repository per scope, each with its scope's readers.
    acc2 = {"monorepo": CODE_READERS, "mem-org": ORG_MEMORY, "mem-project": PROJECT_MEMORY}
    place2 = {"org": "mem-org", "project": "mem-project"}
    allowed2 = {"org": ORG_MEMORY, "project": PROJECT_MEMORY}
    t("per-scope repositories: isolated", p.isolated(acc2, place2, allowed2, READERS))

    # Two scopes with different readers in one memory repository: no read list fixes it.
    for readers_of_shared in (ORG_MEMORY, PROJECT_MEMORY, ORG_MEMORY | PROJECT_MEMORY):
        acc3 = {"mem": readers_of_shared}
        place3 = {"org": "mem", "project": "mem"}
        if p.isolated(acc3, place3, allowed2, READERS):
            t("shared memory repository: never isolated", False)
            break
    else:
        t("shared memory repository: never isolated", True)

    # A read list narrower than the scope is caught too.
    ex4 = p.exposure({"mem-org": {"founder"}}, {"org": "mem-org"}, {"org": ORG_MEMORY}, READERS)
    t("missing reader reported as under", ex4 == [("seat-agent", "org", "under")])

    # Sync.
    base = ["e1", "e2"]
    t("fast-forward accepted", p.push(base, base + ["e3"]) == (["e1", "e2", "e3"], True))
    t("divergent push refused, remote kept", p.push(base + ["a"], base + ["b"]) == (["e1", "e2", "a"], False))
    t("shorter push refused", p.push(base + ["a"], base) == (["e1", "e2", "a"], False))
    remote, ok = p.push(base, base + ["e3"])
    t("accepted push keeps every earlier event", ok and all(e in remote for e in base))

    step = lambda s, e: s + [e]
    t("fold is incremental", p.fold(base + ["e3"], step, []) == p.fold(["e3"], step, p.fold(base, step, [])))
    copy = list(base)
    moved, ok = p.push(copy, copy + ["e3"])
    t("move: copy then fast-forward keeps the old log", ok and moved[:2] == base and p.fold(copy, step, []) == p.fold(base, step, []))
    return results


MUTANTS = [
    ("reads ignore the repository", "return reader in acc.get(place[scope], set())", "return True"),
    ("exposure reports nothing", "            if got != want:\n", "            if False:\n"),
    ("any update is a fast-forward", "return list(new[:len(old)]) == list(old)", "return True"),
    ("refused push overwrites", "else (list(remote), False)", "else (list(local), False)"),
    ("fold drops the last event", "    for e in events:\n", "    for e in events[:-1]:\n"),
]

if __name__ == "__main__":
    res = tests(load(SRC))
    for name, ok in res.items():
        print("PASS" if ok else "FAIL", name)
    assert all(res.values())
    for label, a, b in MUTANTS:
        assert SRC.count(a) == 1, label
        bad = [n for n, ok in tests(load(SRC.replace(a, b))).items() if not ok]
        assert bad, ("negative control passed", label)
        print("NEGATIVE CONTROL", label, "-> fails:", bad[0])
