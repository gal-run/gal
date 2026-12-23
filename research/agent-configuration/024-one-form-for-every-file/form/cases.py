"""Cases for another reader of the form: python3 form/cases.py OUT.json. Each holds items, a history, an action and what form.py says about them. GAL's reader in Rust has to say the same (products/gal/cli/tests/form.rs)."""
import json, pathlib, random, sys, tempfile
from folder import items as read
from form import applies, change, decide, follow, place, value

R = random.Random(20261223)
PLACES = ["secrets/k", "secrets/a/k", "test/a.py", "a.py", "docs/[x].md", "b", "../k", "", "a b/c.txt", "customers/1", "npm test", "git push origin", "secretsx"]
GLOBS = ["secrets/*", "*.py", "test/?.py", "docs/[[]x].md", "[ab]*", "[!a]*", "*", "secrets", "./secrets//*", "x/../secrets/*", "a b/*", "git push*", "[a-c].py", "[", "/a.py", "", "sec*/k", "[]x]*"]
# What the programs of this computer say. The last one always fails, and "gone" isn't there.
PROGRAMS = {"p": lambda history, event: "ask", "is-it-late": lambda history, event: len(history) % 2 == 0, "fails": lambda history, event: 1 / 0}
NAMED = lambda: {"program": R.choice(["p", "p", "fails", "gone"])}
WHO, DO, TEXTS = ["model", "sub", "person", "harness"], ["read", "write", "run", "send", "say", "prompt", "format"], ["ok", "failed: 2", "", "line\nfailed"]


def pattern(result=True, like=None):
    """A pattern. With `like` it often fits that event, so that the rules are hit and not only passed by."""
    if like and R.random() < .7: return {k: v for k, v in {"by": like["by"], "effect": like["do"], "target": R.choice([like.get("target"), "*", like.get("target", "x")[:1] + "*"])}.items() if v is not None and (k == "by" and like["by"] != "model" or R.random() < .7)}
    p = {}
    if R.random() < .2: p["by"] = R.choice(WHO)
    if R.random() < .7: p["effect"] = R.choice(DO[:4])
    if R.random() < .6: p["target"] = R.choice(GLOBS)
    if result and R.random() < .15: p["result"] = R.choice(["fail", "^ok$", "o|x", "^failed"])
    if R.random() < .04: p["colour"] = "red"
    return p


def item(history, now):
    i = {}; when = {}
    if R.random() < .4: when["after"] = pattern(like=R.choice(history or [None]))
    if R.random() < .2: when["just"] = pattern(like=history[-1] if history else None)
    if R.random() < .1: when["events"] = R.randrange(5)
    if R.random() < .1: when["program"] = R.choice(["is-it-late", "is-it-late", "p", "fails", "gone"])
    if R.random() < .03: when["season"] = "winter"
    if when: i["when"] = when
    if R.random() < .6: i["on"] = pattern(result=False, like=now)
    word = R.choice(["say", "decide", "decide", "decide", "replace", "perform", "set"]); i["then"] = {word: {"say": R.choice(["Use pnpm.", "Slow.", NAMED()]), "decide": R.choice(["allow", "ask", "deny", "deny", NAMED()]), "replace": R.choice([["draft", "final"], ["(a)(b)", r"\2$1\1"], "new", NAMED()]), "perform": "format", "set": {"effort": "high"}}[word]}
    if R.random() < .04: i["then"]["sing"] = "la"
    return i


def event(allowed=True):
    e = {"by": R.choice(WHO[:3] * 3 + WHO[3:]), "do": R.choice(DO)}
    if R.random() < .85: e["target"] = place(R.choice(PLACES))
    return {**e, "allowed": R.random() < .85, **({"result": R.choice(TEXTS)} if R.random() < .9 else {})} if allowed else e


def one():
    history = [event() for _ in range(R.randrange(5))]; now = event(False); layer = [item(history, now) for _ in range(R.randrange(1, 5))]; before = [i for i in layer if "on" not in i]; ranked = [(0, i) for i in layer if "on" in i]
    texts = [value(i["then"]["say"], PROGRAMS, history, None) for i in before if i["then"].keys() == {"say"} and applies(i, PROGRAMS, history) is not False]
    return {"items": layer, "history": history, "event": now, "applies": [applies(i, PROGRAMS, history, now) if "on" in i else applies(i, PROGRAMS, history) for i in layer], "decide": decide(ranked, PROGRAMS, history, now, True), "go on": decide([(0, i) for i in before], PROGRAMS, history, None, True),
            "said": [t for t in texts if isinstance(t, str)], "replace": follow([i for _, i in ranked], "replace", PROGRAMS, history, now), "perform": follow(before, "perform", PROGRAMS, history)}


FILE = """# made up
[[guidance]]
say = "Use pnpm."

[[guidance]]
after = { effect = "read", target = "test/*" }
say = '''Two
lines.'''

[[control]]
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[[control]]
just = { effect = "write", target = "*.py" }
perform = "format"

[[control]]
events = 500
decide = "deny"

[end]
"""


def files():
    """The example, everything that is left when it is cut at any line, and slips that a reader has to refuse or to read alike."""
    lines = FILE.splitlines(keepends=True); texts = [FILE] + ["".join(lines[:n]) for n in range(len(lines))] + ["".join(lines[:n] + lines[n + 1:]) for n in range(len(lines))]
    texts += [FILE.replace(a, b) for a, b in (("[[control]]", "[[guidance]]"), ("[[guidance]]", "[[control]]"), ("[[control]]", "[control]"), ("[[control]]", "[[controls]]"), ("[end]", "[end]\n[end]"), ("[end]", "  [end]  \n\n"), ('"deny"', '"deny'), ("on =", "On ="), ("say =", "sing ="))]
    with tempfile.TemporaryDirectory() as d:
        for t in texts:
            f = pathlib.Path(d) / "items.toml"; f.write_text(t)
            try: got = read(f)
            except ValueError: got = None
            except Exception as x: raise SystemExit(f"{x!r} for {t!r}")
            yield {"text": t, "items": got}


if __name__ == "__main__":
    changes = [{"text": t, "new": n, "is": change(t, n)} for t in ("This is a draft.", "ab ab", "", "a$1b") for n in (["draft", "final"], ["(a)(b)", r"\2$1\1"], ["(?P<x>a)", r"<\g<x>>"], ["$", "!"], ["b", "\\\\"], "new")]
    places = [{"text": t, "is": place(t)} for t in PLACES + GLOBS if t]
    pathlib.Path(sys.argv[1]).write_text(json.dumps({"made by": "research/agent-configuration/024-one-form-for-every-file/form/cases.py", "cases": [one() for _ in range(3000)], "changes": changes, "places": places, "files": list(files())}, separators=(",", ":")) + "\n")
