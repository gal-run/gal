"""Turn the release-specific source observations into a reproducible register."""
from collections import Counter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
EXT = {"py": "Python", "go": "Go", "cc": "C++", "rs": "Rust", "c": "C", "java": "Java"}


def observe(rows):
    components, families, groups = {}, {}, {}
    table = ["# Source register", "", "One linked decision site per selected component. "
             "The symbol identifies the function inside the linked release. "
             "The project name in lower case is its BibTeX key.", "",
             "| Area | Component and release | Responsibility | Language and symbol |",
             "|---|---|---|---|"]
    for row in rows:
        url, tag, name = row["source"], row["release"], row["component"]
        if not url.startswith("https://github.com/") or f"/blob/{tag}/" not in url:
            raise ValueError("release mismatch")
        lang = EXT[url.rsplit(".", 1)[-1]]
        if name in components or lang != row["language"]:
            raise ValueError("duplicate component or source extension mismatch")
        family, group = row["family"], row["group"]
        if families.setdefault(family, lang) != lang:
            raise ValueError("mixed family requires reporting")
        components[name] = lang
        groups.setdefault(group, Counter())[lang] += 1
        table.append(f"| {group} | [{name} {tag}]({url}) | {row['role']} | {lang} · `{row['symbol']}` |")
    counts = {"components": Counter(components.values()), "families": Counter(families.values()), "areas": groups}
    return {"sources-20270101.md": "\n".join(table)+"\n",
            "panel-20270101.json": json.dumps(counts, sort_keys=True, indent=2)+"\n"}


if __name__ == "__main__":
    observed = observe(json.loads((HERE/"observations.json").read_bytes()))
    for name, result in observed.items():
        path = HERE/"data"/name
        if sys.argv[1:] == ["--record"]:
            with path.open("x") as target:
                target.write(result)
        elif path.read_bytes() != result.encode():
            raise ValueError(name)
    print(observed["panel-20270101.json"], end="")
