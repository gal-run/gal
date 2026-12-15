"""M40 and M41 readers. Run in the namespace constructed by collect.py only."""
import asyncio
import concurrent.futures
import contextlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, "/study")
import layouts as L
import recorder as C

ROOT = Path("/work")
TAGS = re.compile(r"LABSIG([0-8])END")


@contextlib.contextmanager
def observe(mode):
    if mode in C.BINS:
        yield lambda root, cwd, home: C.capture(mode, cwd, home)
    elif mode in ("gemini", "default", "pi", "rise", "fall"):
        with subprocess.Popen(["node", "/study/observe.mjs"], text=True, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as p:
            def ask(**spec):
                print(L.canonical(spec), file=p.stdin, flush=True)
                for line in p.stdout:
                    if line.startswith("OBS "):
                        return json.loads(line[4:])
                    if not line.startswith("["):
                        raise ValueError("unframed data")
                raise RuntimeError("closed library pipe")
            try:
                if mode in ("rise", "fall"):
                    yield lambda word: ask(word=word, reverse=mode == "fall")
                else:
                    yield lambda root, cwd, home: (ask(mode=mode, cwd=str(cwd)), False)
            finally:
                p.stdin.close()
                p.wait(timeout=20)
                assert p.returncode == 0
    else:
        package = {"vibe": "mistral-vibe", "kimi": "kimi-cli", "openhands": "openhands-sdk"}[mode]
        sys.path.insert(0, "/lab/packages-" + package)
        if mode == "vibe":
            from vibe.core.config.harness_files._harness_manager import HarnessFilesManager
            manager = HarnessFilesManager()
            def call(root, cwd, home):
                docs = manager._collect_agents_md(cwd, root, stop_inclusive=True)
                return "\n".join(d[1] for d in docs), False
        if mode == "kimi":
            from kimi_cli.soul.agent import load_agents_md, KaosPath
            def call(root, cwd, home):
                return asyncio.run(load_agents_md(KaosPath(str(cwd)))) or "", False
        if mode == "openhands":
            from openhands.sdk.skills.skill import load_project_skills
            def call(root, cwd, home):
                return "\n".join(s.content for s in load_project_skills(cwd) if s.trigger is None), False
        yield call


def read_one(job, call):
    # Subdirectories and file names are held fixed across observers.
    k, i, labels = job
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        repo = Path(tmp) / "fixture"
        dirs = L.build(repo, k, labels)
        cwd = repo / dirs[i]
        data, warning, *extra = call(repo, cwd, Path(tmp) / "home")
        result = dict(mask=k, cwd=i, tags="".join(TAGS.findall(data)), fallback=warning)
        if extra and extra[0]:
            assert k in ("large-root", "large-leaf")
            result["budget"] = extra[0]
        return result


def run(mode, jobs, workers):
    assert not Path("/home").exists()
    assert not Path("/proc/net/route").read_text().splitlines()[1:]
    if mode.startswith("rules-"):
        mode = mode.split("-")[1]
        if mode in C.BINS:
            with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
                repo = Path(tmp)
                L.build(repo, 0)
                for word in jobs:
                    L.dump(C.check(mode, word, repo))
        else:
            with observe(mode) as check:
                for word in jobs:
                    L.dump(check(word))
        return
    assert mode in L.ALL
    with observe(mode) as call:
        if mode in C.BINS:
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                for row in pool.map(lambda j: read_one(j, call), jobs):
                    L.dump(row)
        else:
            for job in jobs:
                L.dump(read_one(job, call))


if __name__ == "__main__":
    run(sys.argv[1], json.load(sys.stdin), int(sys.argv[2]))
