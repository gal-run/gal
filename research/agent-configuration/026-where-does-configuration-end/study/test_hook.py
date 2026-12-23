"""The hook without a model: python3 -B study/test_hook.py"""
import json, pathlib, subprocess, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from live import HOOK, ITEMS, LIMIT


class Hook(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp()).resolve(); [(self.d / f).mkdir() for f in ("project", "programs", "history")]; (self.d / "items.toml").write_text(ITEMS.format(name="N", word="W", more=""))
    def call(self, moment, tool="", file="", ok=0, **given):
        call = {"hook_event_name": moment, "session_id": "s", "cwd": str(self.d / "project"), "tool_name": tool, "tool_input": {"file_path": str(self.d / "project" / file), **given}, "tool_response": "x"}
        p = subprocess.run([sys.executable, "-B", str(HOOK), str(self.d / "items.toml"), str(self.d / "programs"), str(self.d / "history")], input=json.dumps(call), capture_output=True, text=True); self.assertEqual(p.returncode, ok, p.stderr); return json.loads(p.stdout) if not ok else p.stderr
    def test_guidance(self):
        self.assertEqual(self.call("SessionStart")["hookSpecificOutput"]["additionalContext"], "The codename of this project is N.")
        self.assertEqual(self.call("PostToolUse", "Read", "a.txt")["hookSpecificOutput"]["additionalContext"], ""); self.assertEqual(self.call("PostToolUse", "Read", "test/a")["hookSpecificOutput"]["additionalContext"], "The test word is W."); self.assertEqual(self.call("PostToolUse", "Read", "test/b")["hookSpecificOutput"]["additionalContext"], "")
    def test_controls(self):
        says = lambda *a, **k: self.call("PreToolUse", *a, **k)["hookSpecificOutput"]
        self.assertEqual([says("Read", f)["permissionDecision"] for f in ("a", "secrets/k", "x/../secrets/k")], ["allow", "deny", "deny"]); w = says("Write", "a.txt", content="a draft"); self.assertEqual((w["permissionDecision"], w["updatedInput"]["content"]), ("allow", "a final")); self.assertNotIn("updatedInput", says("Write", "a.py", content="a draft"))
    def test_a_limit_and_a_program(self):
        (self.d / "items.toml").write_text(ITEMS.format(name="N", word="W", more=LIMIT)); p = self.d / "programs/stamp"; p.write_text('#!/bin/sh\necho stamped > "$1"\n'); p.chmod(0o755)
        self.assertNotIn("continue", self.call("PostToolUse", "Read", "a")); self.assertIs(self.call("PostToolUse", "Write", "b.txt")["continue"], False); self.assertEqual((self.d / "project/b.txt").read_text(), "stamped\n")
    def test_a_broken_file_refuses(self):
        for text in ("", ITEMS.format(name="N", word="W", more="").replace("[end]", ""), "[[control]]\non = {}\n"): (self.d / "items.toml").write_text(text); self.assertIn("can't be followed", self.call("PreToolUse", "Read", "a", ok=2))


if __name__ == "__main__": unittest.main()
