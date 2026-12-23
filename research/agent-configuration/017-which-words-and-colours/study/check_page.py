"""The numbers in README.md, from the data."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import colours, names
HERE = pathlib.Path(__file__).resolve().parent.parent
page = " ".join((HERE / "README.md").read_text().split()); read = lambda f: json.loads((HERE / "data" / f).read_text()); d = read("colours.json"); before = read("colours-before.json"); got = names.shared()
def says(text): assert text in page, text
low = lambda x: min(min(t["contrast"].values()) for t in x["web"].values()); apart = lambda x, theme: min(v[0] for v in x["web"][theme]["apart"].values())
says(f"| passes, lowest {low(before)} | passes, lowest {low(d)} |")
for theme, name in (("light", "for everybody, light"), ("dark", "The same, dark")): says(f"{name} | **{apart(before, theme)}** | {apart(d, theme)} |")
c = d["choices"]; n = c["terminals"]
for way, key in (("plain colours (before)", "words in the plain colours"), ("bright colours", "words in the bright colours"), ("the terminal's own text colour, with a coloured dot (now)", "words in the terminal's own text colour")): says(f"| {way} | {len(c[key])} of {n} |")
says(f"In {n - len(c['dots in the plain colours that can be seen'])} of {n} terminals at least one of the three dots is faint"); says(f"is always {d['white against the darkest window']}.")
assert min(x["web"][t]["apart"]["normal"][0] for x in (before, d) for t in ("light", "dark")) >= 30
for op, row in (("report", "see what applies"), ("share", "show the result to others")):
    b, s = got[op, "broad"], got[op, "strict"]; says(f"| {row} | {b['agents']} | `{b['word']}`, in {b['by']} | {s['agents']} | `{s['word']}`, in {s['by']} |")
says(f"| test a rule | {got['test', 'broad']['agents']} |"); assert got["close", "broad"]["agents"] == 0
far = min(names.slips(a, b) for a in names.NAMES for b in names.NAMES if a != b); says(f"at least {far} slips from any name")
free = read("free-name.json"); assert not any(l["found"] for l in free["lists"]) and not free["names of packages in Homebrew"]["called gal"]
pages = [l.split("\t") for l in (HERE / "data/pages.tsv").read_text().splitlines()[1:]]; says(f"We read {sum(p[2] == '200' for p in pages)} of the {len(pages)} pages")
print("017: the page says what the data says")
