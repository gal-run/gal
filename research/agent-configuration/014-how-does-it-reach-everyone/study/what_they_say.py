"""When an instruction file doesn't arrive, does the agent say so? One made-up project for each way in which files got lost in arrives.py.

    python3 study/what_they_say.py data/what-they-say-20261223.json

Starts Claude Code once without and once with its screen, and Codex. No model is asked: a server on this computer stands in for it. Writes every line that names an
instruction file or a limit, and on the screen also what Claude Code lists as its memory files."""
import fcntl, http.server, json, os, pathlib, pty, re, select, shutil, struct, subprocess, sys, tempfile, termios, threading, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import arrives
CASES = {"another file hides AGENTS.md": ("Claude Code", {"AGENTS.md": "Run make test.\n", "CLAUDE.md": "Use tabs.\n"}),
         "AGENTS.md is too long": ("Codex", {"AGENTS.md": "".join(f"Rule number {i} of this project.\n" for i in range(1500))}),
         "there is only a CLAUDE.md": ("Codex", {"CLAUDE.md": "Use tabs.\n"})}
NAMES = re.compile(r"AGENTS\.md|CLAUDE\.md|project instruction")


def screen(command, folder, env, keys, seconds=16):
    """What a program shows on a screen of 50 by 160, with keys pressed after some seconds."""
    pid, fd = pty.fork()
    if pid == 0: os.chdir(folder); os.execvpe(command[0], command, env)
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 160, 0, 0)); out, start, keys = b"", time.time(), list(keys)
    while time.time() < start + seconds:
        if select.select([fd], [], [], 0.2)[0]:
            try: out += os.read(fd, 65536)
            except OSError: break
        if keys and time.time() > start + keys[0][0]: os.write(fd, keys.pop(0)[1])
    os.kill(pid, 9); os.waitpid(pid, 0)
    return re.sub(r"\s+", " ", re.sub(rb"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07|\x1b.", b" ", out).decode(errors="replace"))


def main(out):
    cache = pathlib.Path.home() / ".cache"; cache.mkdir(exist_ok=True); base = pathlib.Path(tempfile.mkdtemp(prefix="gal-say-", dir=cache)).resolve(); server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), arrives.Model); server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{server.server_port}"; said = {}
    def one(name, agent, files):
        case = base / str(list(CASES).index(name)); root, home = case / "project", case / "home"  # no file name in a path, or every path would look like a message
        (home / ".codex").mkdir(parents=True)
        for d in ("objects", "refs"): (root / ".git" / d).mkdir(parents=True)
        (root / ".git/HEAD").write_text("ref: refs/heads/main\n"); [(root / f).write_text(t) for f, t in files.items()]
        env = {"HOME": str(home), "CODEX_HOME": str(home / ".codex"), "PATH": os.environ["PATH"], "TERM": "xterm-256color", "LANG": "C.UTF-8", "ANTHROPIC_BASE_URL": f"{url}/{len(name)}", "ANTHROPIC_AUTH_TOKEN": "none",
               "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}
        run = lambda c: subprocess.run(c, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=50); lines = lambda p: [l.replace(str(root), "PROJECT") for l in (p.stdout + p.stderr).splitlines() if NAMES.search(l)]
        if agent == "Codex":
            provider = f'model_providers.s={{name="s",base_url="{url}/v1",wire_api="responses",request_max_retries=0,stream_max_retries=0}}'
            said[name] = {"agent": agent, "says": lines(run(["codex", "exec", "--skip-git-repo-check", "-c", f'projects={{"{root}"={{trust_level="trusted"}}}}', "-c", 'model_provider="s"', "-c", provider, "hello"]))}; return
        (home / ".claude.json").write_text(json.dumps({"hasCompletedOnboarding": True, "theme": "dark", "projects": {str(root): {"hasTrustDialogAccepted": True, "hasCompletedProjectOnboarding": True}}}))
        own = ["--setting-sources", "project,local", "--strict-mcp-config"]; says = lines(run(["claude", "-p", "hello", "--verbose", "--output-format", "stream-json", "--no-session-persistence", *own]))
        shown = screen(["claude", *own], root, env, ((6, b"hello\r"), (10, b"/memory\r"))); assert "Project instructions" in shown, shown[-300:]
        said[name] = {"agent": agent, "says": says, "its screen names AGENTS.md": "AGENTS" in shown, "its memory list": re.search(r"Project instructions.{0,40}", shown)[0].strip()}
    jobs = [threading.Thread(target=one, args=(n, *c)) for n, c in CASES.items()]; [j.start() for j in jobs]; [j.join() for j in jobs]; assert len(said) == len(CASES)
    shutil.rmtree(base); pathlib.Path(out).write_text(json.dumps({n: said[n] for n in CASES}, indent=1) + "\n"); print(json.dumps(said, indent=1))


if __name__ == "__main__": main(*sys.argv[1:])
