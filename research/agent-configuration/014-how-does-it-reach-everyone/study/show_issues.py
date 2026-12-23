"""python3 show_issues.py RAW_DIR FROM TO: the title and the first 400 characters of each issue, without the form's own words."""
import json, pathlib, re, sys
FORM = re.compile(r"^\s*(?:#{1,6} .*|- \[[ xX]\].*|<!--.*?-->|_No response_|\*\*(?:Describe the bug|What happened|Steps|Expected|Environment|Version)[^\n]*)\s*$", re.M)
def body(t):
    t = re.sub(r"<!--.*?-->", " ", t.replace("\r", ""), flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"!?\[([^\]]*)\]\([^)]*\)|https?://\S+", r"\1", FORM.sub(" ", t))).strip()[:400]
rows = [(r, x) for r, d in json.load(open(pathlib.Path(sys.argv[1]) / "issues.json")).items() for x in d.get("picked", [])]
if __name__ == "__main__":
    last = None
    for i, (r, x) in enumerate(rows):
        if int(sys.argv[2]) <= i < int(sys.argv[3]):
            if r != last: print("##", r); last = r
            print(f"{i}| {x['title'][:120]} || {body(x['body'])}")
