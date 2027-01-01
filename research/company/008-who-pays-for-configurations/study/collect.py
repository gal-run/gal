"""Read public agent files for a new draw or the recorded projects. Read-only on GitHub.

    python3 collect.py --replay SAMPLE_JSON OUT_DIR   # your own saved sample
    python3 collect.py --fresh OUT_DIR    # new draw (also the historical default)

Both modes require POSIX file permissions and the signed-in GitHub CLI.
Raw texts stay in OUT_DIR and must remain private."""
import argparse, concurrent.futures as cf, datetime, json, os, pathlib, random, re, subprocess, time

SINCE = "2026-12-01"
SEED = 20261223
QUERY = """%s: repository(owner: %s, name: %s) { nameWithOwner isPrivate stargazerCount isFork isArchived pushedAt
  primaryLanguage { name } defaultBranchRef { target { oid } } }"""
TREES = {"root": "", "claude": ".claude", "cursor": ".cursor/rules", "github": ".github"}
TEXTS = ["AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md", ".claude/settings.json"]


def gh(*args, tries=4):
    for n in range(tries):
        r = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
        try:
            reply = json.loads(r.stdout)
            if r.returncode == 0 and isinstance(reply, dict):
                return reply
        except ValueError:
            pass
        time.sleep(5 * (n + 1))
    raise SystemExit("GitHub did not return a usable response")


def search(q, page=1, per=100, sort=None):
    args = ["-X", "GET", "search/repositories", "-f", f"q={q} is:public", "-F", f"per_page={per}", "-F", f"page={page}"]
    d = gh(*args, *(["-f", f"sort={sort}"] if sort else []))
    if "items" not in d:                       # the search allows 30 questions a minute
        time.sleep(30)
        d = gh(*args, *(["-f", f"sort={sort}"] if sort else []))
    if d.get("incomplete_results") is not False or not isinstance(d.get("items"), list):
        raise ValueError("incomplete search response")
    return [r["full_name"] for r in d["items"]]


def popular():
    return [n for page in range(1, 11) for n in search(f"stars:>1000 pushed:>={SINCE} archived:false", page, sort="stars")]


def ordinary():
    rng, first, last = random.Random(SEED), datetime.date(2015, 1, 1), datetime.date(2026, 12, 1)
    days = [first + datetime.timedelta(rng.randrange((last - first).days)) for _ in range(100)]
    out = []
    for d in days:
        out += search(f"created:{d} stars:100..999 pushed:>={SINCE} archived:false", per=10)
        time.sleep(2.1)
    return out


def fields(ref):
    trees = [f'{key}: object(expression: "{ref}:{path}") {{ ...on Tree {{ entries {{ name mode }} }} }}'
             for key, path in TREES.items()]
    blobs = [f't{i}: object(expression: "{ref}:{path}") {{ ...on Blob {{ text isTruncated }} }}'
             for i, path in enumerate(TEXTS)]
    return " ".join(trees + blobs)


def response(query, names):
    reply = gh("graphql", "-f", "query=" + query)
    data = reply.get("data")
    if reply.get("errors") or not isinstance(data, dict):
        raise ValueError("incomplete GraphQL response")
    results = []
    for i, name in enumerate(names):
        row = data.get(f"r{i}")
        if (not isinstance(row, dict) or row.get("isPrivate") is not False
                or str(row.get("nameWithOwner", "")).casefold() != name.casefold()):
            raise ValueError("missing, private or mismatched project")
        results.append(row)
    return results


def read(names):
    """Discover the revision first. Read all subsequent content at that revision."""
    q = "{" + "\n".join(QUERY % (f"r{i}", json.dumps(o), json.dumps(r))
                         for i, (o, r) in enumerate(n.split("/") for n in names)) + "}"
    records = response(q, names)
    pins = []
    for row in records:
        sha = ((row.get("defaultBranchRef") or {}).get("target") or {}).get("oid")
        if (not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha)
                or not isinstance(row.get("stargazerCount"), int)
                or not isinstance(row.get("pushedAt"), str) or "primaryLanguage" not in row
                or not all(isinstance(row.get(k), bool) for k in ("isFork", "isArchived"))):
            raise ValueError("missing project metadata or revision")
        pins.append([row["nameWithOwner"], row["stargazerCount"], sha])
    content = replay_batch(pins)
    for project_row, record in zip(content, records, strict=True):
        project_row["language"] = (record["primaryLanguage"] or {}).get("name")
    return [(row, kept(meta)) for row, meta in zip(content, records, strict=True)]


def project(v):
    tree = lambda k: {e["name"]: e["mode"] for e in ((v.get(k) or {}).get("entries") or [])}
    texts = {t: v[f"t{i}"]["text"] for i, t in enumerate(TEXTS) if (v.get(f"t{i}") or {}).get("text") is not None}
    return {"name": v["nameWithOwner"], "stars": v["stargazerCount"], "language": (v["primaryLanguage"] or {}).get("name"),
            "commit": ((v["defaultBranchRef"] or {}).get("target") or {}).get("oid"), "texts": texts,
            **{k: tree(k) for k in ("root", "claude", "cursor", "github")}}


def kept(v):
    return not v["isFork"] and not v["isArchived"] and v["pushedAt"] >= SINCE


def pinned_query(rows):
    parts = []
    for i, (name, _, sha) in enumerate(rows):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name) or not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise ValueError("invalid project or unpinned revision")
        owner, repo = name.split("/")
        parts.append(f'r{i}: repository(owner: {json.dumps(owner)}, name: {json.dumps(repo)}) {{ '
                     f'nameWithOwner isPrivate revision: object(oid: "{sha}") {{ ...on Commit {{ oid }} }} {fields(sha)} }}')
    return "{\n" + "\n".join(parts) + "\n}"


def replay_batch(rows):
    results = response(pinned_query(rows), [row[0] for row in rows])
    projects = []
    for result, (name, stars, sha) in zip(results, rows, strict=True):
        if ((result.get("revision") or {}).get("oid") != sha
                or not isinstance((result.get("root") or {}).get("entries"), list)):
            raise ValueError("commit or root unavailable")
        for key in TREES:
            if key not in result or (result[key] is not None and not isinstance(result[key].get("entries"), list)):
                raise ValueError("incomplete tree response")
        for j in range(len(TEXTS)):
            key = f"t{j}"
            if key not in result or (result[key] is not None and
                                    (result[key].get("isTruncated") is not False or result[key].get("text") is None)):
                raise ValueError("missing or truncated blob response")
        # Use stars from the draw. Only fresh metadata includes a language.
        projects.append(project(dict(result, nameWithOwner=name, stargazerCount=stars,
                                     primaryLanguage=None, defaultBranchRef={"target": {"oid": sha}})))
    return projects


def require_posix():
    if os.name != "posix":
        raise OSError("collection requires POSIX owner-only file permissions")


def verify_private(info):
    if info.st_uid != os.geteuid() or info.st_mode & 0o077:
        raise PermissionError("collection output must be private to the current user")


def require_new(out):
    require_posix()
    if out.exists() or out.is_symlink():
        raise FileExistsError("collection requires a new private directory")


def save(out, sample, answers):
    # Both groups have passed validation. Refuse any path created during the read.
    require_posix()
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    verify_private(out.stat())
    for name, value in [*answers.items(), ("sample", sample)]:
        with open(out / f"{name}.json", "x", encoding="utf-8",
                  opener=lambda path, flags: os.open(path, flags, 0o600)) as stream:
            verify_private(os.fstat(stream.fileno()))
            json.dump(value, stream, indent=0 if name == "sample" else None)
            stream.write("\n")


def replay(out, manifest):
    require_new(out)
    sample = json.loads(manifest.read_text())
    groups = {}
    for key in ("popular", "ordinary"):
        group = sample[key]
        rows = group["projects"] if isinstance(group, dict) else group
        if not rows or len({row[0].casefold() for row in rows}) != len(rows):
            raise ValueError("empty sample or duplicate projects")
        pinned_query(rows)  # validate the whole manifest before any request
        groups[key] = rows
    answers = {}
    for key, rows in groups.items():
        answers[key] = [p for i in range(0, len(rows), 10) for p in replay_batch(rows[i:i + 10])]
    save(out, sample, answers)


def main(out):
    require_new(out)
    sample, answers = {}, {}
    for name, draw in (("popular", popular), ("ordinary", ordinary)):
        names = list({n.casefold(): n for n in draw()}.values())
        if not names:
            raise ValueError("empty project draw")
        packs = [names[i:i + 10] for i in range(0, len(names), 10)]
        with cf.ThreadPoolExecutor(4) as ex:
            seen = [v for part in ex.map(read, packs) for v in part]
        if len(seen) != len(names):
            raise ValueError("incomplete project draw")
        rows = [row for row, include in seen if include]
        if not rows:
            raise ValueError("no eligible projects in sample")
        answers[name] = rows
        sample[name] = {"found": len(names), "read": len(seen), "kept": len(rows),
                        "projects": [[r["name"], r["stars"], r["commit"]] for r in rows]}
    sample["at"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    save(out, sample, answers)
    for name in answers:
        print(name, {k: v for k, v in sample[name].items() if k != "projects"}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fresh", action="store_true", help="draw new samples")
    mode.add_argument("--replay", type=pathlib.Path, metavar="SAMPLE_JSON", help="use your own saved manifest")
    parser.add_argument("out", type=pathlib.Path)
    args = parser.parse_args()
    if args.replay is not None:
        replay(args.out, args.replay)
    else:
        main(args.out)
