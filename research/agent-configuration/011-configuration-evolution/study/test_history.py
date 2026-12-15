"""Small fixtures for text, structural projection and unavailable revisions."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history as H
import trends as T
import readback as B


def record(sizes):
    return dict(states=[dict(bytes=n, digest=str(n)) if n is not None else {} for n in sizes], dirs=None)


class Checks(unittest.TestCase):
    def test_lines(self):
        left, right = b"x\n  x \n Y\nx y\n\n", b"x\n Y\nx  y\n"
        self.assertEqual(H.lines(left).total(), 4)
        self.assertEqual((H.lines(left)&H.lines(right)).total(), 2)
        self.assertEqual(B.overlap(B.from_body(left), B.from_body(right)), 2)
        self.assertEqual(B.overlap(["x", "x"], ["x"]), 1)
        self.assertIsNone(B.overlap(None, []))

    def test_revived_versions(self):
        self.assertEqual(T.path_metrics(record([1, 2, 1, 1, 2]))["restores"], 2)
        self.assertEqual(T.path_metrics(record([1, 2, None, 1]))["restores"], 0)
        self.assertFalse(T.path_metrics(record([1, None, 1]))["complete"])
        self.assertFalse(T.path_metrics(record([1, 2, None, 1]))["both"])
        self.assertTrue(T.path_metrics(record([1, 2, 1]))["both"])

    def test_missing_and_singleton(self):
        values = [record([4]), record([1, None, 3])]
        for i, row in enumerate(values):
            row.update(tree="missing", repository=str(i))
        r = T.results(values)
        self.assertEqual((r["adjacent"]["n"], r["endpoint"]["n"], r["trees"]["n"]), (0, 0, 0))
        self.assertIsNone(r["adjacent"]["median_retained"])
        self.assertEqual(r["missing"], 1)

    def test_size_and_intervals(self):
        self.assertEqual(T.path_metrics(record([32768, 32769, 35000, None, 35000]))["runs"], 2)
        a = dict(bytes=32768, lines=0, digest="a")
        b = dict(bytes=32769, lines=1, digest="b", initial=0)
        diff = T.between([(a, b)], "initial")
        self.assertEqual((diff["entries"], diff["defined"]), (1, 0))
        self.assertIsNone(diff["median_retained"])

    def test_parent_and_tie(self):
        tree = [dict(mode="100644", type="blob", path=p, size=n) for p, n in [
            ("AGENTS.md", 30000), ("x/CLAUDE.md", 40), ("x/y/AGENTS.md", 3200),
            ("x/y/AGENTS.override.md", 4), ("x2/AGENTS.md", 3200)]]
        tree.append(dict(mode="120000", type="blob", path="sub/AGENTS.md", size=9))
        dirs = H.compact_tree(tree)
        self.assertEqual(B.independent_tree(tree), dirs)
        self.assertEqual(dirs[-1][0], 0)
        self.assertEqual(H.structure(dirs), dict(counts=[3, 1, 1], collisions=1, nested=2,
                         over=2, depth=2, bytes=33200, position=2))
        self.assertIsNone(H.structure(None))
        with self.assertRaises(AssertionError):
            H.structure([[0, 1, None, None]])

    def test_link_uses_recorded_contents_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            pin = "a"*40
            (path/(pin+".blob")).write_bytes(b"target.md")
            (path/(pin+".contents")).write_bytes(b"data\n")
            with patch.object(H, "api", side_effect=AssertionError):
                self.assertEqual(H.resolve({}, pin, path), (b"data\n", 9))

    def test_object_identity(self):
        self.assertEqual(B.git_object(b""), "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")
        self.assertNotEqual(B.git_object(b"x"), B.git_object(b"x\n"))


if __name__ == "__main__":
    assert __debug__
    unittest.main()
