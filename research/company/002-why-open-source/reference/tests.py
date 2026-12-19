"""Tests of reference/publish.py against formal/Publish.lean, then negative controls: each deliberate defect must make at
least one named test fail. Prints one line per result."""
import itertools
import types
from pathlib import Path

SRC = Path(__file__).with_name("publish.py").read_text()
ITEMS = ("a", "b", "c")
PLACES = ([], ["closed"], ["public"])


def load(src):
    m = types.ModuleType("publish_under_test")
    exec(compile(src, "publish.py", "exec"), m.__dict__)
    return m


def worlds():
    for combo in itertools.product(PLACES, repeat=len(ITEMS)):
        yield {i: list(p) for i, p in zip(ITEMS, combo)}


def tests(m):
    results = {}

    def t(name, cond):
        results[name] = bool(cond)

    ws = list(worlds())
    t("a move keeps a single source", all(m.single_source(m.move(w, i)) for w in ws for i in ITEMS))
    t("a move publishes the item", all(m.move(w, i)[i] == ["public"] for w in ws for i in ITEMS))
    t("a copy of a closed-only item makes two sources",
      all(not m.single_source(m.copy(w, i)) for w in ws for i in ITEMS if w[i] == ["closed"]))
    for blocked_set in ({"a"}, {"a", "b"}, set()):
        blocked = lambda i, s=blocked_set: i in s
        t(f"the procedure never publishes a blocked item {sorted(blocked_set)}",
          all("public" not in m.publish_if_allowed(blocked, w, i)[i] for w in ws for i in ITEMS if blocked(i) and "public" not in w[i]))
        t(f"the procedure keeps a single source {sorted(blocked_set)}",
          all(m.single_source(m.publish_if_allowed(blocked, w, i)) for w in ws for i in ITEMS))
    h = ["s0", "s1"]
    for steps in (["s2"], ["s2", "s3"], []):
        out = h
        for s in steps:
            out = m.append_published(out, s)
        t(f"publication only grows after {len(steps)} steps", all(x in out for x in h) and out[:len(h)] == h)
    return results


def main():
    base = tests(load(SRC))
    for name, ok in base.items():
        print(("PASS " if ok else "FAIL ") + name)
    assert all(base.values()), "the reference fails its own tests"
    controls = [
        ("a move that keeps the closed copy", "out[item] = [\"public\"]\n", "out[item] = [\"public\"] + list(places.get(item, []))\n"),
        ("a copy that drops the closed copy", "out[item] = [\"public\"] + list(places.get(item, []))\n    return out\n\n\ndef publish",
         "out[item] = [\"public\"]\n    return out\n\n\ndef publish"),
        ("the procedure publishes a blocked item", "dict(places) if blocked(item) else move(places, item)",
         "move(places, item) if blocked(item) else dict(places)"),
        ("a publication that rewrites history", "list(history) + [snapshot]", "[snapshot]"),
    ]
    for label, a, b in controls:
        assert SRC.count(a) == 1, (label, SRC.count(a))
        res = tests(load(SRC.replace(a, b)))
        failed = sorted(n for n, ok in res.items() if not ok)
        assert failed, f"negative control not caught: {label}"
        print(f"CAUGHT {label}: {failed[0]}")


if __name__ == "__main__":
    main()
