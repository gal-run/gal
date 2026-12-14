"""Validate the released outcome table and expose only pre-decision features to a router."""
from __future__ import annotations

from collections import Counter
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("score", HERE / "score.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
B, T, F, C = S.B, S.T, S.F, S.C
ACTIONS = S.ACTIONS
LIVE = ("fit", "select", "transfer")
ORDER = ("probe", "gate", "review")
# A cohort consists of complete response slates. Only the initial proposal and its gate are observable.
FEATURES = ("bias", "refused", "unusable", "target_gate", "failed_target", "failed_regression",
            "multiple_sources", "multiple_edits", "multi_proposal", "large_edit", "shrinking",
            "long_issue", "long_context", "single_line", "complex_refusal", "wide_gate")


def artifact(phase, origin="live", client="codex", date=None):
    label = phase + "-" + origin if client == "codex" else client + "-" + phase + "-" + origin
    if date is None:
        paths = list(T.DATA.glob(label + "-????????.jsonl"))
        if len(paths) != 1:
            raise ValueError(f"expected one slate table for {label}")
        return paths[0]
    return T.DATA / f"{label}-{date}.jsonl"


def public_receipt(cand, spec, checks):
    assert spec["digest"] == checks["checks"] and spec["counts"] == [checks["feature"], checks["regression"]]
    assert checks["binding"] == cand["binding"]
    outcomes = checks["outcomes"]
    if cand["code"] != "valid":
        assert not cand["binding"] and not checks["admitted"] and checks["state"] == "invalid"
        assert outcomes == [] and checks["seconds"] == 0
        return
    assert len(cand["binding"]) == 64 and len(outcomes) == sum(spec["counts"]) > 0
    assert set(outcomes) <= {"passed", "failed", "error", "skipped", "missing"}
    assert checks["state"] in {"pass", "fail", "incomplete"}
    assert (checks["state"] == "pass") == checks["admitted"]
    assert checks["seconds"] >= 0
    if checks["state"] != "incomplete":
        assert "missing" not in outcomes
        assert checks["exit"] in (0,1)
        assert checks["admitted"] == (checks["exit"] == 0 and set(outcomes) == {"passed"})


def validate(rows, phase, origin="live", client="codex"):
    frame = T.load(B.MANIFEST)
    lookup = {e["task"]: e for e in B.sample(frame, phase, origin)}
    plan = list(B.schedule(frame, phase, origin))
    assert len(plan) == 4*len(rows) and len(lookup) == len(rows)
    assert [r["task"] for r in rows] == [i for i, arm in plan if arm == "start"]
    for r in rows:
        name = r["task"]
        e = lookup[name]
        assert (r["phase"], r["origin"], r["client"]) == (phase, origin, client)
        assert (r["modules"], r["repo"]) == (e["modules"], e["repo"])
        assert set(r["arms"]) == set(ACTIONS) and r["issue_chars"] <= 7000 and r["context_chars"] <= 18000
        memo = {}
        for a, x in sorted(r["arms"].items(), key=lambda p: p[1]["index"]):
            assert set(x) <= S.PUBLIC | {"candidate", "checks", "reused"}
            assert plan[x["index"]] == (name, a) and x["arm"] == a and x["status"] == "ok"
            assert len(x["response_digest"]) == 64
            if origin != "live" and a == "start":
                assert (x["client"], x["requested"]) == ("archive", origin)
                assert x["response_digest"] == e["archives"][origin]["proposal"]
                assert x["seconds"] is None and x["usage"] is None and x["prompt_digest"] is None
            else:
                assert (x["client"],x["requested"]) == (client,C.E.MODELS[client])
                assert x["tool_events"] == x["exit"] == 0 and x["unchanged"] is True
                assert x["usage"]["output_tokens"] > 0 and x["seconds"] >= 0
                assert all(type(n) == int and n >= 0 for n in x["usage"].values())
                assert len(x["prompt_digest"]) == 64
                if a == "start":
                    assert x["prompt_digest"] == e["start"]
            cand = x["candidate"]
            assert "patch" not in cand and cand["files"] <= e["modules"] and cand["count"] <= 24
            if cand["keep"]:
                assert a != "start" and cand["binding"] == r["arms"]["start"]["candidate"]["binding"]
            identity = cand["binding"] or cand["code"]
            assert x["reused"] == (identity in memo)
            if x["reused"]:
                assert memo[identity] == x["checks"]
            memo[identity] = x["checks"]
            assert set(x["checks"]) == set(e["tests"])
            for k, check in x["checks"].items():
                public_receipt(cand, e["tests"][k], check)
    return rows


def read(phase, origin="live", client="codex"):
    p = artifact(phase, origin, client)
    return validate([json.loads(line) for line in p.read_text().splitlines()], phase, origin, client)


def export(directory, phase, origin, client, date):
    folder = directory / client / (phase+"-"+origin)
    plan = list(B.schedule(T.load(B.MANIFEST),phase,origin))
    rows = [T.load(folder/"scored"/(k+".json")) for k,a in plan if a=="start"]
    validate(rows, phase, origin, client)
    target = artifact(phase, origin, client, date)
    text = "".join(T.canonical(x)+"\n" for x in rows)
    if target.exists():
        assert target.read_text() == text
    else:
        with target.open("x") as f:
            f.write(text)
    meta = T.load(folder / "meta.json")
    meta.update(table=F.sha(text.encode()), count=len(rows))
    pointer = target.with_suffix(".json")
    if pointer.exists():
        assert T.load(pointer) == meta
    else:
        T.write(pointer, meta)
    return target


def verify_meta(phase, origin="live", client="codex"):
    path = artifact(phase, origin, client)
    m = T.load(path.with_suffix(".json"))
    assert m["table"] == F.sha(path.read_bytes()) and m["frame"] == F.sha(B.MANIFEST.read_bytes())
    assert m["collector"] == F.sha((HERE / "collect.py").read_bytes())
    assert m["task_spec"] == F.sha((HERE / "tasks.py").read_bytes())
    assert m["schedule"] == T.digest(list(B.schedule(T.load(B.MANIFEST),phase,origin)))
    assert m["count"] == len(read(phase,origin,client))
    assert m["lock"] == (F.sha(C.LOCK.read_bytes()) if phase == "transfer" else None)
    return m


def features(info, first, mandatory):
    m = mandatory["feature"]
    outcomes = mandatory["outcomes"]
    refused = not mandatory["admitted"]
    def fails(raw):
        return any(x in ("failed", "error") for x in raw)
    values = (True, refused, first["code"] != "valid", m>0, fails(outcomes[:m]), fails(outcomes[m:]),
              info["modules"]>1, first["count"]>1, first["files"]>1, first["added"]+first["removed"]>=12,
              first["removed"]>first["added"], info["issue_chars"]>=1000, info["context_chars"]>=10000,
              first["removed"]==first["added"]==1, refused and info["modules"]>1, mandatory["regression"]>=3)
    assert len(values) == len(FEATURES)
    return tuple(map(int, values))


def observe(r):
    start = r["arms"]["start"]
    info = {k:r[k] for k in ("modules","issue_chars","context_chars")}
    return features(info, start["candidate"], start["checks"]["gate"])


def ok(x, stage):
    return x["checks"][stage]["admitted"]


def delivered(r, arm):
    start, proposed = r["arms"]["start"], r["arms"][arm]
    if ok(proposed, "gate"):
        return proposed
    return start if ok(start, "gate") else None


def classify(x):
    if x is None:
        return "refused"
    if ok(x, "audit"):
        return "useful"
    audit = x["checks"]["audit"]
    if any(v in ("failed", "error") for v in audit["outcomes"]):
        return "incorrect"
    return "unresolved"


def utility(r, arm, penalty=1, strict=False):
    selected = delivered(r, arm)
    if selected is None:
        return 0
    return 1 if ok(selected,"audit") and (not strict or ok(selected,"probe")) else -penalty


def cost(x):
    if x["client"] == "archive":
        return Counter()
    u = x["usage"]
    read = u.get("cached_input_tokens",u.get("cache_read_input_tokens",0))
    # Claude reports uncached input; Codex includes cached input within input_tokens.
    total = u["input_tokens"]
    if x["client"] == "claude":
        total += read + u.get("cache_creation_input_tokens",0)
    assert 0 <= read <= total
    return Counter(calls=1, input=total, cached=read, output=u["output_tokens"],
                   tokens=total+u["output_tokens"], model_ms=round(1000*x["seconds"]))


def charge(r, arm):
    first, selected = r["arms"]["start"], r["arms"][arm]
    c = cost(first)
    seconds = first["checks"]["gate"]["seconds"]
    if arm != "start":
        c.update(cost(selected))
        if arm == "probe":
            seconds += first["checks"]["probe"]["seconds"]
        if selected["candidate"]["binding"] != first["candidate"]["binding"]:
            seconds += selected["checks"]["gate"]["seconds"]
    c["check_ms"] = round(seconds * 1000)
    return c


def summarize(r, arm):
    selected = delivered(r, arm)
    state = classify(selected)
    original = delivered(r, "start")
    start_ok = classify(original) == "useful"
    c = charge(r, arm)
    c.update({"issues":1, state:1, "revised":int(arm!="start"), "net":utility(r,arm),
              "strict_net":utility(r,arm,strict=True), "arm_"+arm:1,
              "lost":int(start_ok and state!="useful"), "gained":int(not start_ok and state=="useful")})
    if selected:
        audit = selected["checks"]["audit"]
        m = audit["feature"]
        outcomes = audit["outcomes"]
        c.update(delivered=1, target_miss=int(any(x in ("failed","error") for x in outcomes[:m])),
                 regression=int(any(x in ("failed","error") for x in outcomes[m:])),
                 audit_incomplete=int(audit["state"]=="incomplete" or "skipped" in outcomes),
                 probe_miss=int(not ok(selected,"probe")), multifile=int(selected["candidate"]["files"]>1))
    return c


if __name__ == "__main__":
    target = export(Path(sys.argv[1]), *sys.argv[2:6])
    print(target.name, F.sha(target.read_bytes()))
