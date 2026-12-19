"""Tests of reference/line.py against formal/Line.lean and the decision set, then negative controls: each deliberate defect
must make at least one named test fail. Prints one line per result."""
import inspect
import itertools
import json
import types
from pathlib import Path

HERE = Path(__file__).parent
SRC = (HERE / "line.py").read_text()
DECISIONS = json.loads((HERE.parent / "data" / "decisions-20261219.json").read_text())["decisions"]


def load(src):
    m = types.ModuleType("line_under_test")
    exec(compile(src, "line.py", "exec"), m.__dict__)
    return m


def tests(m):
    results = {}

    def t(name, cond):
        results[name] = bool(cond)

    items = [dict(zip(m.PROPERTIES, bits)) for bits in itertools.product((False, True), repeat=len(m.PROPERTIES))]
    verdicts = [m.classify(i) for i in items]
    reasons = {"credential", "personal", "customer", "attack", "third_party", "trade_secret"}

    # total: every one of the 128 items gets exactly one known verdict
    t("total: every item gets one verdict", all(v == "open" or (v.startswith("secret:") and v[7:] in reasons) for v in verdicts))
    # secret_is_justified
    t("a secret verdict names a property the item has",
      all(m.holds(i, v) for i, v in zip(items, verdicts) if v != "open"))
    # open_by_default and open_iff
    no_reason = lambda i: not any(i[p] for p in m.PROPERTIES if p != "published")
    t("open exactly when published or without a reason",
      all((v == "open") == (i["published"] or no_reason(i)) for i, v in zip(items, verdicts)))
    # trade_secret_needs_designation
    t("a trade secret needs a designation", all(i["designated"] for i, v in zip(items, verdicts) if v == "secret:trade_secret"))
    # published_stays_open and publish_is_final
    t("published items stay open", all(v == "open" for i, v in zip(items, verdicts) if i["published"]))
    # deterministic and time-invariant: equal properties give equal verdicts, and the only argument is the item
    t("deterministic", all(m.classify(dict(i)) == v for i, v in zip(items, verdicts)))
    t("takes no date or other argument", list(inspect.signature(m.classify).parameters) == ["item"])
    # the decision set
    refined = m.replay(DECISIONS)
    t("refined codebook reproduces every recorded decision", all(want == got for _, want, got in refined))
    registered = m.replay(DECISIONS, "registered")
    misses = sorted(item for item, want, got in registered if want != got)
    t("registered codebook misses exactly the three disclosed items", misses == sorted([
        "the first inbound marketing copy", "the founder's own photo and short biography", "the founder's own CV page"]))
    return results


def main():
    base = tests(load(SRC))
    for name, ok in base.items():
        print(("PASS " if ok else "FAIL ") + name)
    assert all(base.values()), "the reference fails its own tests"

    controls = [
        ("closed by default", "    return \"open\"\n\n\ndef holds", "    return \"secret:trade_secret\"\n\n\ndef holds"),
        ("a published item can become secret again", "    if item[\"published\"]:\n        return \"open\"\n", ""),
        ("a trade secret without a designation", "(\"designated\", \"trade_secret\")", "(\"published\", \"trade_secret\")"),
        ("a reason checked against the wrong property", "(\"attack\", \"attack\")", "(\"customer\", \"attack\")"),
        ("a date argument", "def classify(item):", "def classify(item, today=None):"),
    ]
    for label, a, b in controls:
        assert SRC.count(a) == 1, (label, SRC.count(a))
        try:
            res = tests(load(SRC.replace(a, b)))
            failed = sorted(n for n, ok in res.items() if not ok)
        except Exception as exc:  # a defect that crashes the tests also counts as caught, with the reason shown
            failed = [f"crashed: {type(exc).__name__}"]
        assert failed, f"negative control not caught: {label}"
        print(f"CAUGHT {label}: {failed[0]}")


if __name__ == "__main__":
    main()
