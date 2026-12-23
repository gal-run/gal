"""Which instruction files of real projects reach Claude Code and Codex? Starts both real programs on each project and reads what they would send to a model.

    python3 study/arrives.py RAW GAL OUT.json [HOW_MANY]     RAW: the folder with popular.json and ordinary.json, GAL: our program, to compare what it says

No model is asked and no account is used. A server on this computer stands in for Claude Code's model, and Codex prints its own input. Of each project only the
instruction files are copied, never settings, hooks or tool servers, so that nothing a stranger wrote can start a program. OUT names projects: keep it private.
study/arrives_count.py makes the public counts from it."""
import concurrent.futures as cf, http.server, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading
LINK = 0o120000
FILES = ("AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md")
FOLDERS = {"": "root", ".claude": "claude", ".github": "github"}
seen, lock = {}, threading.Lock()


def words(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict): yield from (w for v in x.values() for w in words(v))
    elif isinstance(x, list): yield from (w for v in x for w in words(v))


class Model(http.server.BaseHTTPRequestHandler):
    """Answers every request with one word, and keeps what was sent."""
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def do_HEAD(self): self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()
    do_GET = do_HEAD
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
        with lock: seen.setdefault(self.path.split("/")[1], []).append("\n".join(words([body.get("system"), body.get("messages")])))
        m = {"id": "m", "type": "message", "role": "assistant", "model": body.get("model", "m"), "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}
        events = [{"type": "message_start", "message": m}, {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}}, {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "ok"}},
                  {"type": "content_block_stop", "index": 0}, {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 1}}, {"type": "message_stop"}]
        out = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)


flat = lambda t: re.sub(r"\s+", " ", t.replace("\ufeff", "")).strip()

def lines_of(text):
    """Claude Code leaves HTML comments out, so they don't count."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S); return [l for l in map(flat, text.splitlines()) if len(l) >= 12] or [w for w in [flat(text)] if w]

def arrived(text, others, sent):
    """whole, partly or no. Whole: 95% of the lines and the last one were sent, from this file or from a copy of it. Otherwise only the lines count that
    no other file of the project has, because a shared line doesn't prove that this file arrived."""
    lines = lines_of(text); share = lambda some: sum(l in sent for l in some) / len(some)
    if not lines: return "empty"
    if share(lines) >= .95 and lines[-1] in sent: return "whole"
    return "no" if share([l for l in lines if l not in others] or lines) < .1 else "partly"


def main(raw, gal, out, many=None):
    base = pathlib.Path(tempfile.mkdtemp(prefix="gal-arrives-")).resolve()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Model); server.daemon_threads = True; threading.Thread(target=server.serve_forever, daemon=True).start()
    jobs = [(s, p) for s in ("popular", "ordinary") for p in json.load(open(pathlib.Path(raw) / f"{s}.json")) if any(t.strip() for t in (p.get("texts") or {}).values())]
    if many: jobs = jobs[::max(1, len(jobs) // int(many))]
    def one(job):
        i, (sample, p) = job; root = base / str(i) / "project"; home = base / str(i) / "home"; (home / ".codex").mkdir(parents=True)
        for d in ("objects", "refs"): (root / ".git" / d).mkdir(parents=True)
        (root / ".git/HEAD").write_text("ref: refs/heads/main\n"); texts = {n: t for n, t in p["texts"].items() if n in FILES}
        for n, t in texts.items():
            f = root / n; f.parent.mkdir(exist_ok=True); folder, _, name = n.rpartition("/")
            if ((p.get(FOLDERS[folder]) or {}).get(name)) == LINK:
                if root in (f.parent / t.strip()).resolve().parents: f.symlink_to(t.strip())
            else: f.write_text(t)
        links = {n: f"{t.strip()}" for n, t in texts.items() if (root / n).is_symlink()}
        env = {"HOME": str(home), "CODEX_HOME": str(home / ".codex"), "PATH": os.environ["PATH"], "TERM": "dumb"}
        c = subprocess.run(["claude", "-p", "hello", "--setting-sources", "project,local", "--strict-mcp-config", "--no-session-persistence"], cwd=root, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=90,
            env={**env, "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_port}/{i}", "ANTHROPIC_AUTH_TOKEN": "none", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"})
        x = subprocess.run(["codex", "-c", f'projects={{"{root}"={{trust_level="trusted"}}}}', "debug", "prompt-input", "hello"], cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=90)
        sent = {"Claude Code": flat("\n".join(seen.pop(str(i), []))), "Codex": flat("\n".join(words(json.loads(x.stdout)))) if x.returncode == 0 else ""}
        ok = {a: "hello" in s for a, s in sent.items()}
        real = {n: (root / n).read_text() if (root / n).is_file() else "" for n in texts}
        result = {a: {n: arrived(t, {l for m, o in real.items() if m != n for l in lines_of(o)}, s) for n, t in real.items()} for a, s in sent.items()}
        g = json.loads(subprocess.run([gal, "scan", "--json", "--for", "Claude Code", "--for", "Codex"], cwd=root, env=env, capture_output=True, text=True).stdout)
        says = {a: {row["name"]: row["agents"][k]["answer"] for row in g["arrives"]} for a, k in (("Claude Code", "claude-code"), ("Codex", "openai-codex"))}
        named = "AGENTS.md" in real and "AGENTS.md" in real.get("CLAUDE.md", "") + real.get(".claude/CLAUDE.md", "")
        shutil.rmtree(base / str(i)); return {"sample": sample, "name": p["name"], "ran": ok, "files": {n: len(t.encode()) for n, t in texts.items()}, "links": links, "names AGENTS.md": named, "arrives": result, "gal says": says, "error": (c.stderr[-200:] if not ok["Claude Code"] else "") + (x.stderr[-200:] if not ok["Codex"] else "")}
    with cf.ThreadPoolExecutor(10) as ex: rows = list(ex.map(one, enumerate(jobs)))
    shutil.rmtree(base); pathlib.Path(out).write_text(json.dumps(rows, indent=1)); print(len(rows), "projects;", sum(all(r["ran"].values()) for r in rows), "ran in both")


if __name__ == "__main__": main(*sys.argv[1:])
