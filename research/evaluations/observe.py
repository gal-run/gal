"""Controlled observations for Evaluations Research 001. Network-free. Python 3.12."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import sqlite3
import subprocess as sp
import sys

# Authored fixtures only. Each caller supplies a function to the model.
MODEL = '"""A tiny appointment model."""\n\n\ndef valid(number):\n    return number > 0\n\n\n' \
        'def appointment(number, on_valid):\n    if not valid(number):\n        return False\n    return True\n'
NEW = MODEL.replace("    return True", "    return on_valid(number)")
CALLER = '''import sqlite3
from model import appointment

with sqlite3.connect("record.db") as db:
    def action(number):
        {body}
        return number > 0
    assert appointment(7, action)
'''
PURE = CALLER.format(body="pass")
WRITE = CALLER.format(body='db.execute("insert into events values (?)", (number,))')
DIAG = [("model.py",11,"added"), ("model.py",9,"near"),
        ("model.py",5,"far"), ("caller.py",6,"caller")]
FIXED = dict(HOME=os.environ["HOME"],PATH=os.environ["PATH"],LC_ALL="C.UTF-8",
             GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,GIT_AUTHOR_NAME="Test",
             GIT_AUTHOR_EMAIL="test@example.org",GIT_COMMITTER_NAME="Test",
             GIT_COMMITTER_EMAIL="test@example.org",GIT_AUTHOR_DATE="2001-01-01T00:00:00Z",
             GIT_COMMITTER_DATE="2001-01-01T00:00:00Z")


def call(folder,*args,stdin=""):
    p = sp.run(args,cwd=folder,text=True,capture_output=True,env=FIXED,input=stdin)
    if p.returncode:
        raise RuntimeError((args,p.returncode,p.stdout,p.stderr))
    return p.stdout


def observe(folder):
    file = folder/"record.db"
    with sqlite3.connect(file) as db:
        db.execute("create table if not exists events (item integer)")
        before = db.execute("select count(*) from events").fetchone()[0]
    db.close()
    # Python reads only the two fixed programs written by make(). No user paths.
    call(folder,sys.executable,"-E","-s","-S","-B","caller.py")
    with sqlite3.connect(file) as db:
        after = db.execute("select count(*) from events").fetchone()[0]
    db.close()
    return after-before


def filter_lines(folder,mode,rows):
    request = "".join(f"{path}:{line}:1: mark-{key}\n" for path,line,key in rows)
    text = call(folder,"reviewdog","-reporter=local","-efm=%f:%l:%c: %m",
                "-diff=git diff --no-ext-diff --unified=3 base...proposed",
                "-filter-mode="+mode,stdin=request)
    return dict(stdout=text, markers=sorted(k for _,_,k in DIAG if "mark-"+k in text))


def make(name,caller):
    with TemporaryDirectory() as td:
        f = Path(td)
        def git(*args):
            return call(f,"git",*args).rstrip("\n")
        def commit(label):
            git("add","model.py","caller.py")
            git("commit","-qm",label)
            git("tag",label)
            return git("rev-parse","HEAD")
        def snapshot(label):
            return dict(revision=commit(label),model=git("rev-parse","HEAD:model.py"),
                        caller=git("rev-parse","HEAD:caller.py"),writes=observe(f))
        git("init","-q","--object-format=sha1","-b","topic")
        (f/"model.py").write_text(MODEL)
        (f/"caller.py").write_text(caller)
        r = dict(name=name,control=snapshot("base"))
        (f/"model.py").write_text(NEW)
        r["changed"] = snapshot("proposed")
        patch = git("diff","--no-ext-diff","--unified=3","base...proposed")
        r.update(diff=patch,caller_rule="insert into events" in (f/"caller.py").read_text())
        if name=="writer":
            r["delivery"]={k:filter_lines(f,k,DIAG) for k in ["added","diff_context","file","nofilter"]}
            r["caller_only"]=filter_lines(f,"added",DIAG[-1:])
            r["empty"]=filter_lines(f,"added",[])
            (f/"caller.py").write_text(PURE)
            r["repair"]=snapshot("repaired")
        return r


def loss(rows,view):
    groups = defaultdict(Counter)
    for r in rows:
        groups[view(r)][bool(r["changed"]["writes"])]+=1
    return sum(min(n[True],n[False]) for n in groups.values())


def measurement():
    rows = [make("pure",PURE),make("writer",WRITE)]
    return dict(cases=rows, reviewdog=call(".","reviewdog","-version").strip(),
                minority=dict(constant=loss(rows,lambda x:()),
                              patch=loss(rows,lambda x:x["diff"]),
                              with_caller=loss(rows,lambda x:(x["diff"],x["changed"]["caller"]))),
                simple_rule_errors=sum(x["caller_rule"]!=bool(x["changed"]["writes"]) for x in rows),
                fixtures={k:sha256(s.encode()).hexdigest() for k,s in
                          (("model",NEW),("caller_pure",PURE),("caller_write",WRITE))})


if __name__=="__main__":
    print(json.dumps(measurement(),sort_keys=True,indent=2))
