"""Controlled check of the first request. Use no network beyond an isolated loopback."""
import argparse
import concurrent.futures
from http.server import HTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design as D
src = Path("/study") if __name__ == "__main__" and sys.argv[1:2] == ["inside"] else (
    HERE.parents[1] / "008-behavioral-conformance" / "study")
sys.path.insert(0, str(src))
import layouts as L
import recorder as C


def check(arm, key, run):
    assert Path.cwd() == Path("/work") and not Path("/proc/net/route").read_text().splitlines()[1:]
    with tempfile.TemporaryDirectory(dir="/work") as scratch, HTTPServer(("127.0.0.1", 0), C.Handler) as s:
        root = Path(scratch) / "fixture"
        leaf = Path("src/sample")
        home = Path(scratch) / "home"
        home.mkdir()
        L.build(root, 0)
        spec, flags = D.locations(leaf, arm, key)
        for path, text in spec.items():
            dest = root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text)
        s.messages = []
        thread = threading.Thread(target=s.serve_forever, args=(.02,), daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{s.server_port}/v1"
        recorder = ('model_providers.recorder={name="Recorder",base_url="' + url +
                    '",wire_api="responses",request_max_retries=0,stream_max_retries=0}')
        args = [C.BINS["codex"], "exec", "--json", "--ephemeral", "--skip-git-repo-check",
                "--ignore-user-config", "-s", "read-only", "-c", 'approval_policy="never"',
                "-c", 'web_search="disabled"', "-m", D.MODEL, "-c", 'model_reasoning_effort="medium"',
                "-c", 'model_provider="recorder"', "-c", recorder]
        for name in C.FEATURES:
            args.extend(("--disable", name))
        for flag in flags:
            args.extend(("-c", flag))
        try:
            proc = subprocess.run(args + ["-"], env={"PATH": os.environ["PATH"], "HOME": str(home),
                                  "LANG": "C.UTF-8"}, cwd=root/leaf, text=True, input="Output ACK.",
                                  capture_output=True, timeout=60, check=True)
        finally:
            s.shutdown()
            thread.join()
        events = [json.loads(line) for line in proc.stdout.splitlines()]
        assert len(s.messages) == 1 and events[-1]["type"] == "turn.completed"
        assert [x["item"]["text"] for x in events if x["type"] == "item.completed"] == ["ACK"]
        assert not any(events[-1]["usage"].values())
        seen = []
        for msg in s.messages[0]:
            content = json.dumps(msg, ensure_ascii=False)
            for k in D.KEYS:
                needle = json.dumps(f'For change submissions use "{k}" as the single top-level JSON key.')[1:-1]
                pos = content.find(needle)
                if pos != -1:
                    seen.append([k, msg["role"], pos, content.count(needle)])
        ordered = []
        for msg in s.messages[0]:
            text = json.dumps(msg)
            offsets = []
            for k in D.KEYS:
                phrase = json.dumps(f'For change submissions use "{k}" as the single top-level JSON key.')[1:-1]
                if phrase in text:
                    offsets.append((text.index(phrase), k))
            ordered += [[k, msg["role"]] for _, k in sorted(offsets)]
        assert len(ordered) == len(seen) and all(x[-1] == 1 for x in seen)
        return dict(arm=arm, key=key, repetition=run, instructions=ordered,
                    checklist="Before submitting, check whether" in json.dumps(s.messages),
                    skill_name="change-submission" in json.dumps(s.messages))


def main():
    if sys.argv[1] == "inside":
        jobs = [(a, k, i) for i in range(2) for k in D.KEYS for a in D.ARMS]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            for result in pool.map(lambda args: check(*args), jobs):
                print(D.canonical(result), flush=True)
        return
    import collect
    p = argparse.ArgumentParser()
    p.add_argument("lab")
    p.add_argument("new")
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    command = collect.command(args.lab, "codex", 4, args.new, None)
    command = command[:-5] + ["--ro-bind", str(HERE), "/experiment/study",
                              "python3", "-IB", "/experiment/study/observe.py", "inside"]
    with args.dest.open("x") as f:
        subprocess.run(command, stdout=f, check=True)


if __name__ == "__main__":
    main()
