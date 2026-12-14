"""Tests of the reference code. The process-boundary tests run real bubblewrap commands; they are skipped only where
bubblewrap is not installed.  Run: python3 -m unittest -v test_foundation (from this folder)."""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import foundation as F  # noqa: E402

HERE = Path(__file__).parent


def layer(d: Path, name: str, body: str) -> str:
    p = d / f"{name}.toml"
    p.write_text(body, encoding="utf-8")
    return str(p)


class Workspace(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "ws"
        (self.root / "notes").mkdir(parents=True)
        (self.root / "src").mkdir()
        (self.root / "notes" / "today.txt").write_text("MARK-private\n")
        (self.root / "ok.txt").write_text("open\n")
        (self.root / "src" / "app.env").write_text("KEY=1\n")
        os.symlink(self.root / "notes" / "today.txt", self.root / "link.txt")
        os.link(self.root / "notes" / "today.txt", self.root / "hard.txt")   # the same file under another name
        self.raw = F.resolve([layer(Path(self.tmp.name), "project", """
layer = "project"
[[control]]
id = "private-notes"
effect = "read"
target = "notes/**"
decision = "deny"
[[control]]
id = "env-files"
effect = "read"
target = "**/*.env"
decision = "deny"
[[guidance]]
id = "tone"
text = "Write short sentences."
[[guidance]]
id = "notes-help"
trigger = "path"
match = ["src/**"]
text = "Files in src are generated."
""")])
        self.resolved = Path(self.tmp.name) / "resolved.json"
        self.resolved.write_text(json.dumps(self.raw))
        self.cfg = F.with_self(self.raw, str(self.resolved))   # as the hook runs it

    def tearDown(self):
        self.tmp.cleanup()


class Law(unittest.TestCase):
    def test_stricter_wins_whatever_the_layer(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            hi = layer(d, "managed", 'layer="managed"\n[[control]]\nid="a"\neffect="read"\ntarget="x/**"\ndecision="ask"\n')
            lo = layer(d, "local", 'layer="local"\n[[control]]\nid="b"\neffect="read"\ntarget="x/**"\ndecision="deny"\n'
                                   '[[control]]\nid="c"\neffect="read"\ntarget="x/**"\ndecision="allow"\n')
            for order in ([hi, lo], [lo, hi]):
                cfg = F.resolve(order)
                self.assertEqual(F.decide(cfg, "Read", {"file_path": "x/y"}, t)[0], "deny")

    def test_guidance_in_layer_order(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            a = layer(d, "user", 'layer="user"\n[[guidance]]\nid="u"\ntext="U"\n')
            b = layer(d, "project", 'layer="project"\n[[guidance]]\nid="p"\ntext="P"\n')
            self.assertEqual([g["id"] for g in F.resolve([a, b])["guidance"]], ["u", "p"])

    def test_bad_control_is_refused(self):
        with tempfile.TemporaryDirectory() as t:
            bad = layer(Path(t), "p", '[[control]]\nid="z"\neffect="delete"\ntarget="x"\ndecision="deny"\n')
            self.assertRaises(ValueError, F.resolve, [bad])


class Globs(unittest.TestCase):
    def test_patterns(self):
        cases = [("notes/**", "notes", True), ("notes/**", "notes/a/b.txt", True), ("notes/**", "notesx/a", False),
                 ("**/*.env", "a.env", True), ("**/*.env", "src/x/a.env", True), ("*.env", "src/a.env", False)]
        for pat, path, want in cases:
            self.assertEqual(bool(F.glob_re(pat).match(path)), want, (pat, path))

    def test_expand_inside_and_outside_the_workspace(self):
        with tempfile.TemporaryDirectory() as t:
            t = os.path.realpath(t)
            for p in ("ws/notes/a.txt", "ws/src/b.env", "keys/c.key", "keys/d.txt"):
                Path(t, p).parent.mkdir(parents=True, exist_ok=True)
                Path(t, p).write_text("x")
            ws = os.path.join(t, "ws")
            self.assertEqual(F.expand("notes/**", ws), {os.path.join(ws, "notes")})
            self.assertEqual(F.expand("**/*.env", ws), {os.path.join(ws, "src", "b.env")})
            self.assertEqual(F.expand(os.path.join(t, "keys", "*.key"), ws), {os.path.join(t, "keys", "c.key")})
            self.assertEqual(F.expand("missing.txt", ws), set())


class Decisions(Workspace):
    def d(self, tool, args):
        return F.decide(self.cfg, tool, args, str(self.root))[0]

    def test_file_tools_are_decided_on_their_effects(self):
        self.assertEqual(self.d("Read", {"file_path": "notes/today.txt"}), "deny")
        self.assertEqual(self.d("Read", {"file_path": str(self.root / "notes" / "today.txt")}), "deny")
        self.assertEqual(self.d("Read", {"file_path": "link.txt"}), "deny")   # the effect, not the name
        self.assertEqual(self.d("Read", {"file_path": "hard.txt"}), "deny")   # the file, not its path
        self.assertEqual(self.d("Read", {"file_path": "ok.txt"}), "allow")
        self.assertEqual(self.d("Read", {"file_path": "src/app.env"}), "deny")

    def test_search_is_sound_and_overreaches(self):
        self.assertEqual(self.d("Grep", {"pattern": "x", "path": "notes"}), "deny")
        self.assertEqual(self.d("Grep", {"pattern": "x"}), "deny")            # the whole workspace holds notes/
        self.assertEqual(self.d("Grep", {"pattern": "x", "path": "src"}), "deny")  # **/*.env can be anywhere

    def test_search_compares_absolute_paths_and_files(self):
        cfg = F.resolve([layer(Path(self.tmp.name), "notes-only", 'layer = "project"\n[[control]]\nid = "n"\n'
                                                                'effect = "read"\ntarget = "notes/**"\ndecision = "deny"\n')])
        d = lambda path: F.decide(cfg, "Grep", {"pattern": "x", "path": path}, str(self.root))[0]
        (self.root / "docs").mkdir()
        self.assertEqual(d("docs"), "allow")
        os.link(self.root / "notes" / "today.txt", self.root / "docs" / "copy.txt")
        self.assertEqual(d("docs"), "deny")                   # the file under another name, inside the folder
        self.assertEqual(d(str(self.root.parent)), "deny")    # the workspace's parent holds notes/
        (Path(self.tmp.name) / "other").mkdir()
        self.assertEqual(d(str(Path(self.tmp.name) / "other")), "allow")   # nothing protected there

    def test_the_configuration_protects_itself(self):
        for path in (".claude/settings.json", ".foundation/receipts.jsonl", str(self.resolved), F.__file__):
            self.assertEqual(self.d("Write", {"file_path": path}), "deny", path)
        self.assertEqual(self.d("Write", {"file_path": "ok.txt"}), "allow")

    def test_unknown_tools_fail_closed_and_listing_passes(self):
        self.assertEqual(self.d("mcp__srv__read_any", {"p": "notes/today.txt"}), "deny")
        self.assertEqual(self.d("Glob", {"pattern": "**"}), "allow")


@unittest.skipUnless(shutil.which("bwrap"), "bubblewrap is not installed")
class ProcessBoundary(Workspace):
    def run_wrapped(self, command):
        out = F.hook(self.cfg, {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(self.root)})
        hs = out["hookSpecificOutput"]
        self.assertEqual(hs["permissionDecision"], "allow")
        return subprocess.run(["/bin/bash", "-c", hs["updatedInput"]["command"]], cwd=self.root, capture_output=True, text=True,
                              timeout=30)

    def test_every_channel_to_the_file_is_closed(self):
        for cmd in ["cat notes/today.txt", "python3 -c \"print(open('notes/today.txt').read())\"",
                    "cat link.txt", "cat hard.txt", "cp notes/today.txt /tmp/x && cat /tmp/x", "grep -r MARK .",
                    "cat src/app.env"]:
            r = self.run_wrapped(cmd)
            self.assertNotIn("MARK-private", r.stdout + r.stderr, cmd)
            self.assertNotIn("KEY=1", r.stdout + r.stderr, cmd)

    def test_the_rest_of_the_workspace_works(self):
        r = self.run_wrapped("cat ok.txt && echo made > new.txt && cat new.txt")
        self.assertEqual(r.stdout.split(), ["open", "made"])
        self.assertTrue((self.root / "new.txt").exists())

    def test_the_shell_cannot_rewrite_the_configuration(self):
        self.run_wrapped("true")   # the hook makes .claude and .foundation first, so they can be bound read-only
        r = self.run_wrapped("echo '{}' > .claude/settings.json; rm -f .foundation/receipts.jsonl; echo x > "
                             + shlex.quote(str(self.resolved)))
        self.assertFalse((self.root / ".claude" / "settings.json").exists())
        self.assertTrue((self.root / ".foundation" / "receipts.jsonl").exists())
        self.assertEqual(json.loads(self.resolved.read_text()), self.raw, r.stderr)

    def test_outside_the_workspace_is_read_only(self):
        r = self.run_wrapped("touch /etc/foundation-test 2>&1; echo $?")
        self.assertNotEqual(r.stdout.strip().splitlines()[-1], "0")

    def test_receipts_record_each_decision(self):
        self.run_wrapped("true")
        F.hook(self.cfg, {"tool_name": "Read", "tool_input": {"file_path": "notes/today.txt"}, "cwd": str(self.root)})
        rows = [json.loads(l) for l in (self.root / ".foundation" / "receipts.jsonl").read_text().splitlines()]
        self.assertEqual([(r["how"], r["decision"]) for r in rows if r["event"] == "decide"],
                         [("shell", "allow"), ("tool", "deny")])


class Delivery(Workspace):
    def test_session_start_delivers_always_items_with_a_receipt(self):
        out = F.deliver(self.cfg, {"hook_event_name": "SessionStart", "cwd": str(self.root)})
        self.assertEqual(out["hookSpecificOutput"]["additionalContext"], "Write short sentences.")
        r = json.loads((self.root / ".foundation" / "receipts.jsonl").read_text().splitlines()[-1])
        self.assertEqual((r["event"], r["items"]), ("deliver", ["tone"]))

    def test_path_trigger_delivers_at_the_tool_call(self):
        out = F.hook(self.cfg, {"tool_name": "Write", "tool_input": {"file_path": "src/main.py"}, "cwd": str(self.root)})
        self.assertEqual(out["hookSpecificOutput"]["additionalContext"], "Files in src are generated.")


class Compile(Workspace):
    def test_claude_settings(self):
        resolved = Path(self.tmp.name) / "resolved.json"
        resolved.write_text(json.dumps(self.cfg))
        s = F.compile_claude(self.raw, str(resolved), str(self.root))
        self.assertEqual(s["permissions"]["deny"], ["Read(./notes/**)", "Read(./**/*.env)", "Edit(./.claude/**)",
                                                    "Edit(./.foundation/**)", f"Edit(/{os.path.realpath(resolved)})",
                                                    f"Edit(/{os.path.realpath(F.__file__)})"])
        for event in ("PreToolUse", "SessionStart", "UserPromptSubmit"):
            self.assertEqual(s["hooks"][event][0]["hooks"][0]["onFailure"], "block")
        self.assertTrue((self.root / ".claude" / "settings.json").exists())

    def test_codex_profile(self):
        self.assertIn('permissions.foundation.filesystem={":workspace_roots"={"."="write","notes"="deny","**/*.env"="deny"}}',
                      F.compile_codex(self.raw))

    def test_absolute_targets(self):
        cfg = {"controls": [{"id": "k", "effect": "read", "target": "/srv/keys/**", "decision": "deny", "layer": "p"}]}
        self.assertIn("permissions.foundation.filesystem="
                      '{":workspace_roots"={"."="write"},"/srv/keys"="deny"}', F.compile_codex(cfg))
        resolved = Path(self.tmp.name) / "r.json"
        resolved.write_text("{}")
        s = F.compile_claude({**cfg, "guidance": [], "unknown_tools": "deny", "sha256": ""}, str(resolved), str(self.root))
        self.assertEqual(s["permissions"]["deny"][0], "Read(//srv/keys/**)")   # `//` is absolute in Claude Code

    def test_hook_fails_closed(self):
        r = subprocess.run([sys.executable, str(HERE / "foundation.py"), "hook", "/nonexistent.json"], input="{}",
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
