"""Run the local protocol and compare with the decision rows emitted by Lean."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import study


def artifacts(lean):
    protocol = (HERE / "PROTOCOL.md").read_bytes()
    digest = hashlib.sha256(protocol).hexdigest()
    check = study.require
    check((HERE / "data/protocol-20270101.sha256").read_text().strip() ==
          digest + "  PROTOCOL.md", "protocol changed")
    cases, summary, expected = study.experiment()
    actual = [s for s in lean.splitlines() if s.startswith("cases ")]
    check("sorryAx" not in lean and "error:" not in lean, "proof did not finish")
    check(len(cases) == 1875 and len(actual) == 3 and actual == expected,
          "placement differs from the checked specification")
    check([(b["floor"], b["optimum"]) for b in summary["batches"]] ==
          [(6, 6), (8, 8), (3, 4)], "completion bounds")
    check(summary["release"]["observations"] == [1, 2, None], "release timing")
    table = io.StringIO()
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(["eligible", "cpu_A", "ram_A", "cpu_B", "ram_B", "cloud", "pool", "one"])
    writer.writerows(cases)
    summary["protocol_sha256"] = digest
    return {"cases": table.getvalue(), "results": json.dumps(summary, indent=2) + "\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proof_log", type=Path)
    parser.add_argument("--output", type=Path, help="write new files to an empty directory")
    options = parser.parse_args()
    outputs = artifacts(options.proof_log.read_text())
    for stem, text in outputs.items():
        name = stem + "-20270101." + ("csv" if stem == "cases" else "json")
        if options.output is None:
            study.require((HERE / "data" / name).read_text() == text, "difference in " + name)
        else:
            with (options.output / name).open("x", encoding="utf-8") as f:
                f.write(text)
    print("Placement cases, release observations and schedule witnesses agree.")


if __name__ == "__main__":
    main()
