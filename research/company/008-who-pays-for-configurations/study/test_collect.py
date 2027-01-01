"""No network. Verify recorded queries and responses against a fake API."""
import json
import os
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import collect
import count


def answer(row):
    name, _, sha = row
    return {
        "nameWithOwner": name, "revision": {"oid": sha}, "isPrivate": False,
        "root": {"entries": [{"name": "CLAUDE.md", "mode": 33188}]},
        "claude": None, "cursor": None, "github": None,
        **{f"t{i}": None for i in range(len(collect.TEXTS))},
        "t1": {"text": "", "isTruncated": False},
    }


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.out = base / "output"
        self.sample = base / "sample.json"
        self.first = ["org/first", 17, "a" * 40]
        self.second = ["org/second", 5, "b" * 40]
        self.rows = {"drawn": "2026-12-23T01:00:00Z", "popular": [self.first], "ordinary": [self.second]}
        self.sample.write_text(json.dumps(self.rows))
        request = patch.object(collect, "gh")
        self.gh = request.start()
        self.addCleanup(request.stop)

    def test_unsupported_hosts_refuse_before_network_or_output(self):
        self.gh.side_effect = AssertionError("unsupported host reached the request boundary")
        with patch.object(collect, "os", wraps=os) as host:
            for host.name in ("nt", "other"):
                for action in (lambda: collect.replay(self.out, self.sample),
                               lambda: collect.main(self.out),
                               lambda: collect.save(self.out, {}, {})):
                    with self.assertRaisesRegex(OSError, "POSIX"):
                        action()
                    self.assertFalse(self.out.exists())
                    self.gh.assert_not_called()

    @unittest.skipUnless(os.name == "posix", "POSIX mode checks")
    def test_private_file_check_happens_before_writing_text(self):
        from types import SimpleNamespace
        for uid, mode in ((os.geteuid(), 0o644), (os.geteuid() + 1, 0o600)):
            folder = self.out / str(mode)
            with patch.object(collect.os, "fstat", return_value=SimpleNamespace(st_uid=uid, st_mode=mode)):
                with self.assertRaisesRegex(PermissionError, "private"):
                    collect.save(folder, {}, {"popular": ["example"]})
            self.assertEqual((folder / "popular.json").stat().st_size, 0)
            self.assertFalse((folder / "sample.json").exists())

    def test_all_sample_paths_use_the_individual_commit(self):
        # Exercise both recorded sample sizes with synthetic identifiers.
        source = {
            key: [[f"example/project-{i}", i, f"{i+1:040x}"] for i in range(n)]
            for key, n in (("popular", 1000), ("ordinary", 907))
        }
        for key in ("popular", "ordinary"):
            for row in source[key]:
                query = collect.pinned_query([row])
                self.assertNotIn("HEAD", query)
                self.assertIn(f'object(oid: "{row[2]}")', query)
                for path in [*collect.TREES.values(), *collect.TEXTS]:
                    self.assertIn(f'object(expression: "{row[2]}:{path}")', query)
        self.gh.assert_not_called()

    def test_cli_refuses_missing_manifest_before_output(self):
        tool = str(Path(collect.__file__).resolve())
        absent = self.sample.with_name("absent.json")
        for args, reason in ((["--replay", str(self.out)], "required"),
                             (["--replay", str(absent), str(self.out)], "absent.json"),
                             (["--fresh", "--replay", str(self.sample), str(self.out)], "not allowed")):
            p = subprocess.run([sys.executable, "-B", tool, *args], capture_output=True, text=True, env={"PATH": ""})
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(reason, p.stderr)
            self.assertFalse(self.out.exists())

    def test_response_order_and_current_metadata_cannot_change_the_draw(self):
        self.gh.return_value = {"data": {"r1": answer(self.second), "r0": answer(self.first)}}
        rows = collect.replay_batch([self.first, self.second])
        self.assertEqual([[r["name"], r["stars"], r["commit"]] for r in rows], [self.first, self.second])
        self.assertEqual(rows[0]["texts"], {"CLAUDE.md": ""})
        self.assertNotIn("HEAD", self.gh.call_args.args[-1])
        self.assertEqual(self.gh.call_args.args[0], "graphql")

    def test_replay_files_are_private_and_use_the_saved_manifest(self):
        self.gh.side_effect = [{"data": {"r0": answer(row)}} for row in (self.first, self.second)]
        collect.replay(self.out, self.sample)
        self.assertEqual(self.gh.call_count, 2)
        self.assertEqual(self.out.stat().st_mode & 0o077, 0)
        self.assertEqual(json.loads((self.out / "sample.json").read_text()), self.rows)
        for key in ("popular", "ordinary"):
            self.assertEqual(json.loads((self.out / f"{key}.json").read_text())[0]["commit"], self.rows[key][0][2])
        self.check_counts(self.rows["drawn"])
        with self.assertRaises(FileExistsError):
            collect.replay(self.out, self.sample)
        self.assertEqual(self.gh.call_count, 2)

    def test_invalid_pin_refused_before_any_request(self):
        self.second[2] = "HEAD"
        self.sample.write_text(json.dumps(self.rows))
        with self.assertRaises(ValueError):
            collect.replay(self.out, self.sample)
        self.gh.assert_not_called()
        self.assertFalse(self.out.exists())

    def test_partial_replies_never_fall_back_to_head_or_write_counts(self):
        for bad in ({"errors": [{"message": "partial"}]}, {"data": {}},
                    {"data": {"r0": answer(self.first)}},
                    {"data": {"r0": dict(answer(self.second), revision=None)}},
                    {"data": {"r0": dict(answer(self.second), root=None)}},
                    {"data": {"r0": dict(answer(self.second), t1={"text": "", "isTruncated": True})}}):
            self.gh.side_effect = [{"data": {"r0": answer(self.first)}}, bad]
            with self.assertRaises(ValueError):
                collect.replay(self.out, self.sample)
            self.assertFalse(self.out.exists())

    def fresh(self, row):
        name, stars, sha = row
        return dict(answer(row), stargazerCount=stars, isFork=False, isArchived=False,
                    pushedAt="2026-12-10T00:00:00Z", primaryLanguage={"name": "Python"},
                    defaultBranchRef={"target": {"oid": sha}})

    def run_fresh(self):
        with patch.object(collect, "popular", return_value=[self.first[0]]), \
                patch.object(collect, "ordinary", return_value=[self.second[0]]):
            collect.main(self.out)

    def test_fresh_output_is_private_even_with_a_permissive_umask(self):
        self.gh.side_effect = [{"data": {"r0": value}} for row in (self.first, self.second)
                               for value in (self.fresh(row), answer(row))]
        previous = os.umask(0)
        try:
            self.run_fresh()
        finally:
            os.umask(previous)
        self.assertEqual(self.out.stat().st_mode & 0o777, 0o700)
        for file in self.out.iterdir():
            self.assertEqual(file.stat().st_mode & 0o077, 0)
        saved = json.loads((self.out / "sample.json").read_text())
        for key in ("popular", "ordinary"):
            self.assertEqual(saved[key]["projects"], self.rows[key])
        self.check_counts(saved["at"])
        queries = [call.args[-1] for call in self.gh.call_args_list]
        self.assertIn("defaultBranchRef", queries[0])
        self.assertIn(f'"{self.first[2]}:AGENTS.md"', queries[1])
        self.assertTrue(all("HEAD:" not in query for query in queries))

    def check_counts(self, timestamp):
        for script, filename in (("count.py", "projects.json"), ("parts.py", "parts.json")):
            cmd = [sys.executable, "-B", str(Path(__file__).with_name(script)), str(self.out)]
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            actual = json.loads((self.out / filename).read_text())
            self.assertEqual(json.loads(result.stdout), actual)
            self.assertEqual(actual["popular"]["with_agent_files"]["n"] if script == "count.py"
                             else actual["popular"]["with_agent_files"], 1)
            if script == "count.py":
                self.assertEqual(actual["drawn"], timestamp)
            with self.assertRaises(FileExistsError):
                count.save_counts(self.out, filename, {})

    def test_counter_refuses_changed_revision(self):
        self.gh.side_effect = [{"data": {"r0": answer(row)}} for row in (self.first, self.second)]
        collect.replay(self.out, self.sample)
        self.first[2] = "c" * 40
        (self.out / "sample.json").write_text(json.dumps(self.rows))
        with self.assertRaises(ValueError):
            count.load_sample(self.out)

    def test_fresh_rejects_existing_directory_and_symlink_before_requests(self):
        self.out.mkdir(mode=0o755)
        with self.assertRaises(FileExistsError):
            self.run_fresh()
        self.out.rmdir()
        self.out.symlink_to(self.out.parent, target_is_directory=True)
        with self.assertRaises(FileExistsError):
            self.run_fresh()
        self.gh.assert_not_called()

    def test_fresh_refuses_partial_project_metadata(self):
        for reply in ({"errors": [{"message": "partial"}], "data": {"r0": self.fresh(self.first)}},
                      {"data": {}}, {"data": {"r0": None}},
                      {"data": {"r0": dict(self.fresh(self.first), isPrivate=True)}},
                      {"data": {"r0": dict(self.fresh(self.first), defaultBranchRef=None)}}):
            self.gh.return_value = reply
            with self.assertRaises(ValueError):
                collect.read([self.first[0]])

    def test_incomplete_search_is_refused_and_only_public_projects_are_requested(self):
        self.gh.return_value = {"incomplete_results": True, "items": [{"full_name": "org/first"}]}
        with self.assertRaises(ValueError):
            collect.search("stars:100..999")
        self.assertIn("q=stars:100..999 is:public", self.gh.call_args.args)

    def test_new_output_path_is_rechecked_at_write_time(self):
        def create_directory(*args):
            self.out.mkdir()
            (self.out / "existing").write_text("unchanged")
            return {"data": {"r0": answer(self.second)}}
        sequence = iter([{"data": {"r0": answer(self.first)}}, None])
        self.gh.side_effect = lambda *args: next(sequence) or create_directory()
        with self.assertRaises(FileExistsError):
            collect.replay(self.out, self.sample)
        self.assertEqual([p.name for p in self.out.iterdir()], ["existing"])
        self.assertEqual((self.out / "existing").read_text(), "unchanged")

    def test_fresh_refuses_bad_content_after_a_valid_first_sample(self):
        for reply in ({"errors": [{"message": "partial"}], "data": {"r0": answer(self.second)}},
                      {"data": {}}, {"data": {"r0": dict(answer(self.second), isPrivate=True)}},
                      {"data": {"r0": dict(answer(self.second), t0={"text": "clip", "isTruncated": True})}}):
            self.gh.side_effect = [{"data": {"r0": self.fresh(self.first)}}, {"data": {"r0": answer(self.first)}},
                                   {"data": {"r0": self.fresh(self.second)}}, reply]
            with self.assertRaises(ValueError):
                self.run_fresh()
            self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
