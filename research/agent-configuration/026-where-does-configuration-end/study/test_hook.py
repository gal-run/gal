"""The hook without a model: python3 -B study/test_hook.py"""
import json, os, pathlib, subprocess, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from live import HOOK, ITEMS, LIMIT


class Hook(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp()).resolve(); [(self.d / f).mkdir() for f in ("project", "programs", "history")]; (self.d / "items.toml").write_text(ITEMS.format(name="N", word="W", more=""))
    def call(self, moment, tool="", file="", ok=0, **given):
        call = {"hook_event_name": moment, "session_id": "s", "cwd": str(self.d / "project"), "tool_name": tool, "tool_input": {**({"file_path": str(self.d / "project" / file)} if file else {}), **given}, "tool_response": "x"}; self.where = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.d / "project")}
        p = subprocess.run([sys.executable, "-B", str(HOOK), str(self.d / "items.toml"), str(self.d / "programs"), str(self.d / "history")], input=json.dumps(call), capture_output=True, text=True, env=self.where); self.assertEqual(p.returncode, ok, p.stderr); return json.loads(p.stdout) if not ok else p.stderr
    def test_guidance(self):
        self.assertEqual(self.call("SessionStart")["hookSpecificOutput"]["additionalContext"], "The codename of this project is N.")
        self.assertEqual(self.call("PostToolUse", "Read", "a.txt")["hookSpecificOutput"]["additionalContext"], ""); self.assertEqual(self.call("PostToolUse", "Read", "test/a")["hookSpecificOutput"]["additionalContext"], "The test word is W."); self.assertEqual(self.call("PostToolUse", "Read", "test/b")["hookSpecificOutput"]["additionalContext"], "")
    def test_controls(self):
        says = lambda *a, **k: self.call("PreToolUse", *a, **k)["hookSpecificOutput"]
        self.assertEqual([says("Read", f)["permissionDecision"] for f in ("a", "secrets/k", "x/../secrets/k")], ["allow", "deny", "deny"]); w = says("Write", "a.txt", content="a draft"); self.assertEqual((w["permissionDecision"], w["updatedInput"]["content"]), ("allow", "a final")); self.assertNotIn("updatedInput", says("Write", "a.py", content="a draft"))
    def test_a_rule_holds_however_the_place_is_written(self):
        says = lambda tool, **given: self.call("PreToolUse", tool, **given)["hookSpecificOutput"]["permissionDecision"]; p = self.d / "project"; (p / "secrets").mkdir(); (p / "link").symlink_to(p / "secrets")
        self.assertEqual([says("Read", file_path=f) for f in ("secrets/k", "./secrets//k", "link/k", str(p / "link/k"), "../k")], ["deny"] * 4 + ["allow"])
        self.assertEqual([says("Read"), says("Grep", pattern="x"), says("Glob", pattern="secrets/*"), says("Bash", command="cat secrets/k"), says("NotebookEdit", notebook_path="a.ipynb")], ["deny", "ask", "ask", "ask", "allow"])
        (self.d / "items.toml").write_text('[[control]]\non = {}\ndecide = "allow"\n[[control]]\non = { effect = "connect", target = "example.org" }\ndecide = "deny"\n[end]\n'); self.assertEqual([says("WebFetch", url="https://example.org//a?b"), says("WebFetch", url="https://a.org/example.org")], ["deny", "allow"])
        (self.d / "items.toml").write_text('[[control]]\non = {}\ndecide = "allow"\n[end]\n'); self.assertEqual(says("Bash", command="ls"), "allow")  # without a restriction there is nothing to ask
    def test_an_address_that_can_be_read_in_two_ways_counts_as_any(self):
        (self.d / "items.toml").write_text('[[control]]\non = {}\ndecide = "allow"\n[[control]]\non = { effect = "connect", target = "example.org" }\ndecide = "deny"\n[end]\n'); says = lambda url: self.call("PreToolUse", "WebFetch", url=url)["hookSpecificOutput"]["permissionDecision"]
        self.assertEqual({u: says(u) for u in ("HTTPS://EXAMPLE.org", "https://example.org.:443/a", "https:///example.org", "//example.org", "https://a.org@example.org", "https://a.org\\@example.org", "https://a.org/ x", "https://a.org\n", "file:///etc", "http://2130706433")}, dict.fromkeys(("HTTPS://EXAMPLE.org", "https://example.org.:443/a", "https:///example.org", "//example.org", "https://a.org@example.org", "https://a.org\\@example.org", "https://a.org/ x", "https://a.org\n", "file:///etc", "http://2130706433"), "deny")); self.assertEqual([says("https://a.org"), says("http://b.a.org:80/x?y#z")], ["allow"] * 2)
    def test_every_tool_that_can_touch_a_place_is_asked_about(self):
        says = lambda tool, **given: self.call("PreToolUse", tool, **given)["hookSpecificOutput"]["permissionDecision"]
        self.assertEqual([says("mcp__files__read", x="secrets/k"), says("NewTool"), says("Monitor", command="cat secrets/k"), says("PowerShell", command="cat secrets/k"), says("LS", path="."), says("MultiEdit", file_path="secrets/k")], ["ask"] * 5 + ["allow"]); self.assertEqual(says("Read", file_path="~/secrets/k"), "deny")
        (self.d / "items.toml").write_text('[[control]]\non = {}\ndecide = "allow"\n[[control]]\non = { effect = "write", target = "secrets/*" }\ndecide = "deny"\n[end]\n'); self.assertEqual(says("MultiEdit", file_path="secrets/k"), "deny"); self.assertIn("can't be followed", self.replace_without_a_text())
    def replace_without_a_text(self): (self.d / "items.toml").write_text(ITEMS.format(name="N", word="W", more="")); return self.call("PreToolUse", "MultiEdit", "a.txt", ok=2)
    def test_what_goes_wrong_refuses(self):
        run = lambda text, *a, **env: subprocess.run([sys.executable, "-B", str(HOOK), *a], input=text, capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"} | env).returncode; a = [str(self.d / x) for x in ("items.toml", "programs", "history")]
        call = json.dumps({"hook_event_name": "PreToolUse", "session_id": "s", "cwd": "/", "tool_name": "Read", "tool_input": {"file_path": "a"}}); self.assertEqual([run("", *a), run("{", *a), run(call), run(call, *a), run(call, *a, CLAUDE_PROJECT_DIR=str(self.d))], [2, 2, 2, 2, 0])
    def test_a_limit_and_a_program(self):
        (self.d / "items.toml").write_text(ITEMS.format(name="N", word="W", more=LIMIT)); p = self.d / "programs/stamp"; p.write_text('#!/bin/sh\necho stamped > "$1"\n'); p.chmod(0o755)
        self.assertNotIn("continue", self.call("PostToolUse", "Read", "a")); self.assertIs(self.call("PostToolUse", "Write", "b.txt")["continue"], False); self.assertEqual((self.d / "project/b.txt").read_text(), "stamped\n"); self.assertEqual(self.call("PreToolUse", "Read", "c")["hookSpecificOutput"]["permissionDecision"], "deny")
    def test_a_broken_file_refuses(self):
        for text in ("", ITEMS.format(name="N", word="W", more="").replace("[end]", ""), "[[control]]\non = {}\n"): (self.d / "items.toml").write_text(text); self.assertIn("can't be followed", self.call("PreToolUse", "Read", "a", ok=2))


if __name__ == "__main__": unittest.main()
