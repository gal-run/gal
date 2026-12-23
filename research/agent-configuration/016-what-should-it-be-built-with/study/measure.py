#!/usr/bin/env python3
"""Question 016: measure what the product is built with, against the needs in PROTOCOL.md.

    python3 study/measure.py language WORK GAL    # the four small programs and the real command
    python3 study/measure.py service WORK SERVICE  # the real service, with 1,000 and 10,000 projects, and hard stops
    python3 study/measure.py install WORK GAL      # one file of each program, after study/build.sh WORK, in a place without the languages
    python3 study/measure.py web WORK SERVICE      # the web app (built, in ../../../products/gal/web) and the same page from template/

Needs Rust, Go, Node 24, Python 3.12, bwrap, and for `web` a Chrome without a window, named by CHROME. WORK holds the made-up projects and the programs. Every made-up file comes from a fixed seed. Writes data/.
"""
import gzip
import html
import http.client
import json
import os
import pathlib
import random
import re
import shutil
import signal
import statistics
import subprocess
import sys
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "data"
PRODUCT = HERE.parents[3] / "products/gal"
SETTINGS = json.dumps({"permissions": {"deny": ["Read(./.env)", "Read(./private/**)"], "allow": ["Bash(npm test:*)"]}, "env": {"LANG": "C"},
                       "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "true"}]}]}}, indent=2)
CONFIG = '# made up\nmodel = "gpt-5"\napproval_policy = "on-request"\ndefault_permissions = "gal"\n\n[mcp_servers.docs]\ncommand = "docs-server"\nargs = ["--stdio", "--port=0"]\n\n[permissions.gal]\nextends = ":workspace"\n'
SKILL = "---\nname: release\ndescription: How we release\n---\n\nRun the tests first.\n"


def save(name, value):
    DATA.mkdir(exist_ok=True)
    (DATA / name).write_text(json.dumps(value, indent=1) + "\n")
    print(json.dumps(value, indent=1))


def share(values, part):
    """The value that `part` of the runs stay below, in milliseconds."""
    return round(sorted(values)[max(0, -(-len(values) * part // 100) - 1)] * 1000, 1)


def project(folder, files):
    """A made-up project: of each 100 files, 94 of source, 4 JSON, 1 TOML and 1 skill."""
    shutil.rmtree(folder, ignore_errors=True)
    for i in range(files):
        kind, place = i % 100, folder / f"part{i // 250:02}" / f"piece{i // 25 % 10}"
        name, text = (f"f{i}.py", "x = 1\n" * 40) if kind < 94 else (f"s{i}.json", SETTINGS) if kind < 98 else (f"c{i}.toml", CONFIG) if kind < 99 else ("SKILL.md", SKILL)
        if name == "SKILL.md":
            place = place / f"skill{i}"
        place.mkdir(parents=True, exist_ok=True)
        (place / name).write_text(text)
    (folder / ".claude").mkdir(exist_ok=True)
    (folder / ".claude/settings.json").write_text(SETTINGS)
    (folder / "CLAUDE.md").write_text("Run the tests with `make test`.\n")


def damaged(text, rng):
    """One of six kinds of damage that a person, an editor or a merge does to a settings file."""
    at = rng.randrange(1, len(text) - 1)
    kind = rng.choice(["cut", "drop", "double", "swap", "comment", "merge"])
    if kind == "cut":
        return text[:at]
    if kind == "drop":
        return text[:at] + text[at + 1:]
    if kind == "double":
        return text[:at] + text[at] + text[at:]
    if kind == "swap":
        return text[:at] + rng.choice("{}[]\",:=#\n'\\") + text[at + 1:]
    lines = text.split("\n")
    line = rng.randrange(len(lines))
    extra = ["// a remark"] if kind == "comment" else ["<<<<<<< HEAD", lines[line], "=======", lines[line], ">>>>>>> theirs"]
    return "\n".join(lines[:line] + extra + lines[line + (kind == "merge"):])


def language(work, gal):
    programs = {"Rust": [str(work / "rust-small")], "Go": [str(work / "go-small")], "Python": [sys.executable, str(HERE / "python/small.py")],
                "JavaScript": ["node", str(HERE / "javascript/small.mjs")]}
    run = lambda command, folder: subprocess.run([*command, str(folder)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    big, small, broken = work / "big", work / "small", work / "broken"
    project(big, 5000)
    project(small, 10)
    for folder in (big, small):
        said = {name: run(command, folder).stdout for name, command in programs.items()}
        assert len(set(said.values())) == 1 and said["Rust"], "the four programs must print the same"
    real = {"the gal command (Rust)": [gal, "scan", "--json"]}
    times = {name: {"5,000 files": [], "10 files": []} for name in [*programs, *real]}
    for _ in range(100):  # in turn, so that a busy moment of the computer hits all of them
        for name, command in [*programs.items(), *real.items()]:
            for size, folder in (("5,000 files", big), ("10 files", small)):
                start = time.perf_counter()
                run(command, folder)
                times[name][size].append(time.perf_counter() - start)
    # 1,000 damaged settings files of Claude Code and 1,000 of Codex.
    rng = random.Random(16)
    shutil.rmtree(broken, ignore_errors=True)
    for i in range(2000):
        place = broken / f"p{i:04}"
        place.mkdir(parents=True)
        (place / ("s.json" if i < 1000 else "c.toml")).write_text(damaged(SETTINGS if i < 1000 else CONFIG, rng))
    answers = {name: dict(line.split("\t") for line in run(command, broken).stdout.decode().splitlines()) for name, command in programs.items()}
    # Who is right? For JSON the reader that counts is JavaScript's own, which Claude Code is written with; for TOML the library that Codex uses.
    right = {path: answers["JavaScript" if path.endswith(".json") else "Rust"][path] for path in answers["Rust"]}
    faults = {name: {"answers": len(said), "said fine and it isn't": sorted(p for p in right if said[p] == "ok" != right[p]),
                     "said broken and it is fine": sorted(p for p in right if right[p] == "ok" != said[p])} for name, said in answers.items()}
    command = {"crashes": 0, "said fine and it isn't": [], "said broken and it is fine": []}
    one = work / "one"
    for path, truth in right.items():
        shutil.rmtree(one, ignore_errors=True)
        inside = one / (".claude/settings.json" if path.endswith(".json") else ".codex/config.toml")
        inside.parent.mkdir(parents=True)
        shutil.copy(broken / path, inside)
        got = run([gal, "scan", "--json"], one)
        if got.returncode not in (0, 1) or not got.stdout:
            command["crashes"] += 1
            continue
        text = (broken / path).read_text(errors="replace")
        if re.search(r"^\[permissions\.", text, re.M) and not re.search(r"^default_permissions *=", text, re.M):
            truth = "Codex doesn't start with it"
        says = any("can't be read" in fix["what"] for fix in json.loads(got.stdout)["fixes"])
        if says != (truth != "ok"):
            command["said broken and it is fine" if says else "said fine and it isn't"].append(path)
    lines = {"Rust": "rust/src/main.rs", "Go": "go/main.go", "Python": "python/small.py", "JavaScript": "javascript/small.mjs"}
    save("language.json", {
        "runs": 100, "files": {"5,000 files": 5002, "10 files": 12},
        "milliseconds": {name: {size: {"half": share(all, 50), "95 of 100": share(all, 95)} for size, all in of.items()} for name, of in times.items()},
        "damaged settings files": {"json": 1000, "toml": 1000, "really broken": sum(v != "ok" for v in right.values()),
                                   **{name: {k: v if isinstance(v, int) else len(v) for k, v in of.items()} for name, of in faults.items()},
                                   "the gal command (Rust)": {k: v if isinstance(v, int) else len(v) for k, v in command.items()}},
        "examples": {name: {k: v[:5] for k, v in of.items() if isinstance(v, list)} for name, of in {**faults, "the gal command (Rust)": command}.items()},
        "lines": {name: sum(1 for line in (HERE / file).read_text().splitlines() if line.strip()) for name, file in lines.items()}})


class Service:
    def __init__(self, program, folder, port):
        self.port = port
        folder.mkdir(parents=True, exist_ok=True)
        self.process = subprocess.Popen([program], env={"PATH": os.environ["PATH"], "HOME": str(folder), "GAL_DATA": str(folder), "GAL_ADDR": f"127.0.0.1:{port}"}, stderr=subprocess.DEVNULL)
        for _ in range(200):
            try:
                self.ask("GET", "/healthz")
                return
            except OSError:
                time.sleep(0.01)
        raise RuntimeError("the service didn't start")

    def ask(self, method, path, body=None):
        link = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        start = time.perf_counter()
        link.request(method, path, body)
        answer = link.getresponse()
        answer.read()
        link.close()
        return answer.status, time.perf_counter() - start

    def get(self, path):
        link = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        link.request("GET", path)
        return link.getresponse().read()

    def memory(self):
        return round(int(re.search(r"VmHWM:\s+(\d+)", pathlib.Path(f"/proc/{self.process.pid}/status").read_text())[1]) / 1024)

    def stop(self, how=signal.SIGTERM):
        self.process.send_signal(how)
        self.process.wait()


def service(work, program):
    report = (work / "report.json").read_bytes()
    result = {"report": f"{len(report)} bytes, as gal scan writes it for a made-up project", "requests of each kind": 200}
    for count in (1000, 10000):
        folder = work / f"projects-{count}"
        shutil.rmtree(folder, ignore_errors=True)
        at = Service(program, folder, 18416)
        for i in range(count):
            assert at.ask("PUT", f"/v1/projects/p{i}", report)[0] == 204
        at.stop()
        at = Service(program, folder, 18416)  # started again: what it kept in memory is gone
        first = at.ask("GET", "/v1/projects")[1]
        kinds = {"the list": ("GET", "/v1/projects", None), "one project": ("GET", "/v1/projects/p7", None), "a new report": ("PUT", "/v1/projects/p7", report)}
        times = {}
        for name, call in kinds.items():
            alone = [at.ask(*call)[1] for _ in range(200)]
            together = []
            def some():
                for _ in range(200 // 16 + 1):
                    together.append(at.ask(*call)[1])
            workers = [threading.Thread(target=some) for _ in range(16)]
            [w.start() for w in workers]
            [w.join() for w in workers]
            times[name] = {"one after the other": {"half": share(alone, 50), "95 of 100": share(alone, 95)}, "16 at once": {"half": share(together, 50), "95 of 100": share(together, 95)}}
        assert len(json.loads(at.get("/v1/projects"))) == count
        result[f"{count:,} projects"] = {"milliseconds": times, "the first list after a start": round(first * 1000, 1), "memory at most, MB": at.memory()}
        at.stop()
    # Hard stops while eight writers write.
    folder, rng = work / "stops", random.Random(16)
    shutil.rmtree(folder, ignore_errors=True)
    answered = 0
    for turn in range(200):
        at = Service(program, folder, 18417)
        done = threading.Event()
        def write(n):
            nonlocal answered
            while not done.is_set():
                try:
                    if at.ask("PUT", f"/v1/projects/w{n}", report)[0] == 204:
                        answered += 1
                except OSError:
                    return
        writers = [threading.Thread(target=write, args=(n,)) for n in range(8)]
        [w.start() for w in writers]
        time.sleep(rng.uniform(0.005, 0.05))
        at.stop(signal.SIGKILL)
        done.set()
        [w.join() for w in writers]
    whole = broken = 0
    for file in folder.glob("w*.json"):
        try:
            [json.loads(line) for line in file.read_text().splitlines()]
            whole += 1
        except ValueError:
            broken += 1
    at = Service(program, folder, 18417)
    listed = at.ask("GET", "/v1/projects")[0]
    at.stop()
    result["hard stops"] = {"stops": 200, "reports answered with 'kept'": answered, "projects that can be read": whole, "projects that can't": broken,
                            "the list works after it": listed == 200, "files left over": len(list(folder.glob("new-*")))}
    save("service.json", result)


def install(work, gal):
    """What a person has to install, and whether it runs where nothing is but the C library."""
    small, big = work / "small", work / "big"
    project(small, 10)
    project(big, 5000)
    libraries = [x for path in ("/lib64", "/usr/lib/x86_64-linux-gnu") for x in ("--ro-bind", path, path)]
    alone = ["bwrap", "--unshare-all", *libraries, "--symlink", "usr/lib", "/lib", "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--clearenv"]
    files = {"Rust": work / "rust-small", "Go": work / "go-small", "Python": work / "python-small", "JavaScript": work / "javascript-small", "the gal command (Rust)": pathlib.Path(gal)}
    result = {name: {"MB": round(file.stat().st_size / 1e6, 1)} for name, file in files.items()}
    for name, file in files.items():
        arguments = ["scan", "--json", "/project"] if "gal" in name else ["/project"]
        run = lambda folder: subprocess.run([*alone, "--ro-bind", str(file), "/program", "--ro-bind", str(folder), "/project", "/program", *arguments], capture_output=True)
        result[name]["runs alone"] = run(small).returncode == 0
        # The answer in milliseconds, without the walls: they take a few themselves.
        for size, folder in (("5,000 files", big), ("10 files", small)):
            times = []
            for _ in range(100):
                start = time.perf_counter()
                subprocess.run([str(file), *arguments[:-1], str(folder)], capture_output=True)
                times.append(time.perf_counter() - start)
            result[name][size] = {"half": share(times, 50), "95 of 100": share(times, 95)}
    tree = lambda folder: len({line.split(" (")[0] for line in subprocess.run(["cargo", "tree", "--edges", "normal", "--prefix", "none", "--locked"], cwd=folder, capture_output=True, text=True, check=True).stdout.splitlines()
                               if "(/" not in line})
    result["Rust"]["packages by others"] = tree(HERE / "rust")
    result["the gal command (Rust)"]["packages by others"] = tree(PRODUCT / "cli")
    result["Go"]["packages by others"] = subprocess.run(["go", "version", "-m", str(files["Go"])], capture_output=True, text=True, check=True).stdout.count("\tdep\t")
    result["Python"]["packages by others"] = 0
    result["JavaScript"]["packages by others"] = sum(1 for key in json.loads((HERE / "javascript/package-lock.json").read_text())["packages"] if key)
    for name, file in (("Rust", "rust/src/main.rs"), ("Go", "go/main.go"), ("Python", "python/small.py"), ("JavaScript", "javascript/small.mjs")):
        result[name]["lines of code"] = sum(1 for line in (HERE / file).read_text().splitlines() if line.strip() and not line.strip().startswith(("//", "#", '"""')))
    save("install.json", result)


def memory(process):
    """Most memory that a program and its children held, in MB."""
    children = subprocess.run(["pgrep", "-P", str(process)], capture_output=True, text=True).stdout.split()
    return int(re.search(r"VmHWM:\s+(\d+)", pathlib.Path(f"/proc/{process}/status").read_text())[1]) / 1024 + sum(memory(int(child)) for child in children)


def web(work, program):
    """The page of one project: what the browser gets, how long it waits, and what happens to a name with a script in it."""
    folder = work / "web-store"
    shutil.rmtree(folder, ignore_errors=True)
    report = json.loads((work / "report.json").read_text())
    api = Service(program, folder, 18417)
    api.ask("PUT", "/v1/projects/good", json.dumps({**report, "project": "good"}))
    script = "<script>document.title='it ran'</script><img src=x onerror=\"document.title='it ran'\">"
    bad = json.loads(json.dumps({**report, "project": "bad"}))
    for row in bad["arrives"] + bad["holds"]:
        row["name"] = script + row["name"]
    for fix in bad["fixes"]:
        fix["what"], fix["do"] = script + fix["what"], script + fix["do"]
    stored = api.ask("PUT", "/v1/projects/bad", json.dumps(bad))[0]
    subprocess.run(["go", "build", "-buildvcs=false", "-o", str(work / "page"), "."], cwd=HERE / "template", check=True)
    app = PRODUCT / "web"
    starts = {"the web app (Next.js)": (18418, ["node", "node_modules/next/dist/bin/next", "start", "-H", "127.0.0.1", "-p", "18418"]),
              "a template (Go)": (18419, [str(work / "page"), "127.0.0.1:18419", "http://127.0.0.1:18417", str(app / "app/globals.css")])}
    result = {"the service keeps a report with a script in its names": stored}
    for name, (port, command) in starts.items():
        server = subprocess.Popen(command, cwd=app, env={**os.environ, "GAL_API_URL": "http://127.0.0.1:18417"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        def ask(path):
            link = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
            start = time.perf_counter()
            link.request("GET", path, headers={"Accept-Encoding": "gzip"})
            answer = link.getresponse()
            raw = answer.read()
            took = time.perf_counter() - start
            return answer.status, raw, gzip.decompress(raw).decode() if answer.getheader("Content-Encoding") == "gzip" else raw.decode(errors="replace"), took

        for _ in range(300):
            try:
                if ask("/projects/good")[0] == 200:
                    break
            except OSError:
                pass
            time.sleep(0.05)
        _, raw, text, _ = ask("/projects/good")
        parts = {"the page": len(raw)}
        for path in sorted(set(re.findall(r'(?:src|srcSet|href)="(/[^"]+\.(?:js|css|svg|woff2)[^"]*)"', text))):
            if "logo-dark" not in path and "polyfills" not in path:  # one of the two logos, and nothing that only old browsers ask for
                kind = "scripts" if ".js" in path else "style" if ".css" in path else "pictures and fonts"
                parts[kind] = parts.get(kind, 0) + len(ask(path)[1])
        times = [ask("/projects/good")[3] for _ in range(200)]
        titles = {}
        for project_name in ("good", "bad"):
            seen = subprocess.run([os.environ["CHROME"], "--no-sandbox", "--virtual-time-budget=3000", "--dump-dom", f"http://127.0.0.1:{port}/projects/{project_name}"], capture_output=True, text=True, timeout=60).stdout
            titles[project_name] = re.search(r"<title>(.*?)</title>", seen)[1]
            shown = html.escape(script, quote=False) in seen
        result[name] = {"bytes as sent": parts, "kB in all": round(sum(parts.values()) / 1000, 1), "200 requests, milliseconds": {"half": share(times, 50), "95 of 100": share(times, 95)},
                        "memory at most, MB": round(memory(server.pid)), "title of the page with a script in its names": titles["bad"], "the script is shown as text": shown}
        server.terminate()
        server.wait()
    api.stop()
    listed = json.loads((app / "package-lock.json").read_text())["packages"]
    result["the web app (Next.js)"]["packages by others"] = sum(1 for key, value in listed.items() if key and not value.get("dev") and not value.get("optional"))
    result["a template (Go)"]["packages by others"] = 0
    save("web.json", result)


if __name__ == "__main__":
    what, work, program = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), sys.argv[3]
    {"language": language, "service": service, "install": install, "web": web}[what](work, program)
