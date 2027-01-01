"""Prepare one revision locally. Both the reader and the test runner are trusted adapters."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile, mkdtemp


class Stop(ValueError):
    pass


def require(ok, why):
    if not ok:
        raise Stop(why)


def plan(included, ahead, same_tree):
    if included:
        return "included"
    if same_tree:
        return "inspect"
    return "reuse" if ahead else "combine"


def ready(stable, eligible, held, reviewed, capacity, checked, intact):
    return held is False and all(x is True for x in
        (stable, eligible, reviewed, capacity, checked, intact))


def slot(occupied, same):
    return ("existing" if same else "busy") if occupied else "create"


def copies(stable, authority, mirror, included_a, included_m):
    if not stable:
        return "moved"
    if authority and mirror:
        return "exact"
    if (authority or included_a) and (mirror or included_m):
        return "included"
    return "pending" if authority or included_a else "unconfirmed"


def encode(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def oid(value):
    return type(value) is str and re.fullmatch("[0-9a-f]{40}", value) and value != "0"*40


def store(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)
    fd = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


ENV = dict(PATH="/usr/bin:/bin", GIT_ALLOW_PROTOCOL="file", GIT_TERMINAL_PROMPT="0",
           GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_NO_REPLACE_OBJECTS="1",
           GIT_NO_LAZY_FETCH="1", LC_ALL="C")


def git(repo, *args, data=None, env=None, predicate=False):
    cmd = ["git", "-C", str(repo), *args]
    result = subprocess.run(cmd, input=data, capture_output=True, env=dict(ENV, **(env or {})), timeout=120)
    if predicate and result.returncode in (0, 1):
        return result.returncode == 0
    require(result.returncode == 0, "Git refused " + args[0])
    return result.stdout.strip().decode("ascii")


def ancestor(repo, first, last):
    require(oid(first) and oid(last), "ancestry inputs")
    return git(repo, "merge-base", "--is-ancestor", first, last, predicate=True)


def tree(repo, commit):
    require(oid(commit), "commit")
    require(git(repo, "cat-file", "-t", commit) == "commit", "commit type")
    return git(repo, "rev-parse", commit+"^{tree}")


def validate(frame):
    for k in ("project", "target", "impact", "policy", "review", "profile"):
        require(type(frame[k]) is str and frame[k].strip(), k)
    for k in ("base", "head", "mirror", "base_tree", "head_tree"):
        require(oid(frame[k]), k)
    require(frame["mirror"] == frame["base"], "mirror differs")
    require(type(frame["number"]) is int and frame["number"] > 0, "request")
    require(type(frame["release"]) is bool, "release assessment")
    names = frame["checks"]
    require(type(names) is list and names and all(type(n) is str and
            re.fullmatch("[a-z][a-z0-9-]{0,48}", n) for n in names) and
            len(names) == len(set(names)), "check plan")
    require(frame["held"] is False, "hold")


def candidate(repo, frame):
    base, head = frame["base"], frame["head"]
    require(tree(repo, base) == frame["base_tree"] and tree(repo, head) == frame["head_tree"],
            "object disagreement")
    if ancestor(repo, head, base):
        return plan(True, False, False), head, frame["head_tree"]
    ahead = ancestor(repo, base, head)
    proposed = frame["head_tree"] if ahead else git(repo, "merge-tree", "--write-tree", base, head)
    require(oid(proposed), "merge tree")
    mode = plan(False, ahead, proposed == frame["base_tree"])
    require(mode != "inspect", "same tree with different history")
    if mode == "reuse":
        return mode, head, proposed
    # Identical inputs produce the same review artifact across retries.
    timestamp = max(int(git(repo, "show", "-s", "--format=%ct", x)) for x in (base, head)) + 1
    identity = frame["integrator"]
    require(all(type(identity[k]) is str and identity[k].strip() and
                not re.search(r"[\x00-\x1f<>]", identity[k]) for k in ("name", "email")), "identity")
    env = {"GIT_"+role+"_"+k.upper():value for role in ("COMMITTER", "AUTHOR")
           for k, value in dict(name=identity["name"], email=identity["email"],
                                date=f"@{timestamp} +0000").items()}
    message = f"Integrate change #{frame['number']} on the reviewed base\n".encode()
    commit = git(repo, "commit-tree", proposed, "-p", base, "-p", head, data=message, env=env)
    require(tree(repo, commit) == proposed and
            git(repo, "show", "-s", "--format=%P", commit) == base+" "+head, "integration identity")
    return mode, commit, proposed


def clean(work, commit, expected):
    return (git(work, "rev-parse", "HEAD") == commit and tree(work, commit) == expected
            and not git(work, "status", "--porcelain=v1", "--untracked-files=all", "--ignored"))


def allowed(f, stable, checked, intact):
    return ready(stable, f["eligible"], f["held"], f["reviewed"], f["capacity"], checked, intact)


def verify_record(path):
    record = json.loads((path/"record.json").read_bytes())
    require(digest(encode(record)) == path.name, "record identity")
    f = record["input"]
    validate(f)
    require([r["name"] for r in record["outcomes"]] == f["checks"], "incomplete results")
    for r in record["outcomes"]:
        require(type(r["exit"]) is int and r["exit"] == 0 and
                digest((path/(r["name"]+".log")).read_bytes()) == r["log"], "evidence changed")
    require(allowed(f, True, True, clean(path/"work", record["commit"], record["tree"])),
            "checkout changed")
    require(candidate(path/"work", f) == (record["mode"], record["commit"], record["tree"]),
            "candidate changed")
    return record


def current(root):
    key = (root/"current").read_text().strip()
    require(re.fullmatch("[0-9a-f]{64}", key), "record pointer")
    return root/key


def prepare(root, repo, read, run_check, *, existing_only=False):
    """One root per destination. A failed observation never grants permission."""
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (root/"lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        f = json.loads(encode(read()))
        validate(f)
        base, head = f["base"], f["head"]
        require(tree(repo, base)==f["base_tree"] and tree(repo, head)==f["head_tree"], "source mismatch")
        if ancestor(repo, head, base):
            require(not existing_only and encode(read()) == encode(f), "already included or moved")
            return dict(state="included", commit=head, tree=f["head_tree"], input=f)
        require(allowed(f, True, True, True), "review, eligibility or capacity")
        if (root/"current").exists():
            old = current(root)
            last = verify_record(old)
            previous = last["input"]
            require((f["project"], f["target"]) == (previous["project"], previous["target"]),
                    "destination mismatch")
            same = encode(f) == encode(previous)
            occupied = previous["base"] == base and (same or previous["number"] != f["number"])
            action = slot(occupied, same)
            require(action != "busy", "another decision is pending")
            if action == "existing":
                require(encode(read()) == encode(f), "observation moved")
                return dict(state=action, id=old.name, **last)
        require(not existing_only, "no current record")
        folder = Path(mkdtemp(prefix="attempt-", dir=root))
        work = folder/"work"
        git(folder, "clone", "--no-checkout", "--no-hardlinks", "--template=", "--quiet",
            "--", str(Path(repo).resolve()), "work")
        require(not (work/".git/objects/info/alternates").exists(), "shared objects")
        git(work, "remote", "remove", "origin")
        mode, commit, proposed = candidate(work, f)
        git(work, "checkout", "--detach", "--quiet", commit)
        require(clean(work, commit, proposed), "initial checkout")
        outcomes = []
        for name in f["checks"]:
            command, code, log = run_check(work, name, commit, json.loads(encode(f)))
            require(type(command) is str and command.strip() and type(code) is int
                    and type(log) is bytes, "check runner")
            store(folder/(name+".log"), log)
            outcomes.append(dict(name=name, command=command, exit=code, log=digest(log)))
            store(folder/"progress.json", encode(outcomes))
            require(code == 0, "check failed: "+name)
            require(clean(work, commit, proposed), "checkout changed")
        checked = [o["name"] for o in outcomes] == f["checks"] and all(o["exit"]==0 for o in outcomes)
        intact = all(digest((folder/(o["name"]+".log")).read_bytes()) == o["log"] for o in outcomes)
        stable = encode(read()) == encode(f)
        require(allowed(f, stable, checked, intact), "withdrawn or incomplete")
        record = dict(input=f, mode=mode, commit=commit, tree=proposed, outcomes=outcomes)
        key = digest(encode(record))
        store(folder/"record.json", encode(record))
        path = root/key
        if not path.exists():
            folder.rename(path)
        require(verify_record(path) == record, "receipt")
        store(root/"current", (key+"\n").encode())
        return dict(state="create", id=key, **record)


def verify_copies(repo, commit, expected, read):
    """The adapter independently resolves a commit and tree at each source."""
    require(tree(repo, commit)==expected, "expected tree")
    first = json.loads(encode(read()))
    require(set(first)=={"authority", "mirror"}, "sources")
    facts = []
    for key in ("authority","mirror"):
        tip, observed = first[key]
        require(oid(tip) and oid(observed) and tree(repo, tip)==observed, "source tree")
        facts.append((tip==commit and observed==expected, ancestor(repo, commit, tip)))
    (a,x),(m,y) = facts
    return dict(result=copies(encode(read())==encode(first), a, m, x, y),
                commit=commit, tree=expected, observations=first)
