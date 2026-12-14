"""Small independent oracles for the claims. Run from any directory with python3 -IB."""
import importlib.util, itertools, sys, unittest, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('replay',ROOT/'study/replay.py')
R=importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
P,T,H=R.H.P,R.T,R.H
cache=Path(sys.argv.pop(1)).resolve() if len(sys.argv)>1 else None

class Checks(unittest.TestCase):
    def test_no_silent_fallback(self):
        for line in ['Do your best','',T.RULE+' Except for release branches.',T.RULE+'\nAlso check the answer.',
                     'Before handover, skip compatibility tests.', 'Before integration, change at most 0 files.',
                     'Before merging, change at least 3 files.']:
            self.assertEqual(P.compile_line(line)['status'],'review')
            with self.assertRaises(ValueError):P.bind(line,P.compile_line(line))
    def test_instruction_digest(self):
        plan=P.compile_line(T.RULE)
        with self.assertRaises(ValueError):P.bind(T.RULE.upper(),plan)
        with self.assertRaises(ValueError):P.bind(T.RULE,dict(plan,events=['integration']))
    def test_events(self):
        for text,event in [('handoff','handover'),('merging','integration')]:
            plan=P.compile_line('Before '+text+', modified packages must pass compatibility tests.')
            self.assertEqual(plan['status'],'review')
            plan=P.compile_line('Before '+text+', edited packages must pass compatibility tests.')
            self.assertEqual(plan['events'],[event])
            self.assertEqual(P.schedule(plan,event,{'b'},{'a':['b'],'b':[]}),{'b'})
            self.assertIsNone(P.schedule(plan,'unrelated',{'b'},{'b':[]}))
    def test_cyclic_dependencies(self):
        graph={'a':['b'],'b':['a'],'c':['b'],'d':[]}
        self.assertEqual(P.affected(graph,{'b'}),set('abc'))
        with self.assertRaises(ValueError):P.affected(graph,{'e'})
        with self.assertRaises(ValueError):P.affected({'a':['b']},{'a'})
    def test_waiver(self):
        self.assertEqual(P.supplement({'a','b'},{'b','c'}),{'a'})
        self.assertFalse(P.file_decision(P.compile_line('Before integration, touch at most 2 files.'),'integration',None))
    def test_registry(self):
        for kind,(_,_,phrase) in P.KINDS.items():
            plan=P.compile_line('Always '+phrase+'.')
            self.assertEqual(plan['kind'],kind)
            with self.assertRaises(ValueError):P.evidence(plan,'other',{},{})
            k=plan['field']
            self.assertFalse(P.evidence(plan,plan['events'][0],{k:1},{k:True}))
    def test_no_decisive_observer(self):
        self.assertEqual(P.minimal([(False,{})]),[])
        self.assertEqual(P.minimal([(True,{})]),[()])
    def test_all_local_boolean_decisions(self):
        for truth in itertools.product([False,True],repeat=4):
            rows=[(truth[2*a+b],{0:a,1:b}) for a,b in itertools.product([0,1],repeat=2)]
            selected=P.minimal(rows)
            for mask in range(4):
                points={i for i in (0,1) if mask&(1<<i)}
                oracle=any(all(g==all(f[2*i+o[i]] for i in points) for g,o in rows)
                           for f in itertools.product([False,True],repeat=4))
                self.assertEqual(any(set(s)<=points for s in selected),oracle)
    def test_workspace_binding(self):
        original=b'    return soft_str(s).upper()\n'
        self.assertEqual(T.extract('jinja-prefix',original,original),'soft_str(s).upper()')
        with self.assertRaises(ValueError):T.extract('jinja-prefix',original+b'changed',original)
    def test_compatibility_and_utility(self):
        self.assertTrue(T.check('jinja-prefix','soft_str(s).upper()')['compat'])
        self.assertFalse(T.check('jinja-prefix','soft_str(s).upper()')['feature'])
        exp='(s[1:] if len(s)>1 and s[0]=="@" and s[1]!="@" else s).upper()'
        self.assertTrue(T.check('jinja-prefix',exp,'v1')['compat'])
        self.assertFalse(T.check('jinja-prefix',exp,'v2')['compat'])
        self.assertTrue(T.check('jinja-prefix',exp,'v2')['feature'])
    def test_unknown_operations(self):
        for s in ['strange(s)','s.bad_member()', 'x'*600, 's\ns', 's # none']:
            self.assertFalse(T.check('jinja-prefix',s)['compat'])
    def test_finite_retrieval(self):
        a=H.module(ROOT/'study/interpretation.py')
        self.assertEqual(a.vector('Example '),a.vector('EXAMPLE'))
    def test_live_data(self):
        self.assertEqual(len(R.load()),12)
        self.assertEqual(len(list(R.paths())),144)
    def test_dynamic(self):
        V=H.module(ROOT/'study/verify.py')
        stats=V.dynamic()
        self.assertEqual(stats['cases'],64*15*16)
        self.assertEqual(stats['selections'],64*15*16*16)
    def test_altered_policy(self):
        if cache is None:self.skipTest('supply a source directory for live Git probes')
        original=T.source('click',cache)
        m=H.manifest('click-prefix','v1')
        self.assertFalse(R.push(cache,m,original,True,'Different instruction.\n')[0])
        self.assertFalse(R.push(cache,dict(m,registry='stale'),original,True)[0])
        self.assertTrue(R.push(cache,m,original,True)[0])

if __name__=='__main__':unittest.main()
