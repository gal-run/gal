"""Recover the M20 transfer collector from an interrupted host process. Never retry a recorded failure."""

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("evidence", HERE / "evidence.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
M = E.M
T = E.T


def remaining(rows, meta):
    """Check the saved prefix byte-for-byte at the request level before issuing any calls."""
    index = 0
    tasks = []
    for t, r, order in M.schedule("test"):
        initial = None
        for mode in ["initial"] + order:
            if (
                initial is not None
                and mode != "initial"
                and not any(T.assess(t, initial, T.SUITES[:2]).values())
            ):
                break
            if index < len(rows):
                item = rows[index]
                if item["status"] != "ok" or item["tool_events"] or not item["unchanged"]:
                    raise ValueError("a recorded client failure stops this client")
                E.validate_row(item, (t, r, mode), initial, meta)
                if mode == "initial":
                    initial = item["answer"]
                index += 1
            else:
                tasks.append((t, r, mode, initial))
    assert index == len(rows)
    return tasks


def run(cache, original, digest, out, lock):
    meta = json.loads((original / "meta.json").read_text())
    if (
        T.digest((original / "records.jsonl").read_bytes()) != digest
        or T.digest(lock.read_bytes()) != meta["lock"]
    ):
        raise ValueError("changed checkpoint")
    client = meta["client"]
    if not (meta["phase"] == "test" and meta["requested"] == M.MODELS[client] and meta["seed"] == M.SEED):
        raise ValueError("incompatible experiment")
    rows = E.read(original / "records.jsonl")
    plan = remaining(rows, meta)
    if not rows or not plan:
        raise ValueError("expected a partial run")
    version = subprocess.check_output([client, "--version"], env=M.ENV, text=True).strip()
    if version != meta["version"]:
        raise ValueError("client version changed")
    out.mkdir(exist_ok=False)
    for name in ("meta.json", "records.jsonl"):
        (out / name).write_bytes((original / name).read_bytes())
    current = {}
    print("saved prefix", len(rows), "first outstanding", plan[0][:3], flush=True)
    for task, r, mode, prior in plan:
        if mode != "initial" and prior is None:
            prior = current[(task, r)]
            if not any(T.assess(task, prior, T.SUITES[:2]).values()):
                continue
        row = M.invoke(client, cache, task, r, mode, prior)
        M.append(out / "records.jsonl", row)
        print(task, r, mode, row["status"], row["seconds"], flush=True)
        if row["status"] != "ok":
            raise SystemExit("stopped on " + row["status"])
        if mode == "initial":
            current[(task, r)] = row["answer"]


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("cache", type=Path)
    cli.add_argument("original", type=Path)
    cli.add_argument("digest")
    cli.add_argument("out", type=Path)
    cli.add_argument("lock", type=Path)
    cli.add_argument("--live", action="store_true", required=True)
    x = cli.parse_args()
    T.validate(x.cache)
    run(x.cache, x.original, x.digest, x.out, x.lock)
