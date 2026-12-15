"""Opt-in executable comparison on Linux. No provider, personal profile or remote endpoint."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layouts as L

DIGESTS = {
    "node/node_modules/@google/gemini-cli-core/dist/src/policy/policy-engine.js":
        "6f8080e3dde47f6f5de30c1df907b5e215d7d3b539cb5b1baeb60a7a82e95acb",
    "node/node_modules/@google/gemini-cli-core/dist/src/utils/memoryDiscovery.js":
        "a1b14cd1e3aebc560ec5d28cbdfdf6648345fcf634efa5c2e1cb0342bd8c7b45",
    "node/node_modules/@earendil-works/pi-coding-agent/dist/core/resource-loader.js":
        "f4d6f61e01e55c0878e5d0a0700c529ba59ad5c55b238efd08af13f118b38af7",
    "packages-kimi-cli/kimi_cli/soul/agent.py":
        "47d4d2cada5bc00e3330c46f03cf4f91d020316323395ff2251d0176ac33500a",
    "packages-openhands-sdk/openhands/sdk/skills/skill.py":
        "0c3b25ed4064df4471f85b9f1f0b5e8b62cd58968c0575c53cd9baec65f4ba26",
    "packages-mistral-vibe/vibe/core/config/harness_files/_harness_manager.py":
        "4ab122f561ade0a65631e093e84690c41d935478dc1807bfe8963d5a5d9453ca",
    "simple.py": L.SOURCE,
}
BINARY = {"codex": "3a06dba71debee8e224a2456767df20081b94478eae5341af05a8ba5f132885f",
          "old": "880819aab735adcf16f36cd628940b9f1e652a36c01d10a5d32f83cc84902971"}
HELPERS = {
    "codex": ("474a5207b4124f527318bf391460727269e56a9654238f412009926824e62052",
              "91440e8db05c79252bc38ecc991b327db5c84f632afc64fd1024b13e8a74e059"),
    "old": ("ffc1ad7023864bfc209c408887d6834a8f644201eff4432fb9558b7f1c40e9dc",
            "4cb5c1c1fcfe4cd28450a9f559dc23c17b7e29dd1ce21fdd4dfb380a32a7605c"),
}
NODE = "bc17c508ffeed0ec622934f9b7fa72f8e78da65350e63c3eceb56fa688aa5e12"
ROLES = L.ALL + ("rules-rise", "rules-fall", "rules-codex", "rules-old")


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def command(lab, mode, workers, new, old):
    lab = Path(lab).resolve()
    if not 1 <= workers <= 16 or not __debug__:
        raise ValueError("use 1 to 16 workers with assertions enabled")
    assert all(digest(lab/name) == sha for name, sha in DIGESTS.items())
    args = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv",
            "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
            "--symlink", "usr/bin", "/bin", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
            "--tmpfs", "/work", "--dir", "/work/home", "--chdir", "/work", "--setenv", "HOME", "/work/home",
            "--setenv", "PATH", "/tools:/usr/bin:/bin", "--setenv", "LANG", "C.UTF-8",
            "--setenv", "LITELLM_LOCAL_MODEL_COST_MAP", "True", "--setenv", "OPENHANDS_SUPPRESS_BANNER", "1",
            "--ro-bind", str(HERE), "/study", "--ro-bind", str(lab/"simple.py"), "/lab/simple.py"]
    family = mode.removeprefix("rules-")
    if family in BINARY:
        src = Path(old if family == "old" else new).resolve()
        assert digest(src/"codex") == BINARY[family]
        assert tuple(digest(src/name) for name in ("codex-code-mode-host", "codex-exec-server")) == HELPERS[family]
        folder = "/old" if family == "old" else "/new"
        for file in ["codex", "codex-code-mode-host", "codex-exec-server"]:
            args += ["--ro-bind", str(src/file), folder + "/" + file]
    elif family in ("vibe", "kimi", "openhands"):
        pkg = "packages-" + {"vibe": "mistral-vibe", "kimi": "kimi-cli", "openhands": "openhands-sdk"}[family]
        args += ["--ro-bind", str(lab/pkg), "/lab/" + pkg]
    else:
        node = str(Path(shutil.which("node")).resolve())
        assert digest(node) == NODE
        args += ["--ro-bind", node, "/tools/node", "--ro-bind", str(lab/"node"), "/lab/node"]
    return args + ["python3", "-IB", "/study/inside.py", mode, str(workers)]


def stream(args, jobs):
    proc = subprocess.run(args, input=L.canonical(jobs), text=True, stdout=subprocess.PIPE, check=True)
    rows = list(map(json.loads, proc.stdout.splitlines()))
    assert len(rows) == len(jobs)
    for row, job in zip(rows, jobs, strict=True):
        if isinstance(job, str):
            assert row["word"] == job
        else:
            assert [row["mask"], row["cwd"]] == list(job[:2])
    return rows


def collect(args):
    mode = args.mode
    jobs = list(L.directions()) if mode.startswith("rules-") else [(k, i, None) for k, i in L.cases()]
    cmd = command(args.lab, mode, args.workers, args.new, args.old)
    if args.repeat:
        jobs.reverse()
    n = args.batch
    assert n > 0
    args.out.mkdir(parents=True, exist_ok=True)
    for start in range(0, len(jobs), n):
        dest = args.out / f"{mode}-{args.repeat}-{start:04d}.json"
        batch = jobs[start:start+n]
        if dest.exists():
            data = json.loads(dest.read_text())
            assert data["input"] == json.loads(L.canonical(batch)) and data["mode"] == mode
            assert len(data["rows"]) == len(batch)
            continue
        results = stream(cmd, batch)
        record = dict(input=batch, mode=mode, repeat=args.repeat, rows=results)
        with dest.open("x") as f:
            print(L.canonical(record), file=f)
        print(mode, args.repeat, start+len(batch), len(jobs), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=ROLES)
    p.add_argument("repeat", type=int, choices=[0, 1])
    p.add_argument("lab", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--batch", type=int, default=64)
    p.add_argument("--new", help="directory holding Codex 0.177.4 and both helpers")
    p.add_argument("--old", help="directory holding Codex 0.170.0 and both helpers")
    collect(p.parse_args())
