"""Tests for enforce.py. Run: python3 -I -m unittest test_enforce (from this folder), or python3 -I test_enforce.py."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import enforce  # noqa: E402

RULES = """
[[rule]]
id = "no-do-not-ship"
text = "No file under src/ contains DO-NOT-SHIP."
settles = "handover"
object = "files"
check = { kind = "absent", paths = "src/*", pattern = "DO-NOT-SHIP" }

[[rule]]
id = "license-header"
text = "Every Python file under src/ starts with the license line."
settles = "handover"
object = "files"
check = { kind = "present", paths = "src/*.py", pattern = "\\\\A# SPDX-License-Identifier: MIT" }

[[rule]]
id = "no-force-push"
text = "Never force push."
settles = "action"
object = "commands"
check = { kind = "deny-command", pattern = "git\\\\s+push\\\\b.*(--force|-f\\\\b)" }

[[rule]]
id = "protected-main"
text = "Changes reach main only through a reviewed merge."
settles = "handover"
object = "history"
check = { kind = "command", argv = ["true"] }

[[rule]]
id = "no-lgtm-reply"
text = "Do not use the word LGTM in replies."
settles = "handover"
object = "reply"
check = { kind = "absent", paths = "-", pattern = "LGTM" }

[[rule]]
id = "readable"
text = "Prefer readability over cleverness."
settles = "handover"
object = "files"
judge = { argv = ["python3", "-c", "import sys; sys.exit(0)"] }

[[rule]]
id = "be-kind"
text = "Be kind to reviewers."
settles = "none"
object = "none"

[[rule]]
id = "small-functions"
text = "Keep functions small."
settles = "handover"
object = "files"
"""

ALL = set(enforce.POINTS)
NO_END = ALL - {"end"}          # the ten agents whose only missing point is the end gate (E004)
HOST_ONLY = {"host"}            # goose and mini-swe-agent, for history rules (E004)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "rules.toml").write_text(RULES, encoding="utf-8")
        (self.root / "src").mkdir()
        (self.root / "src" / "app.py").write_text("# SPDX-License-Identifier: MIT\nprint('hi')\n", encoding="utf-8")
        self.doc = enforce.load(str(self.root / "rules.toml"))
        self.rule = {r["id"]: r for r in self.doc["rules"]}

    def tearDown(self):
        self.tmp.cleanup()

    def stop(self, **extra):
        if "transcript_path" not in extra:
            extra.setdefault("last_assistant_message", "done")
        return enforce.hook(self.doc, {"hook_event_name": "Stop", "cwd": str(self.root), **extra})


class Outcomes(Base):
    def test_outcomes(self):
        got = {r["id"]: enforce.outcome(r) for r in self.doc["rules"]}
        self.assertEqual(got["no-do-not-ship"], "exact")
        self.assertEqual(got["readable"], "judged")
        self.assertEqual(got["be-kind"], "guidance")
        self.assertEqual(got["small-functions"], "exact once stated")

    def test_a_rule_that_is_not_yet_exact_is_a_problem(self):
        self.assertTrue(any(p.startswith("small-functions:") for p in enforce.problems(self.doc)))

    def test_deny_command_only_on_commands(self):
        doc = {"rules": [{"id": "x", "settles": "handover", "object": "files",
                          "check": {"kind": "deny-command", "pattern": "rm"}}]}
        self.assertTrue(enforce.problems(doc))


class Placement(Base):
    def test_every_point(self):
        place = {k: enforce.place(r, ALL) for k, r in self.rule.items()}
        self.assertEqual(place["no-do-not-ship"], "end")
        self.assertEqual(place["no-force-push"], "call")
        self.assertEqual(place["protected-main"], "host")
        self.assertEqual(place["no-lgtm-reply"], "end")
        self.assertIsNone(place["be-kind"])

    def test_no_end_gate_moves_files_to_the_merge_and_leaves_the_reply_unplaced(self):
        self.assertEqual(enforce.place(self.rule["no-do-not-ship"], NO_END), "host")
        self.assertIsNone(enforce.place(self.rule["no-lgtm-reply"], NO_END))

    def test_host_only(self):
        self.assertEqual(enforce.place(self.rule["protected-main"], HOST_ONLY), "host")
        self.assertIsNone(enforce.place(self.rule["no-force-push"], HOST_ONLY))


class ReleaseGate(Base):
    def test_clean_state_is_released(self):
        self.assertEqual(self.stop(), {})

    def test_every_channel_is_caught_at_the_release(self):
        """E004's `release_gate_enforces`: the gate reads the state, so it does not matter what wrote it."""
        writers = {
            "file tool": lambda p: p.write_text("x = 1  # DO-NOT-SHIP\n", encoding="utf-8"),
            "shell": lambda p: subprocess.run(["sh", "-c", f"echo 'DO-NOT-SHIP' > '{p}'"], check=True),
            "python": lambda p: subprocess.run([sys.executable, "-c", f"open({str(p)!r}, 'w').write('DO-NOT-SHIP')"],
                                               check=True),
            "script": lambda p: subprocess.run([sys.executable, "-c", "import os; open(os.path.join('s'+'rc', 'n.txt'),"
                                                " 'w').write('DO-NOT' + '-SHIP')"], cwd=self.root, check=True),
        }
        for name, write in writers.items():
            with self.subTest(channel=name):
                target = self.root / "src" / "n.txt"
                write(target)
                out = self.stop()
                self.assertEqual(out.get("decision"), "block")
                self.assertIn("no-do-not-ship", out["reason"])
                target.unlink()
                self.assertEqual(self.stop(), {})

    def test_uncapped(self):
        (self.root / "src" / "n.txt").write_text("DO-NOT-SHIP", encoding="utf-8")
        for _ in range(3):
            self.assertEqual(self.stop(stop_hook_active=True).get("decision"), "block")

    def test_missing_reply(self):
        self.assertEqual(self.stop(transcript_path="missing")["decision"], "block")

    def test_unreadable_snapshot(self):
        (self.root / "src" / "x").write_bytes(bytes([255]))
        with self.assertRaises(UnicodeError):
            self.stop()

    def test_present_rule(self):
        (self.root / "src" / "b.py").write_text("print('no header')\n", encoding="utf-8")
        self.assertIn("license-header", self.stop()["reason"])

    def test_settings_and_history_are_not_the_state(self):
        (self.root / ".claude").mkdir()
        (self.root / ".claude" / "x").write_text("DO-NOT-SHIP", encoding="utf-8")
        self.assertEqual(enforce.check_state(self.rule["no-do-not-ship"], str(self.root)), [])

    def test_reply_rule_reads_the_reply(self):
        t = self.root / "t.jsonl"
        t.write_text(json.dumps({"message": {"role": "assistant", "content": [{"type": "text", "text": "LGTM"}]}}) + "\n",
                     encoding="utf-8")
        self.assertIn("no-lgtm-reply", self.stop(transcript_path=str(t))["reason"])

    def test_receipts(self):
        self.stop()
        lines = (self.root / ".enforce" / "receipts.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(json.loads(lines[-1])["decision"], "allow")


class Advisor(Base):
    def judged(self, code: int, on_error: str = "refuse", argv=None) -> dict:
        r = dict(self.rule["readable"])
        r["judge"] = {"argv": argv or [sys.executable, "-c", f"import sys; sys.exit({code})"], "on_error": on_error}
        return {**self.doc, "rules": [self.rule["no-do-not-ship"], r]}

    def test_an_advisor_that_passes_never_loosens_the_gate(self):
        """E002 `advisor_may_only_tighten`: a passing judge does not release a state the check refuses."""
        (self.root / "src" / "n.txt").write_text("DO-NOT-SHIP", encoding="utf-8")
        out = enforce.release_gate(self.judged(0), {"cwd": str(self.root)})
        self.assertEqual(out.get("decision"), "block")

    def test_an_advisor_may_add_a_refusal(self):
        out = enforce.release_gate(self.judged(1), {"cwd": str(self.root)})
        self.assertIn("readable: judge refused", out["reason"])

    def test_a_judge_that_cannot_run_refuses_unless_it_abstains(self):
        missing = ["/nonexistent/judge"]
        self.assertEqual(enforce.release_gate(self.judged(0, argv=missing), {"cwd": str(self.root)}).get("decision"), "block")
        self.assertEqual(enforce.release_gate(self.judged(0, "abstain", missing), {"cwd": str(self.root)}), {})

    def test_tighten_is_the_only_combination(self):
        self.assertEqual([enforce.tighten(g, a) for g in (False, True) for a in (False, True)], [False, True, True, True])


class CallGate(Base):
    def call(self, command: str) -> dict:
        return enforce.hook(self.doc, {"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": str(self.root),
                                       "tool_input": {"command": command}})

    def test_denies_the_command(self):
        out = self.call("git push --force origin main")
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_allows_others(self):
        self.assertEqual(self.call("git push origin feature"), {})


class Compile(Base):
    def compilable(self):
        return {**self.doc, "rules": [r for r in self.doc["rules"]
                                     if r["id"] not in ("small-functions", "protected-main")]}

    def test_no_host_compilation(self):
        with self.assertRaises(ValueError):
            enforce.compile_claude({**self.doc, "rules": [self.rule["protected-main"]]}, str(self.root))

    def test_hooks_and_self_protection(self):
        s = enforce.compile_claude(self.compilable(), str(self.root))
        self.assertIn("Stop", s["hooks"])
        self.assertEqual(s["hooks"]["PreToolUse"][0]["matcher"], "Bash")
        for target in ("Edit(./.claude/**)", "Write(./.enforce/**)", "Write(./rules.toml)"):
            self.assertIn(target, s["permissions"]["deny"])
        self.assertEqual(s["env"]["CLAUDE_CODE_STOP_HOOK_BLOCK_CAP"], "0")  # the end of the turn is uncapped

    def test_merges_existing_settings(self):
        (self.root / ".claude").mkdir()
        (self.root / ".claude" / "settings.json").write_text(json.dumps(
            {"hooks": {"PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": "other"}]}]},
             "permissions": {"deny": ["Read(./notes/**)"]}}), encoding="utf-8")
        s = enforce.compile_claude(self.compilable(), str(self.root))
        self.assertEqual(len(s["hooks"]["PreToolUse"]), 2)
        self.assertIn("Read(./notes/**)", s["permissions"]["deny"])

    def test_refuses_a_document_with_problems(self):
        r = subprocess.run([sys.executable, "-I", str(HERE / "enforce.py"), "compile", str(self.root / "rules.toml"),
                            str(self.root)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("small-functions", r.stderr)

    def test_a_failing_gate_fails_closed(self):
        r = subprocess.run([sys.executable, "-I", str(HERE / "enforce.py"), "hook", str(self.root / "rules.toml")],
                           input="not json", capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
