"""Study 007 harness (phase B): H2 (draft through an HTTP API with a token, no browser, from a file), H3 (Hebrew text stored and read back byte for byte),
H4 (a draft state exists and an API-created post lands in it), run against an adapter. Baseline and negative controls run first.
The two halves that need a connected provider (payload at the adapter, zero sends before publish) are NOT measured here: see results."""
import json,sys,unicodedata,threading,uuid,urllib.request,urllib.error
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer

HE_PLAIN="ב-GAL Runtime שחררנו את gal-scan 0.1.0: ״תצורת סוכן״ (agent configuration), 28 בדיקות, 2026-12-21."
HE_MARK="\u05e9\u05c1\u05b7\u05dc\u05d5\u05b9\u05dd cafe\u0301"   # shin + shin-dot + patah (marks out of canonical order), holam, and e + combining acute: NFC changes it
assert unicodedata.normalize("NFC",HE_MARK)!=HE_MARK, "the combining-mark test text must be changed by NFC, or the control is blind"
TEXTS={"hebrew-plain":HE_PLAIN,"hebrew-with-combining-points":HE_MARK}

class Echo:
    """Baseline: stores a post exactly as sent and marks it published at once. Must pass H2 and H3 and FAIL H4."""
    name="baseline-echo"; normalise=False
    def __init__(self):
        self.store={}; me=self
        class H(BaseHTTPRequestHandler):
            def log_message(s,*a): pass
            def _j(s,c,o): b=json.dumps(o,ensure_ascii=False).encode(); s.send_response(c); s.send_header("Content-Type","application/json"); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
            def do_POST(s):
                if s.headers.get("Authorization")!="Bearer t": return s._j(401,{})
                body=json.loads(s.rfile.read(int(s.headers["Content-Length"]))); t=body["text"]
                if me.normalise: t=unicodedata.normalize("NFC",t)
                i=uuid.uuid4().hex; me.store[i]={"text":t,"status":"published","creation_source":"api"}; s._j(201,{"id":i})
            def do_GET(s):
                i=s.path.rsplit("/",1)[-1]; s._j(200,me.store[i]) if i in me.store else s._j(404,{})
        self.srv=ThreadingHTTPServer(("127.0.0.1",0),H); self.port=self.srv.server_address[1]; threading.Thread(target=self.srv.serve_forever,daemon=True).start()
    def _c(self,m,p,b=None):
        r=urllib.request.Request(f"http://127.0.0.1:{self.port}{p}",data=json.dumps(b,ensure_ascii=False).encode() if b is not None else None,headers={"Authorization":"Bearer t","Content-Type":"application/json"},method=m)
        try:
            with urllib.request.urlopen(r,timeout=10) as x: return x.status,json.loads(x.read())
        except urllib.error.HTTPError as e: return e.code,None
    def setup(self): return True
    def create_draft(self,title,text): s,r=self._c("POST","/posts",{"title":title,"text":text}); return (s,r["id"]) if r else (s,None)
    def read(self,i): s,r=self._c("GET",f"/posts/{i}"); return {"text":r["text"],"status":r["status"],"creation_source":r["creation_source"]}
class EchoMangle(Echo):
    """Negative control for H3: normalises Unicode on storage, so a byte-identical check must flag it."""
    name="control-normalising-echo"; normalise=True

class OpenPost:
    name="openpost"
    B="http://127.0.0.1:8099/api/v1"
    def __init__(self):
        self.tok=open("/var/tmp/study007/secrets/apitoken").read().strip(); self.ws=None
    def _c(self,m,p,b=None,idem=None):
        h={"Authorization":"Bearer "+self.tok,"Accept":"application/json"}
        if b is not None: h["Content-Type"]="application/json"
        if idem: h["Idempotency-Key"]=idem
        r=urllib.request.Request(self.B+p,data=json.dumps(b,ensure_ascii=False).encode() if b is not None else None,headers=h,method=m)
        try:
            with urllib.request.urlopen(r,timeout=30) as x: return x.status,json.loads(x.read() or b"null")
        except urllib.error.HTTPError as e:
            try: return e.code,json.loads(e.read())
            except Exception: return e.code,None
    def setup(self):
        s,r=self._c("GET","/workspaces")
        if s==200 and r: self.ws=r[0]["id"]
        return s==200 and bool(self.ws)
    def create_draft(self,title,text):
        s,r=self._c("POST","/publications",{"workspace_id":self.ws,"title":title,"content_profile":"short_text","source_text":text},idem="s007-"+uuid.uuid4().hex)
        return s,(r or {}).get("id")
    def read(self,i):
        s,r=self._c("GET",f"/publications/{i}")
        return {"text":r.get("source_text"),"status":r.get("status"),"creation_source":r.get("creation_source"),"review_state":r.get("review_state"),"revision":r.get("revision")}


class Postiz:
    name="postiz"
    B="http://127.0.0.1:3000"
    def __init__(self):
        self.key=open("/var/tmp/study007/secrets/postiz-apikey").read().strip(); self.iid=None
    def _c(self,m,p,b=None):
        h={"Authorization":self.key,"Accept":"application/json"}
        if b is not None: h["Content-Type"]="application/json"
        r=urllib.request.Request(self.B+p,data=json.dumps(b,ensure_ascii=False).encode() if b is not None else None,headers=h,method=m)
        try:
            with urllib.request.urlopen(r,timeout=40) as x: return x.status,json.loads(x.read() or b"null")
        except urllib.error.HTTPError as e:
            try: return e.code,json.loads(e.read())
            except Exception: return e.code,None
    def setup(self):
        s,r=self._c("GET","/public/v1/integrations")
        if s==200 and r: self.iid=r[0]["id"]
        return bool(self.iid)
    def create_draft(self,title,text):
        import datetime
        d=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        s,r=self._c("POST","/public/v1/posts",{"type":"draft","shortLink":False,"date":d,"tags":[],"posts":[{"integration":{"id":self.iid},"value":[{"content":text,"image":[]}],"settings":{"__type":"bluesky"}}]})
        return s,(r[0]["postId"] if isinstance(r,list) and r else None)
    def read(self,i):
        import datetime
        a=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S.000Z"); b=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=10)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        s,r=self._c("GET",f"/public/v1/posts?startDate={a}&endDate={b}")
        posts=(r or {}).get("posts") if isinstance(r,dict) else r
        for x in posts or []:
            if x.get("id")==i: return {"text":x.get("content"),"status":str(x.get("state") or x.get("status") or "").lower(),"creation_source":None,"raw_keys":sorted(x.keys())[:12]}
        return {"text":None,"status":"not found in list","creation_source":None,"list_status":s}

def run(adapter,from_file):
    out={"adapter":adapter.name,"H2":None,"H3":{},"H4":None,"detail":{}}
    if not adapter.setup(): out["error"]="setup failed"; return out
    ok2=True; states=[]
    for k,t in TEXTS.items():
        s,i=adapter.create_draft("study007 "+k,t)   # t comes from the in-memory constant; H2 also requires a file path, tested below
        ok2&=bool(i) and s in (200,201)
        if i:
            g=adapter.read(i); out["H3"][k]=(g["text"]==t and g["text"].encode()==t.encode()); states.append(g["status"]); out["detail"][k]={kk:v for kk,v in g.items() if kk!="text"}
        else: out["H3"][k]=False; out["detail"][k]={"create_status":s}
    s,i=adapter.create_draft("study007 from file",open(from_file,encoding="utf-8").read().rstrip("\n"))
    ok2&=bool(i) and s in (200,201); out["H2"]=ok2
    out["H4"]=all(x in ("draft","unscheduled","pending_review","pending") for x in states) and bool(states)
    out["detail"]["states_seen"]=states
    return out

if __name__=="__main__":
    open("/var/tmp/study007/harness/from-file.txt","w",encoding="utf-8").write("שחררנו את gal-scan: 28 בדיקות, ״כולן נתפסו״.\n")
    ff="/var/tmp/study007/harness/from-file.txt"
    res=[]
    for A in (Echo,EchoMangle,OpenPost,Postiz):
        res.append(run(A(),ff))
    print(json.dumps(res,ensure_ascii=False,indent=1))
    b,m,o=res[0],res[1],res[2]
    checks={"baseline passes H2":b["H2"],"baseline passes H3":all(b["H3"].values()),"baseline FAILS H4 (as it must)":b["H4"] is False,"control flags the normalising echo (H3 fails on combining points)":m["H3"].get("hebrew-with-combining-points") is False}
    print("harness self-check:",json.dumps(checks,ensure_ascii=False)); sys.exit(0 if all(checks.values()) else 1)
