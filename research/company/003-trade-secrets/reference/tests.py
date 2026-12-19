"""Tests of reference/register.py against formal/Secret.lean, then negative controls: each deliberate defect must make at
least one named test fail. Prints one line per result."""
import itertools
import types
from pathlib import Path

SRC = Path(__file__).with_name("register.py").read_text()
ENTRY = {"item": "x", "owner": "founder", "reason": "value from secrecy, stated", "review_by": "2027-06-30",
         "need_to_know": ["founder", "seat-agent"]}


def load(src):
    m = types.ModuleType("register_under_test")
    exec(compile(src, "register.py", "exec"), m.__dict__)
    return m


def infos():
    for known, value in itertools.product((False, True), repeat=2):
        yield {"generally_known": known, "value_from_secrecy": value}


def tests(m):
    results = {}

    def t(name, cond):
        results[name] = bool(cond)

    readers_ok, readers_extra = ["founder"], ["founder", "ci-runner"]
    t("publishing ends a trade secret", all(not m.is_trade_secret(m.publish(i), readers_ok, ENTRY) for i in infos()))
    t("a secret needs all three conditions",
      all(m.is_trade_secret(i, r, ENTRY) == ((not i["generally_known"]) and i["value_from_secrecy"] and r == readers_ok)
          for i in infos() for r in (readers_ok, readers_extra)))
    t("nothing is a trade secret without a register entry", all(not m.is_trade_secret(i, readers_ok, None) for i in infos()))
    for missing in ("owner", "reason", "review_by", "need_to_know"):
        t(f"an entry without {missing} designates nothing", not m.valid_entry({**ENTRY, missing: ""}))
    secret = {"generally_known": False, "value_from_secrecy": True}
    t("the review keeps an unreleased designated item closed", m.batch_review(secret, ENTRY, released=False)["generally_known"] is False)
    t("the review publishes a released item", m.batch_review(secret, ENTRY, released=True)["generally_known"] is True)
    t("the review publishes an undesignated item", m.batch_review(secret, None, released=False)["generally_known"] is True)
    t("the review keeps a designated secret a secret",
      m.is_trade_secret(m.batch_review(secret, ENTRY, released=False), readers_ok, ENTRY))
    t("a reader on the list keeps the measures", m.reasonable_measures(readers_ok + ["seat-agent"], ENTRY))
    t("a reader off the list breaks the measures", not m.reasonable_measures(readers_extra, ENTRY))
    return results


def main():
    base = tests(load(SRC))
    for name, ok in base.items():
        print(("PASS " if ok else "FAIL ") + name)
    assert all(base.values()), "the reference fails its own tests"
    controls = [
        ("publishing that leaves the information unknown", "return {**info, \"generally_known\": True}", "return dict(info)"),
        ("secrecy without measures", " and reasonable_measures(readers, entry)", ""),
        ("a review that publishes a designated item", "if valid_entry(entry) and not released:", "if released:"),
        ("an entry valid without a review date", "ENTRY_FIELDS = (\"item\", \"owner\", \"reason\", \"review_by\", \"need_to_know\")",
         "ENTRY_FIELDS = (\"item\", \"owner\", \"reason\", \"need_to_know\")"),
        ("measures that ignore extra readers", "set(readers) <= set(entry[\"need_to_know\"])", "bool(set(readers) & set(entry[\"need_to_know\"]))"),
    ]
    for label, a, b in controls:
        assert SRC.count(a) == 1, (label, SRC.count(a))
        try:
            res = tests(load(SRC.replace(a, b)))
            failed = sorted(n for n, ok in res.items() if not ok)
        except Exception as exc:
            failed = [f"crashed: {type(exc).__name__}"]
        assert failed, f"negative control not caught: {label}"
        print(f"CAUGHT {label}: {failed[0]}")


if __name__ == "__main__":
    main()
