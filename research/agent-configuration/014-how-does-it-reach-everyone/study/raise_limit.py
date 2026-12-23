"""Codex drops the end of a long AGENTS.md. Does the line that `gal scan` prints bring it back? Types that line in each project and starts the real Codex.

    python3 study/raise_limit.py RAW GAL OUT.json     RAW: the folder with popular.json, GAL: our program. OUT holds counts only.

No model is asked and no account is used. Of each project only AGENTS.md is copied. Its settings for Codex are read as text, to see whether they raise the
limit already."""
import concurrent.futures as cf, json, os, pathlib, re, subprocess, sys, tempfile

flat = lambda t: re.sub(r"\s+", " ", t).strip()
LINE = re.compile(r"^    (mkdir -p \.codex && echo '(project_doc_max_bytes = \d+)' > \.codex/config\.toml)$", re.M)


def words(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict): yield from (w for v in x.values() for w in words(v))
    elif isinstance(x, list): yield from (w for v in x for w in words(v))


def one(job):
    project, gal = job; text = project["texts"].get("AGENTS.md", "")
    if len(text) < 60: text = project["texts"].get(text.strip().removeprefix("./"), text)  # a link to another file
    with tempfile.TemporaryDirectory() as base:
        root, home = pathlib.Path(base).resolve() / "project", pathlib.Path(base) / "home/.codex"; home.mkdir(parents=True)
        for d in ("objects", "refs"): (root / ".git" / d).mkdir(parents=True)
        (root / ".git/HEAD").write_text("ref: refs/heads/main\n"); (root / "AGENTS.md").write_text(text)
        env = {"PATH": os.environ["PATH"], "HOME": str(home.parent), "CODEX_HOME": str(home), "TERM": "dumb"}
        start = lambda *a: subprocess.run(a, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=90).stdout
        scan = lambda: start(gal, "scan", "--for", "codex")
        last = [flat(l) for l in text.splitlines() if len(flat(l)) > 12][-1]
        def whole(trusted): return last in flat("\n".join(words(json.loads(start("codex", *(["-c", f'projects={{"{root}"={{trust_level="trusted"}}}}'] if trusted else []), "debug", "prompt-input", "hello")))))
        before, told = whole(True), LINE.search(scan())
        got = {"AGENTS.md names the setting": "project_doc_max_bytes" in text, "already raised": bool(re.search(r"^\s*project_doc_max_bytes", project.get("codex config") or "", re.M)), "whole before": before, "a line to type": bool(told)}
        if told:
            subprocess.run(["sh", "-c", told[1]], cwd=root, check=True)
            got |= {"whole after": whole(True), "whole after, in a project the person hasn't trusted": whole(False), "gal scan has nothing to add": "too long" not in scan()}
        return got


def main(raw, gal, out):
    projects = [p for p in json.loads((pathlib.Path(raw) / "popular.json").read_text()) if p["cut"]]
    with cf.ThreadPoolExecutor(8) as ex: rows = list(ex.map(one, [(p, str(pathlib.Path(gal).resolve())) for p in projects]))
    keys = dict.fromkeys(k for r in rows for k in r); version = subprocess.run(["codex", "--version"], capture_output=True, text=True).stdout.strip()
    pathlib.Path(out).write_text(json.dumps({"projects that Codex cut": len(rows), "codex": version, "files read on": "2026-12-23"} | {k: sum(r.get(k, False) for r in rows) for k in keys}, indent=1) + "\n"); print(pathlib.Path(out).read_text())


if __name__ == "__main__": main(*sys.argv[1:])
