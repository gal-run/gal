"""Opt-in collection for fixed research subjects. Run only with authorization and existing quota."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design as D

BINARY = "3a06dba71debee8e224a2456767df20081b94478eae5341af05a8ba5f132885f"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def collect(C, t, folder, msg, arm, key, worklog):
    E = C.E
    rec = dict(started=now(), client="codex", requested=D.MODEL, version=D.VERSION, effort="medium",
               prompt=D.sha(msg.encode()))
    with tempfile.TemporaryDirectory(prefix="maintenance-", dir="/tmp") as tmp:
        root = Path(tmp)
        cwd = root / folder
        for name, lines in t["modules"].values():
            path = root / C.T.R.P.relative(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("".join(lines))
        files, flags = D.locations(folder, arm, key)
        rec.update(layout=D.digest([files, flags]))
        for name, body in files.items():
            path = root / C.T.R.P.relative(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x") as f:
                f.write(body)
        subprocess.run(["git", "-c", "init.templateDir=", "init", "-q"], cwd=root, env=E.ENV, check=True)
        cmd = E.command("codex")
        assert cmd[-1] == "-" and cmd[0] == "codex" and D.MODEL == E.MODELS["codex"]
        if flags:
            cmd[-1:-1] = ["-c", flags[0]]
        before = E.snapshot(root)
        assert not any(v == "symlink" for v in before.values())
        C.write(worklog / "before.json", dict(path=tmp, snapshot=before, args=cmd, request=rec))
        start = time.monotonic()
        try:
            result = subprocess.run(cmd, cwd=cwd, env=E.ENV, input=msg, text=True,
                                    capture_output=True, timeout=150)
            rec.update(C.wire("codex", result))
            for line in result.stdout.splitlines():
                event = json.loads(line)
                if event.get("type") == "rate_limit_event":
                    info = event.get("rate_limit_info") or {}
                    if info.get("status") == "rejected" or info.get("isUsingOverage"):
                        rec["status"] = "quota"
        except subprocess.TimeoutExpired:
            rec["status"] = "timeout"
        except (ValueError, TypeError, OSError):
            rec["status"] = "client_error"
        rec.update(seconds=round(time.monotonic()-start, 3), unchanged=E.snapshot(root) == before)
        if not rec["unchanged"]:
            rec["status"] = "isolation"
    return rec


def main(args):
    os.umask(0o077)
    assert __debug__ and args.confirm == "included-quota-only"
    cache, root = args.cache.resolve(), args.private.resolve()
    assert D.sha(Path(shutil.which("codex")).resolve().read_bytes()) == BINARY
    lock = D.load(D.LOCK)
    assert D.freeze(cache) == lock and D.MODEL == lock["model"]
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    C = D.source()
    marker = root / "inflight.json"
    stop = root / "STOP"
    if marker.exists() or stop.exists():
        raise RuntimeError("previous interruption or client stop")
    campaign = D.sha(D.LOCK.read_bytes())
    if not (root/"source.json").exists():
        C.write(root/"source.json", dict(start=now(), campaign=campaign, binary=BINARY))
    assert D.load(root/"source.json")["campaign"] == campaign
    i = 0
    for entry, spec in zip(D.ordered(), lock["rows"], strict=True):
        task, key = spec["task"], spec["target"]
        check, _, t, _, msg, folder = D.build(*entry, cache, C)
        assert check == spec
        for arm in spec["order"]:
            info = dict(task=task, arm=arm, index=i, campaign=campaign)
            worklog = root / f"{i:04d}"
            dest = worklog / "reply.json"
            if dest.exists():
                prior = D.load(dest)
                assert prior["status"] == "ok" and all(prior[k] == v for k, v in info.items())
                assert prior["response_digest"] == D.sha(prior["answer"].encode())
                i += 1
                continue
            assert not worklog.exists() and not any(root.glob(f"{i+1:04d}"))
            if stop.exists():
                raise RuntimeError("stop requested")
            C.write(marker, dict(**info, started=now()))
            worklog.mkdir()
            rec = collect(C, t, folder, msg, arm, key, worklog) | info
            assert rec["layout"] == spec["files"][arm] and rec["prompt"] == spec["prompt"]
            C.write(dest, rec)
            print(now(), i+1, task, arm, rec["status"], rec["seconds"], flush=True)
            if rec["status"] != "ok":
                C.write(stop, dict(**info, reason=rec["status"]))
                raise SystemExit("client stopped")
            marker.rename(worklog / "started.json")
            i += 1
    assert i == 824


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("private", type=Path)
    p.add_argument("--confirm", required=True)
    main(p.parse_args())
