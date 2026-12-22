#!/usr/bin/env python3
"""Amendment 2: what does OpenPost send, and when? Run against a build with recorder.patch and recorder.py.

  python3 -I observe.py connect|run  API_BASE SECRETS_DIR LOG.jsonl STATE.json RESULT.json [WAIT_SECONDS]

connect: attaches invented accounts through the tool's own connect flows. run: H3b, H4b, H4c with their controls.
"""
import json, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request, uuid

mode, base, secrets, log, state_path, result_path = sys.argv[1:7]
wait = int(sys.argv[7]) if len(sys.argv) > 7 else 60
# the two texts of phase B: plain Hebrew with Latin, digits and gershayim; and marks out of canonical order plus a decomposed letter
TEXTS = {"plain": '\u05d1-GAL Runtime \u05e9\u05d7\u05e8\u05e8\u05e0\u05d5 \u05d0\u05ea gal-scan 0.1.0: \u05f4\u05ea\u05e6\u05d5\u05e8\u05ea \u05e1\u05d5\u05db\u05df\u05f4 (agent configuration), 28 \u05d1\u05d3\u05d9\u05e7\u05d5\u05ea, 2026-12-21.',
         "marks": '\u05e9\u05c1\u05b7\u05dc\u05d5\u05b9\u05dd cafe\u0301'}
assert unicodedata.normalize("NFC", TEXTS["marks"]) != TEXTS["marks"], "the marks text must change under NFC"
secret = lambda n: open(f"{secrets}/{n}").read().strip()

def moved(t):
    """t with the first pair of adjacent combining marks swapped (the negative control)."""
    i = next(i for i in range(len(t) - 1) if unicodedata.combining(t[i]) and unicodedata.combining(t[i + 1]))
    return t[:i] + t[i + 1] + t[i] + t[i + 2:]
assert moved(TEXTS["marks"]) != TEXTS["marks"]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None
opener = urllib.request.build_opener(NoRedirect)

def call(method, path, body=None, token=None, key=None):
    h = {"Accept": "application/json"}
    if body is not None: h["Content-Type"] = "application/json"
    if token: h["Authorization"] = "Bearer " + token
    if key: h["Idempotency-Key"] = key
    r = urllib.request.Request(base + path, data=None if body is None else json.dumps(body, ensure_ascii=False).encode(), headers=h, method=method)
    try:
        with opener.open(r, timeout=60) as x: raw, code, loc = x.read(), x.status, None
    except urllib.error.HTTPError as e: raw, code, loc = e.read(), e.code, e.headers.get("Location")
    try: return code, json.loads(raw or b"null"), loc
    except ValueError: return code, raw[:200].decode("utf-8", "replace"), loc

def requests(): 
    try: return [json.loads(l) for l in open(log, encoding="utf-8")]
    except FileNotFoundError: return []

def post_text(r):
    """(platform, text) when this captured request writes a post, else None."""
    p, host = urllib.parse.urlparse(r["path"]).path, r["host"]
    if r["method"] != "POST": return None
    form = lambda: {k: v[0] for k, v in urllib.parse.parse_qs(r["body"], keep_blank_values=True).items()}
    if "createRecord" in p: return "bluesky", json.loads(r["body"])["record"]["text"]
    if "applyWrites" in p: return "bluesky", json.loads(r["body"])["writes"][0]["value"]["text"]
    if p.endswith("/rest/posts"): return "linkedin", json.loads(r["body"])["commentary"]
    if p.endswith("/2/tweets"): return "x", json.loads(r["body"])["text"]
    if host == "graph.threads.net" and p.endswith("/threads"):
        f = form() or {}; q = urllib.parse.parse_qs(urllib.parse.urlparse(r["path"]).query)
        return "threads", f.get("text") or q.get("text", [""])[0]
    if host == "graph.facebook.com" and p.endswith("/feed"): return "facebook", form().get("message", "")
    return None
visible = lambda r: (post_text(r) or (None,))[0] if post_text(r) else ("threads-publish" if r["path"].split("?")[0].endswith("/threads_publish") else None)

login = call("POST", "/auth/login", {"email": "study007@example.invalid", "password": secret("pw")})
token = login[1]["token"]; ws = call("GET", "/workspaces", token=token)[1][0]["id"]
accounts = lambda: (lambda b: b if isinstance(b, list) else (b or {}).get("items", []))(call("GET", f"/accounts?workspace_id={ws}", token=token)[1])

if mode == "connect":
    print("bluesky", call("POST", "/accounts/bluesky/login", {"workspace_id": ws, "handle": "study007.bsky.social", "app_password": "invented-pass-word"}, token)[:2])
    for p in ("linkedin", "facebook", "threads", "x"):
        code, body, _ = call("GET", f"/accounts/{p}/auth-url?workspace_id={ws}", token=token)
        url = (body or {}).get("url") if isinstance(body, dict) else None
        if not url: print(p, "auth-url", code, str(body)[:300]); continue
        q = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(url).query).items()}
        cb = {"code": "inventedcode", "state": q.get("state", "")} if "state" in q else {"oauth_token": q.get("oauth_token", ""), "oauth_verifier": "v"}
        code, body, loc = call("GET", f"/accounts/{p}/callback?" + urllib.parse.urlencode(cb), token=token)
        print(p, "callback", code, loc, str(body)[:200] if not loc else "")
        lq = urllib.parse.parse_qs(urllib.parse.urlparse(loc or "").query)
        conn = next((v[0] for k, v in lq.items() if "connection" in k or "selection" in k), None)
        if conn:
            opts = call("GET", f"/accounts/selections/{conn}", token=token)[1]
            ids = [o["id"] for o in (opts.get("options") or opts.get("accounts") or [])]
            print("  selection", ids, call("POST", f"/accounts/selections/{conn}/complete", {"selection_ids": ids[:1]}, token)[:2])
    print("connected:", [(a.get("platform"), a.get("id")) for a in accounts()])
    sys.exit()

api = secret("apitoken"); acc = {a["platform"]: a["id"] for a in accounts() if a.get("is_active", True)}
out = {"commit": "fae012c + recorder.patch", "platforms": sorted(acc), "wait_seconds": wait, "texts": {}}
for name, text in TEXTS.items():
    row = out["texts"][name] = {}
    c, d, _ = call("POST", "/publications", {"workspace_id": ws, "title": f"study007 {name}", "content_profile": "short_text", "source_text": text,
                   "social_account_ids": list(acc.values())}, api, str(uuid.uuid4()))
    row["create"] = [c, (d or {}).get("status") if isinstance(d, dict) else str(d)[:300]]
    if c not in (200, 201): continue
    mark = len(requests()); time.sleep(wait)
    row["writes_before_publish"] = [visible(r) for r in requests()[mark:] if visible(r)]
    row["requests_before_publish"] = len(requests()) - mark
    mark = len(requests()); d = call("GET", f"/publications/{d['id']}", token=api)[1]; k = str(uuid.uuid4())
    pub = lambda key: call("POST", f"/publications/{d['id']}/publish-now", {"expected_revision": d["revision"]}, api, key)
    p1 = pub(k); row["publish"] = [p1[0], str(p1[1])[:400] if p1[0] >= 300 else (p1[1] or {}).get("status")]
    time.sleep(45); after = requests()[mark:]
    row["writes_after_publish"] = [visible(r) for r in after if visible(r)]
    row["payload"] = {}
    for r in after:
        if (pt := post_text(r)): row["payload"][pt[0]] = {"identical": pt[1] == text, "sent": ascii(pt[1]),
                                 "control_flags_a_moved_mark": pt[1] != moved(text) if name == "marks" else None}
    mark = len(requests()); row["repeat_same_key"] = pub(k)[0]; row["repeat_new_key"] = pub(str(uuid.uuid4()))[0]
    time.sleep(30); row["writes_after_repeat"] = [visible(r) for r in requests()[mark:] if visible(r)]
    g = call("GET", f"/publications/{d['id']}", token=api)[1]
    row["final"] = [g.get("status"), [(x.get("platform"), x.get("status"), str(x.get("error_message") or x.get("error") or "")[:120]) for x in g.get("renditions", [])]]
json.dump(out, open(result_path, "w"), indent=1, ensure_ascii=True); print(json.dumps(out, indent=1))
