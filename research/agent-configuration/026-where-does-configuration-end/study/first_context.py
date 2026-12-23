#!/usr/bin/env python3
"""What is the first context made of? Starts Claude Code and Codex on one made-up project and reads what each would send. No model is asked: a server on this computer stands in for it.     python3 study/first_context.py data/first-context.json"""
import http.server, json, os, pathlib, shutil, subprocess, sys, tempfile, threading
SIZE = 7047  # characters: the median size of the largest instruction file of a project, from study 023
RULES = "".join(f"- Rule {i}: the part with the number {i * 7919 % 10007} is tested before it is changed.\n" for i in range(200))[:SIZE]
SKILL = "How this project makes a release, from the first test to the last note."; TASK = "Please rename the function total to sum_of_all in all files, and run the tests."
seen = {}


class Model(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_HEAD(self): self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()
    do_GET = do_HEAD
    def do_POST(self):
        who = self.path.split("/")[1]; seen.setdefault(who, []).append(json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")); out = b'{"error": {"type": "invalid_request_error", "message": "this is a stand-in"}}'
        self.send_response(400); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)


def texts(x):
    """All texts in a part of the request, joined. Of the tools the names and descriptions count as they are sent."""
    return x if isinstance(x, str) else "\n".join(texts(v) for v in (x.values() if isinstance(x, dict) else x)) if isinstance(x, (dict, list)) else ""


def main(out):
    base = pathlib.Path(tempfile.mkdtemp(prefix="gal-first-")).resolve(); root, home = base / "project", base / "home"; server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Model); threading.Thread(target=server.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{server.server_port}"
    (home / ".codex").mkdir(parents=True); (root / ".agents/skills/release").mkdir(parents=True); (root / ".claude").mkdir(); subprocess.run(["git", "init", "-q", root], check=True)
    (root / "AGENTS.md").write_text(RULES); (root / "CLAUDE.md").write_text("@AGENTS.md\n"); (root / ".agents/skills/release/SKILL.md").write_text(f"---\nname: release\ndescription: {SKILL}\n---\nTag it first.\n"); (root / ".claude/skills").symlink_to("../.agents/skills")
    env = {"HOME": str(home), "CODEX_HOME": str(home / ".codex"), "PATH": os.environ["PATH"], "TERM": "dumb", "ANTHROPIC_BASE_URL": f"{url}/claude", "ANTHROPIC_AUTH_TOKEN": "none", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}
    provider = f'model_providers.s={{name="s",base_url="{url}/codex/v1",wire_api="responses",request_max_retries=0,stream_max_retries=0}}'
    for c in (["claude", "-p", TASK, "--model", "claude-opus-5-6", "--setting-sources", "project,local", "--strict-mcp-config", "--no-session-persistence"],
              ["codex", "exec", "--skip-git-repo-check", "-m", "gpt-6.3-astra", "-c", f'projects={{"{root}"={{trust_level="trusted"}}}}', "-c", "features.omit_skill_descriptions=false", "-c", 'model_provider="s"', "-c", provider, TASK]):
        subprocess.run(c, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=50)
    rows = {}
    for who, name in (("claude", "Claude Code"), ("codex", "Codex")):
        r = max((b for b in seen[who] if TASK in texts(b)), key=lambda b: len(texts(b))); every = texts({k: r.get(k) for k in ("system", "instructions", "messages", "input", "tools")}); tools = texts([r.get("tools") or [], [i for i in r.get("input", []) if i.get("type") == "additional_tools"]])  # Codex sends its tools as a part of the input
        assert RULES.strip() in every, name
        own = len(RULES) + (len(SKILL) if SKILL in every else 0); rows[name] = {"version": subprocess.run([who, "--version"], capture_output=True, text=True).stdout.strip(), "characters": len(every), "the project's configuration": own, "the task": len(TASK), "from the maker, tools": len(tools), "from the maker, the rest": len(every) - own - len(TASK) - len(tools), "configuration, percent": round(100 * own / len(every), 1)}
    shutil.rmtree(base); pathlib.Path(out).write_text(json.dumps(rows, indent=1) + "\n"); print(json.dumps(rows, indent=1))


if __name__ == "__main__": main(sys.argv[1])
