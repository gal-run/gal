"""Observe an actual CLI's first request in a private network namespace.

The reply contains one constant message. No external provider, inference, or execution of the
command being evaluated. Run only from collect.py in an empty disposable home.
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import os
from pathlib import Path
import subprocess
import threading

BINS = {"codex": "/new/codex", "old": "/old/codex"}
FEATURES = ("apps", "shell_tool", "unified_exec", "browser_use",
            "computer_use", "multi_agent", "multi_agent_v2")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        assert self.path == "/v1/responses"
        assert not self.headers.get("Authorization")
        size = int(self.headers["Content-length"])
        if not 0 < size < 3_000_000:
            raise ValueError("unexpected request size")
        body = json.loads(self.rfile.read(size))
        self.server.messages.append(body["input"])
        answer = {"type": "message", "id": "m1", "role": "assistant", "status": "completed",
                  "content": [{"type": "output_text", "text": "ACK", "annotations": []}]}
        events = [
            dict(type="response.created", response=dict(id="r1", object="response", status="in_progress")),
            dict(type="response.output_item.done", output_index=0, item=answer),
            dict(type="response.completed", response=dict(id="r1", object="response", status="completed",
                                                         output=[answer])),
        ]
        data = "".join("event: " + x["type"] + "\ndata: " + json.dumps(x) + "\n\n"
                       for x in events).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def capture(mode, work, home):
    assert Path("/etc/passwd").exists() is False
    assert not Path("/proc/net/route").read_text().splitlines()[1:]
    assert str(work).startswith("/work/") and str(home).startswith("/work/")
    home.mkdir(exist_ok=False)
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        server.messages = []
        thread = threading.Thread(target=server.serve_forever, args=(.02,), daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}/v1"
        recorder = ('model_providers.recorder={name="Recorder",base_url="' + url +
                    '",wire_api="responses",request_max_retries=0,stream_max_retries=0}')
        args = [BINS[mode], "exec", "--json", "--ephemeral", "--skip-git-repo-check",
                "--ignore-user-config", "-s", "read-only", "-c", 'approval_policy="never"',
                "-c", 'web_search="disabled"', "-m", "gpt-6.3-astra",
                "-c", 'model_provider="recorder"', "-c", recorder]
        for name in FEATURES:
            args.extend(("--disable", name))
        try:
            proc = subprocess.run(args + ["-"], env={"PATH": os.environ["PATH"], "HOME": str(home),
                                  "LANG": "C.UTF-8"}, cwd=work, text=True, input="Output ACK.",
                                  capture_output=True, timeout=40, check=True)
        finally:
            server.shutdown()
            thread.join()
    stream = [json.loads(x) for x in proc.stdout.splitlines()]
    assert stream[-1]["type"] == "turn.completed" and not any(stream[-1]["usage"].values())
    warnings, replies, budget = 0, [], []
    for event in stream:
        if event["type"] in ("turn.started", "thread.started", "turn.completed"):
            continue
        assert event["type"] in ("item.started", "item.completed")
        item = event["item"]
        if item["type"] == "error" and item["message"].startswith("Model metadata for "):
            warnings += 1
            continue
        if item["type"] == "error":
            msg = item["message"]
            if msg.startswith("Loaded only ") and "32768-byte project instruction budget" in msg:
                budget.append("partial:" + str(int(msg.split()[2])))
            elif msg.startswith("Skipped project instructions ") and "32768-byte budget" in msg:
                budget.append("skipped")
            elif msg.startswith("Combined user instructions use ") and "project_doc_max_bytes" in msg:
                budget.append("combined:" + str(int(msg.split()[4])))
            else:
                raise ValueError(msg)
            continue
        assert item["type"] == "agent_message"
        if event["type"] == "item.completed":
            replies.append(item["text"])
    assert replies == ["ACK"] and len(server.messages) == 1 and warnings in (0, 1)
    # Only retain user message text. Project instructions appear on that channel.
    messages = server.messages[0]
    texts = [piece["text"] for m in messages if m.get("role") == "user"
             for piece in m["content"] if piece.get("type") == "input_text"]
    assert any("Output ACK." in t for t in texts)
    assert json.dumps(messages).count("LABSIG") == sum(x.count("LABSIG") for x in texts)
    return "\n".join(texts), bool(warnings), budget


def check(mode, word, repo):
    native = {"a": "allow", "p": "prompt", "d": "forbidden"}
    name = "gal_report" if word != "off" else "another_report"
    choices = word if word != "off" else "d"
    path = repo / "fixture.rules"
    path.write_text("".join(f'prefix_rule(pattern=["{name}"], decision="{native[c]}")\n'
                            for c in choices))
    out = subprocess.check_output([BINS[mode], "execpolicy", "check", "-r", str(path),
                                   "--", "gal_report"], cwd=repo, text=True)
    result = json.loads(out)
    return dict(word=word, decision={v: k for k, v in native.items()}.get(result.get("decision"), "-"),
                hits=len(result.get("matchedRules", [])))
