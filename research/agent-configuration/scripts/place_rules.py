"""E006. Check a document against M14 or reproduce the M13 × M14 placement counts."""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "E006-the-foundation/reference")]
import code_points
import code_rewrite as rewrite
import enforce


def data(folder, name):
    path, = ROOT.glob(f"{folder}-*/data/{name}-20261214.tsv")
    return path


def agents():
    return code_points.agent_points(data("E004", "points-coded"), data("006", "mediation-agents-coded"),
                                    data("E006", "caps-default"))[0]


def errors(doc, points, protection):
    rules = doc["rules"]
    if not isinstance(rules, list) or not rules:
        return ["expected a nonempty list of rules"]
    issues = []
    for r in rules:
        if not isinstance(r, dict) or not all(isinstance(r.get(k), str) and r[k].strip()
                                             for k in ("id", "text", "object", "settles")):
            return ["a rule needs id, text, object and settles"]
        for field in ("judge", "check"):
            if field not in r:
                continue
            value = r[field]
            if not isinstance(value, dict) or not value or enforce.outcome(r) == "guidance":
                return [f"{r['id']}: invalid {field}"]
            if field == "judge" or value.get("kind") == "command":
                argv = value.get("argv")
                if not isinstance(argv, list) or not argv or not all(isinstance(x, str) and x for x in argv):
                    issues.append(f"{r['id']}: invalid argv")
                if value.get("on_error", "refuse") not in ("refuse", "abstain"):
                    issues.append(f"{r['id']}: unknown error policy")
            else:
                try:
                    re.compile(value.get("pattern"))
                except (TypeError, re.error):
                    issues.append(f"{r['id']}: invalid pattern")
                if value.get("kind") in ("absent", "present") and r["object"] not in ("files", "reply"):
                    issues.append(f"{r['id']}: pattern needs files or reply")
    issues.extend(enforce.problems(doc))
    if protection != "protected":
        issues.append("mechanism settings reachable or protection unknown")
    for r in doc["rules"]:
        if enforce.outcome(r) in ("exact", "judged") and not enforce.place(r, points):
            issues.append(f"{r['id']}: no point for {r['object']} / {r['settles']}")
    return issues


def corpus():
    # Apply M14's interpretation of the coded objects. A file or reply code
    # describes a deliverable here. A command of form B requires event order.
    rw = rewrite.load(data("E005", "rewrite-coded"))
    for key, r in rewrite.load_rules(data("E003", "rules-coded")).items():
        if r["rule"] != "R":
            continue
        group = rewrite.OUTCOMES.index(rewrite.outcome(r, rw.get(key)))
        if group == 3:
            yield group, dict(object="none", settles="none")
            continue
        obj = dict(F="files", U="reply", H="history", C="commands", A="access")[r["object"]]
        settles = "handover"
        if obj == "commands":
            settles = "order" if r["form"] == "B" else "action"
        if obj == "access":
            settles = "action" if r["form"] == "S" else "order"
        yield group, dict(object=obj, settles=settles)


def matrix():
    rows = list(corpus())
    print("agent\texact\tif_stated\tjudged\tguidance")
    for agent, points in sorted(agents().items(), key=lambda item: int(item[0][1:])):
        counts = [0] * 4
        for group, rule in rows:
            if group == 3 or enforce.place(rule, points | {"host"}):
                counts[group] += 1
        print(agent, *counts, sep="\t")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", nargs="?")
    parser.add_argument("--agent", choices=agents())
    parser.add_argument("--host", action="store_true", help="count a separately gated merge as a release")
    parser.add_argument("--settings", choices=["protected", "reachable"], help="external integrity assessment")
    args = parser.parse_args()
    if not args.document and not args.agent:
        matrix()
        return 0
    if not args.document or not args.agent:
        parser.error("supply both a rule document and --agent")
    points = agents()[args.agent] | ({"host"} if args.host else set())
    doc = enforce.load(args.document)
    issues = errors(doc, points, args.settings)
    if issues:
        for issue in issues:
            print(issue, file=sys.stderr)
        return 1
    for rule in doc["rules"]:
        print(rule.get("id"), enforce.outcome(rule), enforce.place(rule, points) or "-", sep="\t")
    return 0


if __name__ == "__main__":
    sys.exit(main())
