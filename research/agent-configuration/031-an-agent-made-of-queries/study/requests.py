#!/usr/bin/env python3
"""Part 3: one request after another, in the real Claude Code. The rules are in AMENDMENT-2.md.

    python3 study/requests.py WAY MANY MODEL GAL OUT.json [it] [new]      WAY is A, C, Q, QT or G. With `it`, every fourth request refers to one before. `new` takes the functions of the test that counts. Needs Claude Code, signed in, and node."""
import json, os, pathlib, subprocess, sys, time
import run, work


def session(root, texts, model, gal):
    """One session of Claude Code that gets each request when the one before has ended."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}; env["PATH"] = str(pathlib.Path(gal).parent) + os.pathsep + env["PATH"]
    c = ["claude", "-p", "--model", model, "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--allowedTools", *run.ALLOWED]
    p = subprocess.Popen(c, cwd=root, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); each, before = [], {}
    for text in texts:
        p.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": text}}) + "\n"); p.stdin.flush(); questions, seen = [], set()
        for line in p.stdout:
            d = json.loads(line)
            if d.get("type") == "assistant" and d["message"]["id"] not in seen: seen.add(d["message"]["id"]); u = d["message"]["usage"]; questions.append(u["input_tokens"] + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0))
            if d.get("type") == "rate_limit_event": run.room = d["rate_limit_info"].get("utilization")
            if d.get("type") == "result": break
        else: raise SystemExit("stopped before the end")
        if d.get("is_error"): raise SystemExit(f"stopped: {json.dumps(d)[:300]}")
        # The program reports what the whole session used so far.
        now = {"dollars": d["total_cost_usd"], **{name: sum(m[key] for m in d["modelUsage"].values()) for name, key in (("fresh", "inputTokens"), ("stored", "cacheCreationInputTokens"), ("from the cache", "cacheReadInputTokens"), ("wrote", "outputTokens"))}}
        each.append({"questions": len(questions), "largest": max(questions), "refused": 0, **{k: v - before.get(k, 0) for k, v in now.items()}}); before = now
    p.stdin.close(); p.wait(timeout=60); return each


def main(way, many, model, gal, out, *more):
    it = "it" in more; kinds = work.NEW if "new" in more else work.KINDS
    rows = work.requests(int(many), kinds) if it else work.tasks(int(many), named=False, kinds=kinds); top, root = run.project(way, rows, gal); start = time.time(); texts = [run.asked(way, r) if not it else r["text"] for r in rows]
    for f in (root / "tasks").iterdir(): f.unlink()
    each = session(root, texts, model, gal) if way == "A" else [run.gal_ask(root, t, model, gal) if way == "G" else run.query(root, t, model, gal, run.WAYS[way][2]) for t in texts]
    row = run.judged(top, root, rows, each, {"way": way, "many": int(many), "model": model, "it": it, "new": "new" in more, "seconds": round(time.time() - start)})
    row["did"] = run.DID; row["read by each"] = [e["fresh"] + e["stored"] + e["from the cache"] for e in each]; pathlib.Path(out).write_text(json.dumps(row) + "\n"); print(json.dumps({k: v for k, v in row.items() if k != "did"}), "room", getattr(run, "room", None), root, flush=True)


if __name__ == "__main__": main(*sys.argv[1:])
