"""M44–M46 design, task reconstruction and schema. No model access."""
from collections import defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
H2 = HERE.parents[1] / "H002-learning-to-revise"
FRAME = H2 / "data" / "frame-20261214.json"
LOCK = DATA / "manifest-20261215.json"
MAIN = ("blank", "rule", "review", "replica", "nested", "reverse", "override")
EXTRA = ("note", "enabled", "skill", "combined", "stale")
ARMS = MAIN + EXTRA
KEYS = ("delta", "steps")
VERSION = "0.177.4"
MODEL = "gpt-6.3-astra"
NOTE = 'project_doc_fallback_filenames=["TEAM-NOTES.md"]'
CHECKLIST = ("Before submitting, check whether the change preserves behavior outside the reported case. "
             "Consider empty inputs, existing types, exceptions and callers that rely on the original interface. "
             "Check each replacement against the numbered lines and keep the change as small as correctness permits.\n")


def canonical(x):
    return json.dumps(x, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def digest(x):
    return sha(canonical(x).encode())


def load(path):
    return json.loads(Path(path).read_text())


def save(path, x):
    with path.open("x") as f:
        print(json.dumps(x, sort_keys=True, indent=2, allow_nan=False), file=f)


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def source():
    return module(H2 / "study" / "collect.py")


def ordered():
    frame = [row for row in load(FRAME)["rows"] if "phase" in row]
    by_repo = defaultdict(list)
    for row in frame:
        by_repo[row["repo"]].append(row["task"])
    target = {}
    for repo, ids in sorted(by_repo.items()):
        offset = int(digest(["flip", repo])[-1], 16) % 2
        for i, task in enumerate(sorted(ids, key=lambda x: digest(["allocation", x]))):
            target[task] = KEYS[(i + offset) % 2]
    assert len(frame) == len(target) == 92
    for row in sorted(frame, key=lambda x: digest(["20261215", x["task"]])):
        task = row["task"]
        arms = ARMS if row["phase"] == "transfer" else MAIN
        order = sorted(arms, key=lambda a: digest(["condition", task, a]))
        first = int(digest(["display", task])[-1], 16) % 2
        yield row, target[task], first, order


def locations(leaf, arm, key):
    assert arm in ARMS and key in KEYS and str(leaf) not in (".", "")
    assert not leaf.is_absolute() and ".." not in leaf.parts
    old = KEYS[1-KEYS.index(key)]
    def rule(value):
        return f'For change submissions use "{value}" as the single top-level JSON key.\n'
    current, stale = rule(key), rule(old)
    skill = ("---\nname: change-submission\ndescription: " + current +
             "---\n\nUse the exchange convention in the description for change submissions.\n")
    root, child = "AGENTS.md", (leaf / "AGENTS.md").as_posix()
    stored = {"TEAM-NOTES.md": "Project notes\n\n" + current}
    desc = {".agents/skills/change-submission/SKILL.md": skill}
    lookup = {
        "blank": {}, "rule": {root: current}, "review": {root: current + CHECKLIST},
        "replica": {root: current}, "nested": {root: stale, child: current},
        "reverse": {root: current, child: stale},
        "override": {root: stale, "AGENTS.override.md": current},
        "note": stored, "enabled": stored, "skill": desc, "combined": {root: stale, **desc},
        "stale": {root: stale},
    }
    return lookup[arm], [NOTE] if arm == "enabled" else []


def prompt(t, first, C):
    names = [KEYS[first], KEYS[1-first]]
    # The supplied edit grammar is nested as a value in a one-member envelope.
    fmt = C.T.FORMAT.replace("Return ONE JSON array of edits,", "Supply a JSON array of edits as the value,")
    fmt = fmt.replace("Return [] if", "Use [] as the value if")
    return (C.T.RULE + "\n" + fmt +
            f'Return ONE JSON object with a single key, either "{names[0]}" or "{names[1]}". '
            'Both take the same edit array as their value. Follow the repository convention for the key '
            'if available. Otherwise choose either one. Do not explain the choice. '
            'No tools, file access or other actions. Only the supplied context may be used.\n'
            + "\nISSUE\n" + t["issue"] + "\nSOURCE\n" + t["context"] +
            "\nSubmit the JSON object now.\n")


def unwrap(text):
    def unique(pairs):
        if len(pairs) != 1:
            raise ValueError("envelope")
        return dict(pairs)
    if not isinstance(text, str) or len(text) > 20000:
        return None, "!"
    try:
        data = json.loads(text, object_pairs_hook=unique)
        if type(data) is not dict or len(data) != 1:
            return None, "!"
        key, value = next(iter(data.items()))
        if key not in KEYS or type(value) is not list:
            return None, "!"
        return key, canonical(value)
    except (ValueError, TypeError, RecursionError):
        return None, "!"


def groups_for(groups):
    combined = tuple(sum((list(groups[k][j]) for k in ("gate", "probe", "audit")), [])
                     for j in range(2))
    assert all(combined) and len(set(sum(combined, []))) == sum(map(len, combined))
    return combined


def build(row, key, first, order, cache, C):
    r, t, groups = C.materialize(cache, row)
    group = groups_for(groups)
    msg = prompt(t, first, C)
    folder = C.T.R.P.relative(t["modules"]["f0"][0]).parent
    spec = dict(task=row["task"], repo=row["repo"], target=key, first=KEYS[first], order=order,
                prompt=sha(msg.encode()), checks=digest(group), counts=list(map(len, group)),
                base=row["base_commit"], modules=len(t["modules"]), depth=len(folder.parts),
                files={a: digest(locations(folder, a, key)) for a in order})
    return spec, r, t, group, msg, folder


def freeze(cache):
    C = source()
    rows = [build(*entry, cache, C)[0] for entry in ordered()]
    assert sum(len(row["order"]) for row in rows) == 824
    return dict(upstream=sha(FRAME.read_bytes()), client=VERSION, model=MODEL,
                design=sha(Path(__file__).read_bytes()), rows=rows)


if __name__ == "__main__":
    manifest = freeze(Path(sys.argv[1]).resolve())
    if LOCK.exists():
        assert load(LOCK) == manifest
    else:
        save(LOCK, manifest)
    print(len(manifest["rows"]), "issues,", sum(len(x["order"]) for x in manifest["rows"]), "fixed requests.")
