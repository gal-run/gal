"""Offline contract, separation and receipt tests. No model calls."""
from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import subprocess
import unittest

spec = importlib.util.spec_from_file_location("collect", Path(__file__).with_name("collect.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
B, T, H = C.B, C.T, C.H
S = dict(modules={"f0": ("app.py", ["v = 1\n", "w = 2\n", "x = 3\n"])},
         blocks={"f0": [[1, 2]]}, task="demo", base="base", issue="fix", context="1|v = 1\n2|w = 2\n")
ANSWER = '[["f0",1,1,"v = 3"]]'
GROUPS = dict(gate=([], ["gate_check"]), probe=(["probe_only"], ["reg"]), audit=(["withheld"], ["other"]))


def subject(rows):
    return T.candidate(T.canonical(rows), S)


def stdout(events):
    return subprocess.CompletedProcess([], 0, "\n".join(map(T.canonical, events)), "")


class TestContract(unittest.TestCase):
    def test_parse(self):
        cand = T.candidate(ANSWER, S)
        self.assertEqual(cand["patch"], {"app.py": "v = 3\nw = 2\nx = 3\n"})
        self.assertEqual(cand["binding"], T.candidate("[]", S, cand)["binding"])
        self.assertNotEqual(cand["binding"], T.candidate(ANSWER, S | dict(base="other"))["binding"])
        self.assertEqual(subject([])["code"], "empty")
        self.assertEqual(T.candidate("```json\n[]\n```", S)["code"], "json")
        self.assertEqual(T.candidate("[]" * 10000, S)["code"], "size")
        self.assertEqual(subject([["f0", 1, 1, "# why\nv = 1"]])["code"], "unchanged")

    def test_scope(self):
        for edit in [["f1", 1, 1, ""], ["f0", 2, 3, ""], ["f0", 2, 1, ""],
                     ["../tests", 1, 2, ""], ["f0", True, 1, ""], ["f0", 0, 2, ""]]:
            self.assertEqual(subject([edit])["code"], "scope")
        self.assertEqual(subject([["f0", 1, 2, ""], ["f0", 2, 2, ""]])["code"], "overlap")
        self.assertEqual(subject([["f0", 1, 1, "if ???"]])["code"], "syntax")
        self.assertEqual(subject([["f0", 1, 1, "a = '\0'"]])["code"], "encoding")
        self.assertEqual(subject([["f0", 2, 2, "pytest.skip()"]])["code"], "test_interference")

    def test_receipt(self):
        cand = T.candidate(ANSWER, S)
        g = GROUPS["gate"]
        good = dict(checks=T.digest(g), binding=cand["binding"], admitted=True, state="pass",
                    exit=0, feature=0, regression=1, outcomes=["passed"])
        self.assertTrue(T.allows(cand, g, good))
        for bad in (dict(binding=None), dict(checks="bad"), dict(exit=1), dict(admitted=False),
                    dict(feature=1), dict(outcomes=[]), dict(outcomes=["skipped"]), dict(state="incomplete")):
            self.assertFalse(T.allows(cand, g, good | bad))
        self.assertFalse(T.allows(cand, GROUPS["audit"], good))

    def test_feedback(self):
        a = dict(answer=ANSWER, feedback={k: dict(tests=[dict(test=n, result="passed") for n in f+p])
                                          for k, (f, p) in GROUPS.items()})
        a["feedback"]["probe"]["tests"][0]["detail"] = "withheld"
        for arm in T.ARMS:
            prompt = C.context(S, GROUPS, arm, copy.deepcopy(a))
            self.assertEqual("gate_check" in prompt, arm in ("gate", "probe"))
            self.assertEqual("probe_only" in prompt, arm == "probe")
            self.assertNotIn('"test":"withheld"', prompt)
            self.assertNotIn('"detail":"withheld"', prompt)
        a["feedback"]["gate"]["tests"][0]["test"] = "withheld"
        with self.assertRaises(ValueError):
            C.context(S, GROUPS, "gate", a)

    def test_client(self):
        msg = {"type":"item.completed", "item":{"type":"agent_message", "text":ANSWER}}
        end = {"type":"turn.completed", "usage":{"input_tokens":5, "output_tokens":12}}
        self.assertEqual(C.wire("codex", stdout([msg,end]))["answer"], ANSWER)
        tool = {"type":"item.started", "item":{"type":"command_execution"}}
        self.assertEqual(C.wire("codex", stdout([msg,tool,end]))["status"], "isolation")
        for agent in ("codex","claude"):
            reject = {"type":"rate_limit_event", "rate_limit_info":{"status":"rejected"}}
            self.assertEqual(C.wire(agent, stdout([reject]))["status"], "quota")
        init = dict(type="system", subtype="init", tools=[], mcp_servers=[], model=C.E.MODELS["claude"])
        finish = dict(type="result", result=ANSWER, usage=end["usage"])
        self.assertEqual(C.wire("claude", stdout([init,finish]))["status"], "ok")
        self.assertEqual(C.wire("claude", stdout([init | dict(tools=["Read"]),finish]))["status"], "isolation")

    def test_conversion(self):
        diff = ("diff --git a/app.py b/app.py\n--- a/app.py\n+++ b/app.py\n"
                "@@ -1,2 +1,2 @@\n-v = 1\n+v = 3\n w = 2\n")
        real = T.candidate(H.translate(diff,S),S)
        self.assertEqual(real["patch"], T.candidate(ANSWER,S)["patch"])
        for bad in (diff.replace("app.py","file.py"), diff.replace("-v = 1","-v = 8"),
                    diff.replace("+1,2","+2,2"), diff.replace(" w = 2"," w = 8"), diff + diff):
            with self.assertRaises(T.Reject):
                H.translate(bad,S)

    def test_frame(self):
        frozen = T.load(B.MANIFEST)
        counts = B.check(frozen)
        self.assertEqual(counts, T.load(T.DATA / "controls-20261214.json"))
        for phase in ("fit","select","transfer"):
            rows = B.sample(frozen,phase)
            plan = list(B.schedule(frozen,phase,"live"))
            self.assertEqual(len(plan),len(rows)*4)
            self.assertEqual({k for k,a in plan if a=="start"}, {x["task"] for x in rows})
            self.assertEqual(len(set(plan)),len(plan))
        for tag in H.SOURCES:
            with self.assertRaises(ValueError):
                list(B.schedule(frozen,"fit",tag))


if __name__ == "__main__":
    unittest.main()
