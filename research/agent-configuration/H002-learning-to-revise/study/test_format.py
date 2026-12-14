"""Checks for the M38 intervention and the distinction between choice and delivery."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


def local(stem):
    spec=importlib.util.spec_from_file_location(stem,Path(__file__).with_name(stem+".py"))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


B=local("format_score")
P,T=B.P,B.T
S=local("test_protocol").S
ANSWER=T.canonical([["f0",1,1,"v = 3"]])


def item(answer,initial=None,admitted=True):
    return dict(client="codex",candidate=T.candidate(answer,S,initial),seconds=2.,
                usage=dict(input_tokens=19,output_tokens=3,cached_input_tokens=2),
                checks=dict(gate=dict(admitted=admitted),audit=dict(admitted=admitted,outcomes=[])))


class TestRepresentation(unittest.TestCase):
    def test_line_end(self):
        candidate,values,prompts=P.inputs(ANSWER,S)
        self.assertEqual(values["explicit"],T.canonical([["f0",1,1,"v = 3\n"]]))
        self.assertEqual(prompts["explicit"],prompts["archive"])
        self.assertNotEqual(prompts["original"],prompts["archive"])
        self.assertTrue(all(candidate["patch"]==T.candidate(v,S)["patch"] for v in values.values()))

    def test_range_change(self):
        candidate,values,prompts=P.inputs(T.canonical([["f0",1,2,"v = 3\nw = 2"]]),S)
        self.assertEqual(len(set(prompts.values())),3)
        for v in values.values():
            self.assertEqual(candidate["binding"],T.candidate(v,S)["binding"])

    def test_bad_reconstruction(self):
        with self.assertRaises(ValueError):
            P.inputs("[]",S)
        with patch.object(P.H,"ranges",return_value=[["f0",1,1,"v = 8\n"]]):
            with self.assertRaisesRegex(ValueError,"representation mismatch"):
                P.inputs(ANSWER,S)

    def test_preassigned_order(self):
        state=T.load(P.PIN)
        self.assertEqual(len(P.inspect(state)),108)
        state["rows"][0]["order"].reverse()
        with self.assertRaises(AssertionError):
            P.inspect(state)

    def test_fallback(self):
        start=item(ANSWER)
        for reply,admitted,expected in [("[]",True,(1,1,1,0)),(ANSWER,True,(0,1,1,0)),
                                        ("bad",False,(0,0,1,1)),('[["f0",1,1,"v = 8"]]',True,(0,0,0,0))]:
            facts=B.facts(start,item(reply,start["candidate"],admitted))
            self.assertEqual(tuple(facts[k] for k in ("retain","same","stable","rejected")),expected)
        both=B.facts(item(ANSWER,admitted=False),item("bad",admitted=False))
        self.assertEqual((both["stable"],both["withheld"],both["net"]),(1,1,0))

    def test_paired_utility(self):
        sample=[dict(a=dict(score=x),b=dict(score=y)) for x,y in ((1,-1),(0,0),(-1,0),(1,1))]
        self.assertEqual(B.pair(sample,"a","b","score"),
                         dict(n=4,net=1,higher=1,same=2,lower=1,per100=25.0))


if __name__=="__main__":
    unittest.main()
