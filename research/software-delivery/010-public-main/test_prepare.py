"""Local synthetic projects only. All branch movements happen inside TemporaryDirectory."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import threading
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import prepare as p


class Rules(unittest.TestCase):
    def test_table(self):
        lines = subprocess.check_output(["lean","--run",HERE/"Spec.lean"], text=True).splitlines()
        self.assertEqual(len(lines), 188)
        for line in lines[:16]:
            self.assertTrue(line.startswith("'PublicMain.") and
                            line.endswith(("any axioms","depends on axioms: [propext]")))
        offset = 16
        for fn, width in [(p.plan,3), (p.ready,7), (p.slot,2), (p.copies,5)]:
            for n in range(2**width):
                args = [bool(n & (1<<j)) for j in range(width)]
                label, index, answer = lines[offset].split()
                self.assertEqual((label,index), (fn.__name__,str(n)))
                self.assertEqual(str(fn(*args)).lower(), answer)
                offset += 1

    def test_held(self):
        self.assertFalse(p.ready(True,True,True,True,True,True,True))
        self.assertFalse(p.ready(True,True,0,True,True,True,True))

    def test_lag(self):
        self.assertEqual(p.copies(True,True,False,True,False), "pending")


class Project(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.repo = self.dir/"project"
        self.root = self.dir/"reviews"
        self.sources = [self.dir/"authority.git",self.dir/"mirror.git"]
        self.identity = dict(name="Contributor",email="local@example.invalid")
        p.git(self.dir,"init","-q","--template=","-b","main",str(self.repo))
        self.base = self.commit("start")
        for remote in self.sources:
            p.git(self.dir,"init","--bare","-q","--template=",str(remote))
            self.advance(remote,self.base)
        self.git("switch","-qc","feature")
        self.head = self.commit("feature")
        self.inputs = dict(project="public",number=7,base=self.base,head=self.head,mirror=self.base,
                           target="main",base_tree=p.tree(self.repo,self.base),
                           head_tree=p.tree(self.repo,self.head),integrator=self.identity,
                           policy="version1",review="version2",reviewed=True,eligible=True,
                           capacity=True,held=False,impact="Add examples",release=False,
                           checks=["files","history"],profile="v1")
        self.calls = []

    def git(self,*args):
        return p.git(self.repo,*args)

    def commit(self, name, value=None):
        (self.repo/name).write_text(value or name)
        self.git("add","--",name)
        self.git("-c","user.name=Contributor","-c","user.email=local@example.invalid","commit","-qm",name)
        return self.git("rev-parse","HEAD")

    def advance(self,remote,sha):
        # The test harness stands in for the independent maintainer.
        self.assertEqual(remote.parent,self.dir)
        self.git("push","-q",str(remote),sha+":refs/heads/main")

    def read(self):
        return self.inputs

    def check(self,work,name,commit,frame):
        self.calls.append(name)
        self.assertEqual(p.git(work,"rev-parse","HEAD"),commit)
        self.assertTrue((work/"feature").exists())
        self.assertFalse(p.git(work,"remote"))
        return "git diff --check",0,p.git(work,"diff","--check",frame["base"],commit).encode()

    def prepare(self, runner=None, **kw):
        return p.prepare(self.root,self.repo,self.read,runner or self.check,**kw)

    def new_base(self, name="unrelated", value=None):
        self.git("switch","-q","main")
        b = self.commit(name,value)
        self.inputs.update(base=b,mirror=b,base_tree=p.tree(self.repo,b))
        return b

    def test_reuse(self):
        report = self.prepare()
        self.assertEqual((report["mode"],report["commit"]),("reuse",self.head))
        self.assertEqual(self.prepare(existing_only=True)["id"],report["id"])
        self.assertEqual(self.calls,["files","history"])
        self.inputs["number"] = 8
        with self.assertRaisesRegex(p.Stop,"pending"):
            self.prepare()

    def test_diverged(self):
        old = self.prepare()
        base = self.new_base()
        with self.assertRaisesRegex(p.Stop,"no current"):
            self.prepare(existing_only=True)
        self.inputs["review"] = "fresh"
        change = self.prepare()
        self.assertNotEqual(old["commit"],change["commit"])
        work = p.current(self.root)/"work"
        self.assertEqual(p.git(work,"rev-parse","HEAD^1"),base)
        self.assertEqual(p.git(work,"rev-parse","HEAD^2"),self.head)
        self.assertEqual(p.git(work,"show","HEAD:unrelated"),"unrelated")
        self.assertEqual(self.calls,["files","history"]*2)
        self.root = self.dir/"independent"
        self.assertEqual(self.prepare()["commit"],change["commit"])

    def test_present(self):
        self.inputs.update(head=self.base,head_tree=self.inputs["base_tree"],reviewed=False)
        self.assertEqual(self.prepare()["state"],"included")
        self.assertFalse(self.calls)
        self.assertFalse((self.root/"current").exists())

    def test_conflict(self):
        self.new_base("feature","conflicts")
        with self.assertRaisesRegex(p.Stop,"merge-tree"):
            self.prepare()
        self.assertFalse(self.calls)

    def test_equal(self):
        self.git("switch","-q","main")
        self.commit("start","intermediate")
        self.commit("start","start")
        self.new_base("feature")
        with self.assertRaisesRegex(p.Stop,"same tree"):
            self.prepare()
        self.assertFalse(self.calls)

    def test_guards(self):
        for field, value in [("held",True),("reviewed",False),("capacity",False),("eligible",False),
                             ("checks",[]),("checks",["files"]*2),("mirror",self.head),
                             ("base_tree",self.inputs["head_tree"]),("number",True)]:
            old = self.inputs[field]
            self.inputs[field] = value
            with self.assertRaises(p.Stop):
                self.prepare()
            self.inputs[field] = old
        self.assertFalse(self.calls)

    def test_move(self):
        def run(*args):
            self.inputs["reviewed"] = False
            return self.check(*args)
        with self.assertRaisesRegex(p.Stop,"withdrawn"):
            self.prepare(run)
        self.assertFalse((self.root/"current").exists())

    def test_base_race(self):
        def run(*args):
            if not self.calls:
                self.new_base()
            return self.check(*args)
        with self.assertRaisesRegex(p.Stop,"withdrawn"):
            self.prepare(run)

    def test_fail(self):
        with self.assertRaisesRegex(p.Stop,"check failed"):
            self.prepare(lambda *_:("test",1,b"failed"))
        self.assertFalse((self.root/"current").exists())

    def test_edit(self):
        def edit(work,*args):
            (work/"start").write_text("different")
            return "test",0,b""
        with self.assertRaisesRegex(p.Stop,"checkout changed"):
            self.prepare(edit)

    def test_corrupt(self):
        self.prepare()
        (p.current(self.root)/"files.log").write_bytes(b"substitution")
        with self.assertRaisesRegex(p.Stop,"evidence changed"):
            self.prepare()

    def test_pair(self):
        barrier=threading.Barrier(2,timeout=10)
        def worker():
            barrier.wait()
            return self.prepare()["state"]
        with ThreadPoolExecutor(2) as pool:
            workers = [pool.submit(worker) for _ in range(2)]
            self.assertEqual(sorted(w.result() for w in workers),["create","existing"])
        self.assertEqual(len(self.calls),2)

    def test_mirrors(self):
        def read():
            result={}
            for key,repo in zip(("authority","mirror"),self.sources):
                tip=p.git(repo,"rev-parse","refs/heads/main")
                result[key]=[tip,p.tree(repo,tip)]
            return result
        def verify(reader=read):
            return p.verify_copies(self.repo,self.head,self.inputs["head_tree"],reader)["result"]
        self.assertEqual(verify(),"unconfirmed")
        self.advance(self.sources[0],self.head)
        self.assertEqual(verify(),"pending")
        old = read()
        self.advance(self.sources[1],self.head)
        self.assertEqual(verify(),"exact")
        readings=iter([old,read()])
        self.assertEqual(verify(lambda:next(readings)),"moved")
        false = read()
        false["mirror"][1] = self.inputs["base_tree"]
        with self.assertRaisesRegex(p.Stop,"source tree"):
            verify(lambda:false)
        later=self.commit("later")
        for r in self.sources:
            self.advance(r,later)
        self.assertEqual(verify(),"included")


if __name__=="__main__":
    unittest.main(verbosity=2)
