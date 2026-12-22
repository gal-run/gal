#!/usr/bin/env python3
"""A local TLS server that stands in for the platforms: it records every request and returns the smallest answer the tool accepts.

  python3 -I recorder.py PORT CERT KEY LOG.jsonl

All identities and tokens are invented. Standard library only.
"""
import base64, json, ssl, sys, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

port, cert, key, log = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
seq = [0]

def jwt():
    enc = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode()
    return f'{enc({"alg": "none"})}.{enc({"exp": int(time.time()) + 86400, "sub": "did:plc:study007"})}.sig'

def answer(host, method, path, body):
    q = urllib.parse.urlparse(path).path
    seq[0] += 1
    n = seq[0]
    did = "did:plc:study007aaaaaaaaaaaaaaa"
    if "resolveHandle" in q: return {"did": did}
    if host == "plc.directory":
        return {"id": did, "alsoKnownAs": ["at://study007.bsky.social"], "service": [{"id": "#atproto_pds",
                "type": "AtprotoPersonalDataServer", "serviceEndpoint": "https://bsky.social"}]}
    if "createSession" in q or "refreshSession" in q or "getSession" in q:
        return {"did": did, "handle": "study007.bsky.social", "accessJwt": jwt(), "refreshJwt": jwt(), "emailConfirmed": True, "active": True}
    if "app.bsky.actor.getProfile" in q: return {"did": did, "handle": "study007.bsky.social", "displayName": "Study"}
    if "createRecord" in q or "applyWrites" in q:
        return {"uri": f"at://{did}/app.bsky.feed.post/{n}", "cid": f"bafy{n}", "results": []}
    if "oauth/request_token" in q: return f"oauth_token=rt{n}&oauth_token_secret=rs{n}&oauth_callback_confirmed=true"
    if host == "api.twitter.com" and "oauth/access_token" in q:
        return "oauth_token=at&oauth_token_secret=as&user_id=1&screen_name=study007"
    if q.endswith("/oauth/v2/accessToken") or "access_token" in q or q.endswith("/oauth2/token"):
        return {"access_token": "invented-token", "refresh_token": "invented-refresh", "expires_in": 5184000, "token_type": "bearer", "user_id": 1007,
                "scope": "openid profile w_member_social tweet.read tweet.write users.read offline.access"}
    if q.endswith("/v2/userinfo"): return {"sub": "study007", "name": "Study", "given_name": "Study"}
    if q.endswith("/rest/posts"): return {"id": f"urn:li:share:{n}"}
    if q.endswith("/2/users/me"): return {"data": {"id": "1", "name": "Study", "username": "study007"}}
    if q.endswith("/2/tweets") and method == "POST": return {"data": {"id": str(n), "text": "ok"}}
    if q.endswith("/me/permissions"):
        return {"data": [{"permission": p, "status": "granted"} for p in ("pages_show_list", "pages_manage_posts", "pages_read_engagement",
                "pages_read_user_content", "pages_manage_engagement", "read_insights", "business_management", "public_profile", "pages_manage_metadata")]}
    if q.endswith("/me/accounts"):
        return {"data": [{"id": "2007", "name": "Study Page", "access_token": "invented-page-token",
                          "tasks": ["CREATE_CONTENT", "MANAGE", "MODERATE", "ANALYZE", "ADVERTISE"]}]}
    if host == "graph.threads.net":
        if q.endswith("/me"): return {"id": "1007", "username": "study007", "name": "Study"}
        if method == "GET": return {"id": str(n), "status": "FINISHED", "permalink": "https://www.threads.com/@study007/post/x"}
        return {"id": str(n)}
    if host.startswith("graph.") and method == "GET": return {"id": "2007", "name": "Study Page", "permalink_url": "https://www.facebook.com/2007/x"}
    if host.startswith("graph."): return {"id": f"2007_{n}"}
    return {}

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def do(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.headers.get("Transfer-Encoding") == "chunked":
            raw = b""
            while (size := int(self.rfile.readline().strip() or b"0", 16)): raw += self.rfile.read(size); self.rfile.readline()
            self.rfile.readline()
        host = self.headers.get("Host", "")
        with open(log, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": time.time(), "host": host, "method": self.command, "path": self.path,
                                "type": self.headers.get("Content-Type"), "body": raw.decode("utf-8", "surrogateescape")}, ensure_ascii=True) + "\n")
        a = answer(host, self.command, self.path, raw)
        data = a.encode() if isinstance(a, str) else json.dumps(a).encode()
        self.send_response(201 if self.path.endswith("/rest/posts") or self.path.endswith("/2/tweets") else 200)
        self.send_header("Content-Type", "application/x-www-form-urlencoded" if isinstance(a, str) else "application/json")
        if isinstance(a, dict) and "id" in a: self.send_header("x-restli-id", str(a["id"]))
        self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do
    def log_message(self, *a): pass

s = ThreadingHTTPServer(("127.0.0.1", port), H)
c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain(cert, key)
s.socket = c.wrap_socket(s.socket, server_side=True); s.serve_forever()
