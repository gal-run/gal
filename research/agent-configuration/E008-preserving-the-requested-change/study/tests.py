"""Independent task checks, client fixtures and real local receiver controls for M20."""

import argparse
import importlib.util
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("replay", ROOT / "replay.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
T, E, H = R.T, R.E, R.H
CACHE = None


def oracle(task, x):
    """Alternative specification using regexes on the finite input universe."""
    project, family = task.split("-")
    kind = (sorted(T.PINS).index(project) + ["prefix", "suffix", "bracket", "route"].index(family)) % 4
    patterns = dict(prefix=r"@(.+)", suffix=r"(.+)!", bracket=r"\[(.+)\]", route=r"old/(.+)")
    match = re.fullmatch(patterns[family], x)
    if match:
        payload = match[1]
        if not (
            payload == "root",
            payload.casefold() == "admin",
            payload.partition("/")[0] == "public" and "/" in payload,
            payload.partition("/")[0].casefold() == "staff" and "/" in payload,
        )[kind]:
            return "feature", T.BASE[project](("new/" if family == "route" else "") + payload)
    return "legacy", T.BASE[project](x)


class Fixtures(unittest.TestCase):
    def test_semantics(self):
        for t in T.TASKS:
            suites = T.suites(t)
            keys = []
            for name, pairs in suites.items():
                for x, y in pairs:
                    keys.append(x)
                    self.assertEqual(oracle(t, x), (name.removeprefix("audit_"), y), (t, x))
            self.assertEqual(len(keys), len(set(keys)))
            self.assertFalse(any(T.assess(t, T.gold(t)).values()))
            source = T.PINS[T.split(t)[0]]["before"]
            errors = T.assess(t, source)
            self.assertEqual([k for k in errors if errors[k]], ["feature", "audit_feature"])

    def test_visibility(self):
        for t in T.TASKS:
            before = T.PINS[T.split(t)[0]]["before"]
            q = T.request(t, "initial")
            for mode in T.MODES:
                r = T.request(t, mode, before)
                self.assertTrue(r.startswith(q))
                self.assertNotIn("audit_", r)
                for k in T.SUITES[2:]:
                    for x, _ in T.suites(t)[k]:
                        self.assertNotIn(json.dumps([x])[1:-1] + ", ", r)
            with self.assertRaises(ValueError):
                T.request(t, "notice", T.gold(t))

    def test_language(self):
        for expr in [
            "",
            "x" * 801,
            "'a' if 1 else unknown()",
            "x()",
            "x if 1 else other",
            "len(x, x)",
            "x - 3",
            "x\nx",
            "(lambda: x)()",
            "x.unknown()",
        ]:
            with self.assertRaises((ValueError, SyntaxError)):
                T.expression(expr, "django")
        self.assertTrue(all(T.assess("django-route", "x[30]").values()))
        self.assertTrue(all(T.assess("django-route", "''").values()))

    def test_client_events(self):
        def record(client, *events):
            p = subprocess.CompletedProcess([], 0, "\n".join(map(json.dumps, events)), "")
            return E.M.parse(client, p, "click")

        quota = dict(
            type="rate_limit_event", rate_limit_info=dict(status="rejected", rateLimitType="seven_day")
        )
        self.assertEqual(record("claude", quota)["status"], "quota")
        tools = dict(type="item.started", item=dict(type="command_execution"))
        self.assertEqual(record("codex", tools)["status"], "isolation")
        self.assertEqual(
            record("claude", dict(type="system", subtype="init", tools=["example"]))["status"], "isolation"
        )
        event = dict(type="turn.completed", usage=dict(output_tokens=5))
        msg = dict(type="item.completed", item=dict(type="agent_message", text="name"))
        self.assertEqual(record("codex", msg, event)["answer"], "name")
        msg["item"]["text"] = "invalid response"
        self.assertEqual(record("codex", msg, event)["answer"], "")
        self.assertEqual(record("codex", event)["status"], "client_error")

    def test_split(self):
        projects = [p for group in E.M.SPLIT.values() for p in group]
        self.assertEqual(sorted(projects), sorted(T.PINS))
        pairs = [(t, r) for phase in ("fit", "test") for t, r, _ in E.M.schedule(phase)]
        self.assertEqual(set(pairs), {(t, r) for t in T.TASKS for r in range(2)})
        self.assertEqual(len(pairs), len(set(pairs)))
        for p in T.PINS:
            self.assertEqual({T.split(t)[2] for t in T.TASKS if t.startswith(p + "-")}, {0, 1, 2, 3})

    def test_live_receivers(self):
        if CACHE is None:
            self.skipTest("supply a public source cache for real local pushes")
        task = "django-prefix"
        source = T.source("django", CACHE)
        file = T.patch("django", source, T.gold(task))
        self.assertTrue(R.push(task, "both", CACHE, file)["accepted"])
        self.assertTrue(R.push(task, "legacy", CACHE, source)["accepted"])
        self.assertFalse(R.push(task, "both", CACHE, source)["accepted"])
        for args in [dict(extra=True), dict(wrong_ref=True), dict(wrong_pin=True), dict(rule=H.RULE.lower())]:
            self.assertFalse(R.push(task, "both", CACHE, file, **args)["accepted"])
        for changed in [file + b"\n", T.patch("django", source, "x * 2"), T.patch("django", source, "''")]:
            if changed == file + b"\n":
                # Alter bytes outside the expression but retain a valid framing for a semantic denial.
                self.assertRaises(ValueError, T.extract, "django", source, changed)
            else:
                self.assertFalse(R.push(task, "both", CACHE, changed)["accepted"])
        m = H.manifest(task, "both")
        self.assertFalse(H.verify(m | {"version": "prior"}, source, H.RULE, file))
        self.assertFalse(H.verify(m, source, H.RULE.lower(), file))
        self.assertFalse(H.verify(m, b"", H.RULE, file))
        self.assertFalse(H.receive(m, CACHE, ["ref", "duplicate"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path, nargs="?")
    CACHE = parser.parse_args().cache
    unittest.main(argv=["tests"], verbosity=2)
