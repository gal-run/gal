"""N1, N3 and N4: is there a shared word, is each name far from the others, and does each name mean one thing? Prints what README.md says."""
import collections, csv, itertools, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent.parent; GAL = HERE.parent.parent.parent / "products/gal"
NAMES = ("scan", "apply", "send", "follow"); AGENTS = 27

def shared():
    """Study 013's rule: 14 of 27 agents have such a command, more than half of them use the word, under the broad and the strict rule."""
    rows = list(csv.DictReader(open(HERE / "data/commands.tsv"), delimiter="\t", quoting=csv.QUOTE_NONE)); out = {}
    for op in ("report", "close", "test", "share"):
        for rule in ("broad", "strict"):
            use = [r for r in rows if r["operation"] == op and (rule == "broad" or r["strict"] == "yes")]
            word = collections.Counter(w for w, _ in {(r["word"], r["agent"]) for r in use}); agents = len({r["agent"] for r in use}); top = max(word.items(), key=lambda x: (x[1], x[0]), default=("", 0))
            out[op, rule] = {"agents": agents, "word": top[0], "by": top[1], "wins": agents >= 14 and top[1] * 2 > agents}
    return out

def slips(a, b):
    """The fewest slips (one more, one less, one changed, two neighbours swapped) from one word to another."""
    d = {(i, 0): i for i in range(len(a) + 1)} | {(0, j): j for j in range(len(b) + 1)}
    for i, j in itertools.product(range(1, len(a) + 1), range(1, len(b) + 1)):
        d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
        if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]: d[i, j] = min(d[i, j], d[i - 2, j - 2] + 1)
    return d[len(a), len(b)]

def other_meanings():
    """Places in the documentation where a name of ours stands as part of another thing's name."""
    other = re.compile(r"\b(?:lock ?files?|locksmith|file locks?|scan(?:ner|ning) (?:tool|engine)|virus scan|send ?mail|try/catch|(?:Cargo|package|yarn|uv|poetry)[.-]lock)\b", re.I)
    return [(f.name, m.group(0)) for f in [*sorted((GAL / "docs").glob("*.md")), GAL / "README.md"] for m in other.finditer(f.read_text())]

if __name__ == "__main__":
    got = shared()
    for (op, rule), x in got.items(): print(f"{op:7}{rule:7}", x)
    far = {(a, b): slips(a, b) for a, b in itertools.combinations(NAMES, 2)}; print("slips", far)
    assert not any(got[op, "broad"]["wins"] and got[op, "strict"]["wins"] and got[op, "broad"]["word"] == got[op, "strict"]["word"] for op in ("report", "close", "test", "share")), "there is a shared word: use it"
    assert min(far.values()) >= 2, far
    assert not other_meanings(), other_meanings()
    main = (GAL / "cli/src/main.rs").read_text(); assert all(f'"{n}"' in main for n in NAMES), "the command has other names than this study"
