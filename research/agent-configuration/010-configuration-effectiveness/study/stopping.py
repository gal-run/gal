"""Verify the stopping record against the original 824-position schedule."""
from datetime import datetime
from pathlib import Path
import hashlib
import json

DATA = Path(__file__).resolve().parents[1]/"data"
PATH = DATA/"stop-20261215.json"
END = 754
CAMPAIGN = "0fb728764c79eb1a157804e6f0923b44a4ab6849df61dd9ba9c5d0b063940826"


def orders(positions, end):
    """Keep exactly the observed prefix, including an issue cut within its schedule."""
    assert 0 <= end <= len(positions)
    out = {s["task"]: [] for s, _ in positions}
    for s, arm in positions[:end]:
        out[s["task"]].append(arm)
    return out


def check(manifest, record, trials):
    full = [(s, a) for s in manifest["rows"] for a in s["order"]]
    assert len(full) == 824 and record["planned"] == 824 and record["completed"] == END
    s, arm = full[END]
    audit, stop = record["interruption"], record["recovery"]
    assert audit["checked_completed"] == END
    assert audit["signal"] == "collector exited 143" and audit["incomplete_snapshots_match"] is True
    assert audit["stop_marker"] is False and audit["layout"] == s["files"][arm]
    assert stop["status"] == "client_error" and stop["exit"] == 1 and stop["seconds"] == .307
    assert stop["tool_events"] == 0 and stop["unchanged"] is True and stop["usage"] == {}
    assert stop["version"] == manifest["client"] and stop["requested"] == manifest["model"]
    assert stop["layout"] == audit["layout"] and stop["prompt"] == audit["prompt"] == s["prompt"]
    for item in (audit["observed"], stop):
        assert item["index"] == END and item["campaign"] == CAMPAIGN
        assert (item["task"], item["arm"]) == (s["task"], arm)
    assert len(trials) == END
    assert [t["index"] for t in trials] == list(range(END))
    assert [(t["task"], t["arm"]) for t in trials] == [(s["task"], a) for s, a in full[:END]]
    pairs = [[x["index"], x["response_digest"]] for x in trials]
    encoded = json.dumps(pairs, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == audit["checked_response_pairs"]
    times = [trials[-1]["started"], audit["observed"]["started"], stop["started"]]
    assert sorted(map(datetime.fromisoformat, times)) == list(map(datetime.fromisoformat, times))
    return orders(full, END)


def verify(trials):
    path = DATA/"manifest-20261215.json"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == CAMPAIGN
    return check(json.loads(path.read_text()), json.loads(PATH.read_text()), trials)
