"""Join topical reading notes to the dated arXiv and Crossref records."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = json.loads((ROOT / "data/sources-checked-20261214.json").read_text())["sources"]
GROUPS = {
    "interface": "System boundaries",
    "feedback": "Changes within an episode or across trials",
    "search": "Program search as a point of comparison",
    "policy": "Persistent policies and executable designs",
    "updater": "Search and adaptation",
    "evaluation": "Evaluating change across generations",
}


def collect():
    with (ROOT / "study/reading.psv").open() as f:
        records = list(csv.DictReader(f, delimiter="|"))
    with (ROOT / "data/pdf-versions-20261214.csv").open() as f:
        versions = {r["id"]: r["version"] for r in csv.DictReader(f)}
    assert set(versions) == {x["id"] for x in records if not x["id"].startswith("10.")}
    assert len({x["id"] for x in records}) == len(records)
    assert set(GROUPS) == {x["focus"] for x in records}
    for x in records:
        doi = x["id"].startswith("10.")
        x["key"] = ("doi:" if doi else "arXiv:") + x["id"]
        ref = SOURCES[x["key"]]
        x["url"] = ("https://doi.org/" if doi else "https://arxiv.org/abs/") + x["id"]
        if not doi:
            x["url"] += "v" + versions[x["id"]]
        if x["google"]:
            x["proof"] = (
                "https://pubmed.ncbi.nlm.nih.gov/38096900/" if doi else x["url"].replace("/abs/", "/pdf/")
            )
        date = str(ref["year"]) if doi else ref["published"][:10]
        assert ref["resolved"] and date <= "2026-12-14"
        assert not x["microsoft"] or x["microsoft"].startswith(
            "https://www.microsoft.com/en-us/research/publication/"
        )
        x.update(first=ref["authors"][0], date=date)
    assert set(SOURCES) == {x["key"] for x in records}
    return sorted(records, key=lambda x: x["date"])


def render():
    data = collect()
    n = sum(bool(r["microsoft"]) for r in data)
    g = sum(bool(r["google"]) for r in data)
    print("# Selected research on harnesses and recursive improvement")
    print(
        f"\nThis reading list covers {len(data)} distinct papers. We link {n} Microsoft Research publication "
        f"records and identify {g} papers with a Google affiliation in the author list."
    )
    print("These are different inclusion criteria. They support no comparison of institutional output.")
    print(
        "The final column gives our interpretation. Dates are first arXiv postings or the Crossref publication year."
    )
    print("See the [selection method](../sources.md) and [BibTeX](../references.bib).")
    for key, title in GROUPS.items():
        print("\n##", title)
        print("\n| Study | First author and date | What changes or is measured | Implication for H001 |")
        print("|---|---|---|---|")
        for row in data:
            if row["focus"] != key:
                continue
            link = "[{name}]({url})".format(**row)
            if row["microsoft"]:
                link += " · [MSR]({microsoft})".format(**row)
            if row["google"]:
                link += " · [{google}]({proof})".format(**row)
            print(
                ("| " + link + " | {first}, {date} | {intervention} | {design implication} |").format(**row)
            )


if __name__ == "__main__":
    render()
