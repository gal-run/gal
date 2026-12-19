"""H3 and the presence/activation gap on a real host (Codex CLI), in a disposable CODEX_HOME.

Two attestors read the same hook after each state change:
  presence    - the hook entry exists in hooks.json and has a hooks.state entry in config.toml (file reading);
  eligibility - the host's own effective inventory (app-server hooks/list): enabled, trusted or managed,
                and the trusted hash equal to the current hash.
Then a polling attestor with interval T measures time from a disablement to a drift finding.

Usage: python3 -IB study/drift_codex.py WORKDIR [CODEX] [TRIALS] [T]
WORKDIR must be a new or empty directory outside this repository. Nothing outside WORKDIR is written.
"""
import json
import os
import random
import selectors
import subprocess
import sys
import threading
import time
from pathlib import Path

WORK = Path(sys.argv[1]).resolve()
CODEX = sys.argv[2] if len(sys.argv) > 2 else "/usr/local/bin/codex"
TRIALS = int(sys.argv[3]) if len(sys.argv) > 3 else 5
T = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
HOME_DIR, CWD, TMP = WORK / "codex-home", WORK / "cwd", WORK / "tmp"
HOOK = {"type": "command", "command": "python3 -c 'print(1)'", "timeout": 5}


def inventory():
    """Effective hooks as the host reports them. Returns (elapsed seconds, list of hooks)."""
    env = {k: os.environ[k] for k in ("PATH", "LANG") if k in os.environ}
    env.update(HOME=os.path.expanduser("~"), CODEX_HOME=str(HOME_DIR), TMPDIR=str(TMP))
    t0 = time.monotonic()
    p = subprocess.Popen([CODEX, "app-server", "--listen", "stdio://"], cwd=CWD, env=env, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0)
    sel = selectors.DefaultSelector()
    sel.register(p.stdout, selectors.EVENT_READ)
    buf = bytearray()

    def send(obj):
        p.stdin.write((json.dumps(obj) + "\n").encode())

    def receive(ident):
        nonlocal buf
        until = time.monotonic() + 15
        while time.monotonic() < until:
            while b"\n" in buf:
                msg, _, rest = buf.partition(b"\n")
                buf = bytearray(rest)
                value = json.loads(msg)
                if value.get("id") == ident:
                    if "result" not in value:
                        raise RuntimeError("app-server error")
                    return value["result"]
            if sel.select(0.5):
                data = os.read(p.stdout.fileno(), 65536)
                if not data or len(buf) > 2 ** 22:
                    raise RuntimeError("app-server closed")
                buf.extend(data)
        raise TimeoutError()

    try:
        send({"id": 1, "method": "initialize", "params": {
            "clientInfo": {"name": "g001_drift", "version": "1.0.0"}, "capabilities": {"experimentalApi": True}}})
        receive(1)
        send({"method": "initialized"})
        send({"id": 2, "method": "hooks/list", "params": {"cwds": [str(CWD)]}})
        registry, = receive(2)["data"]
        return time.monotonic() - t0, registry["hooks"]
    finally:
        sel.close()
        p.stdin.close()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.terminate()
            p.wait(timeout=5)


def write_hooks(command=HOOK["command"]):
    hook = dict(HOOK, command=command)
    (HOME_DIR / "hooks.json").write_text(json.dumps({"hooks": {"PreToolUse": [{"matcher": "^Bash$", "hooks": [hook]}]}}))


def write_state(key, trusted_hash, enabled):
    lines = ["[hooks.state]", "", '[hooks.state."%s"]' % key, 'trusted_hash = "%s"' % trusted_hash,
             "enabled = %s" % ("true" if enabled else "false"), ""]
    (HOME_DIR / "config.toml").write_text("\n".join(lines))


def presence():
    hooks = HOME_DIR / "hooks.json"
    config = HOME_DIR / "config.toml"
    return hooks.is_file() and "PreToolUse" in hooks.read_text() and config.is_file() and "hooks.state." in config.read_text()


def eligibility():
    elapsed, hooks = inventory()
    ok = [h for h in hooks if h["eventName"] == "preToolUse" and h["enabled"]
          and h["trustStatus"] in ("trusted", "managed")]
    return elapsed, bool(ok), hooks


def states():
    """Walk the five states. Returns one row per state with both attestors' readings."""
    rows = []
    write_hooks()
    _, _, hooks = eligibility()
    key, first_hash = hooks[0]["key"], hooks[0]["currentHash"]

    def row(name, note):
        elapsed, eligible, hooks = eligibility()
        h = hooks[0] if hooks else {}
        rows.append({"state": name, "note": note, "presence": presence(), "eligible": eligible,
                     "host_enabled": h.get("enabled"), "host_trust": h.get("trustStatus"),
                     "inventory_ms": round(elapsed * 1000)})

    row("S0", "defined, never trusted")
    write_state(key, first_hash, True)
    row("S1", "trusted and enabled")
    write_state(key, first_hash, False)
    row("S2", "trusted, enabled = false (the motivating case)")
    write_state(key, first_hash, True)
    write_hooks("python3 -c 'print(2)'")
    row("S3", "definition changed after trust")
    (HOME_DIR / "hooks.json").unlink()
    row("S4", "definition removed, state entry kept")
    return rows, key, first_hash


def detection(key, trusted_hash):
    """Poll every T seconds; disable at a random moment; measure time to the first drift reading."""
    out = []
    for i in range(TRIALS):
        write_hooks()
        write_state(key, trusted_hash, True)
        assert eligibility()[1], "baseline not eligible"
        found = {}
        stop = threading.Event()
        t_off = {}

        def poll():
            while not stop.is_set():
                start = time.monotonic()
                _, ok, _ = eligibility()
                if not ok and "t" in t_off and "t" not in found:
                    found["t"] = time.monotonic()
                    return
                stop.wait(max(0.0, T - (time.monotonic() - start)))

        th = threading.Thread(target=poll)
        th.start()
        time.sleep(random.uniform(0.5, 0.5 + T))
        t_off["t"] = time.monotonic()
        write_state(key, trusted_hash, False)
        th.join(timeout=4 * T + 30)
        stop.set()
        out.append({"trial": i + 1, "detected": "t" in found,
                    "latency_s": round(found["t"] - t_off["t"], 3) if "t" in found else None})
    return out


def main():
    if WORK.exists() and any(WORK.iterdir()):
        raise SystemExit("WORKDIR must be new or empty")
    for d in (HOME_DIR, CWD, TMP):
        d.mkdir(parents=True, exist_ok=True)
    version = subprocess.run([CODEX, "--version"], capture_output=True, text=True).stdout.strip()
    rows, key, first_hash = states()
    trials = detection(key, first_hash)
    lat = [t["latency_s"] for t in trials if t["detected"]]
    print(json.dumps({
        "host": version, "interval_T_s": T, "states": rows, "trials": trials,
        "detected": "%d/%d" % (len(lat), len(trials)),
        "max_latency_s": max(lat) if lat else None,
        "bound_check": bool(lat) and len(lat) == len(trials) and max(lat) <= T + 2 * max(r["inventory_ms"] for r in rows) / 1000 + 1,
    }, indent=1))


if __name__ == "__main__":
    main()
