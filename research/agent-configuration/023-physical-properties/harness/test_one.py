"""Each of the nine effects of study 002, in the simplest harness: python3 -m unittest -v, in this folder."""
import json, unittest
import pathlib, tempfile
from folder import read
from one import comes_out, goes_in, run, together

OPEN = {"effect": "*", "decision": "allow"}
base = lambda **k: {"tell": [], "reach": [OPEN], "set": [], "steps": 9, **k}


def files(**start):
    """A small world of files."""
    disk = dict(start)
    def world(a):
        if a["do"] == "read": return disk.get(a["target"], "no such file")
        if a["do"] == "write": disk[a["target"]] = a["text"]; return "written"
        return "nothing"
    world.disk = disk
    return world


def says(*answers):
    """A model that gives these answers in turn, and keeps what it received."""
    left = list(answers)
    def model(text): model.got.append(text); return left.pop(0)
    model.got = []
    return model


END = {"do": "say", "text": "end"}


class NineEffects(unittest.TestCase):
    def test_1_text_for_the_model(self):
        c = base(tell=[{"text": "Use pnpm.", "when": "always"}, {"text": "Tests are slow.", "when": {"after": "test/"}}, {"text": "How to release: tag it.", "when": {"asked": "release"}}])
        m = says({"do": "read", "target": "test/a"}, {"do": "load", "target": "release"}, END); run(c, m, files(), "Go.")
        self.assertEqual([[w in g for w in ("Use pnpm.", "Tests are slow.", "How to release")] for g in m.got], [[True, False, False], [True, True, False], [True, True, True]])

    def test_2_a_capability_added(self):
        a = {"do": "read", "target": "x"}; rule = {"effect": "read", "decision": "allow"}
        self.assertEqual([comes_out(base(reach=r), a, files(x="1"))["result"] for r in ([], [rule])], ["refused", "1"])

    def test_3_a_capability_removed(self):
        self.assertEqual(comes_out(base(reach=[OPEN, {"effect": "read", "decision": "deny"}]), {"do": "read", "target": "x"}, files(x="1"))["result"], "refused")

    def test_4_a_decision_on_an_action(self):
        c = base(reach=[{"effect": "write", "target": "*.lock", "decision": "ask"}, OPEN]); a = {"do": "write", "target": "a.lock", "text": "1"}
        self.assertEqual([comes_out(c, a, files(), person=lambda a, y=y: y)["result"] for y in (False, True)], ["refused", "written"])
        for order in (lambda r: r, lambda r: r[::-1]):  # the strictest wins in any order
            self.assertEqual(comes_out(base(reach=order([OPEN, {"effect": "*", "target": "*.lock", "decision": "deny"}])), a, files(), person=lambda a: True)["result"], "refused")

    def test_5_a_confinement(self):
        c = base(reach=[{"effect": "*", "target": "work/*", "decision": "allow"}])
        self.assertEqual([comes_out(c, {"do": "write", "target": t, "text": ""}, files())["result"] for t in ("work/a", "home/a")], ["written", "refused"])

    def test_6_hidden_content(self):
        c = base(reach=[OPEN, {"effect": "*", "target": "secret/*", "decision": "deny"}]); m = says({"do": "read", "target": "secret/k"}, END); run(c, m, files(**{"secret/k": "k123"}), "Go.")
        self.assertNotIn("k123", "".join(m.got))

    def test_7_a_value_with_precedence(self):
        self.assertEqual([together({"steps": 3}, {"steps": 8})["steps"], together({}, {"steps": 8})["steps"]], [3, 8])
        self.assertEqual(len(run(base(steps=2), lambda t: {"do": "read", "target": "x"}, files(), "Go.")), 2)

    def test_8_a_further_loop(self):
        inner = base(reach=[{"effect": "say", "decision": "allow"}]); w = files()
        def world(a): return run(inner, says({"do": "write", "target": "x", "text": "1"}, {"do": "say", "text": "found it"}), w, a["text"])[-1]["text"] if a["do"] == "agent" else w(a)
        self.assertEqual(run(base(), says({"do": "agent", "text": "Look."}, END), world, "Go.")[0]["result"], "found it")
        self.assertEqual(w.disk, {})  # the inner loop had no right to write

    def test_9_a_bundle(self):
        plugin = {"tell": [{"text": "Say it in Hebrew.", "when": "always"}], "reach": [{"effect": "*", "target": "*.env", "decision": "deny"}]}; c = together(base(), plugin)
        self.assertIn("Hebrew", goes_in(c, "Go.", [])); self.assertEqual(comes_out(c, {"do": "read", "target": "a.env"}, files())["result"], "refused")


class Format(unittest.TestCase):
    def test_a_folder_that_everyone_can_write(self):
        d = pathlib.Path(tempfile.mkdtemp()); (d / ".agents/skills/release").mkdir(parents=True)
        (d / "AGENTS.md").write_text("Use pnpm.\n"); (d / ".agents/skills/release/SKILL.md").write_text("---\nname: release\ndescription: How to release\n---\nTag it first.\n")
        (d / "controls.toml").write_text('''steps = 5\n[[reach]]\neffect = "*"\ndecision = "allow"\n[[reach]]\neffect = "read"\ntarget = "secrets/*"\ndecision = "deny"\n[[set]]\neffect = "write"\ntarget = "*.js"\nfind = '"'\nreplace = "'"\n''')
        w = files(**{"secrets/k": "k123"}); m = says({"do": "read", "target": "secrets/k"}, {"do": "load", "target": "release"}, {"do": "write", "target": "a.js", "text": 'say("hi")'}, END); h = run(read(d), m, w, "Go.")
        self.assertEqual([e["allowed"] for e in h], [False, True, True, True]); self.assertEqual(w.disk["a.js"], "say('hi')")
        self.assertEqual([("Use pnpm." in g, "release: How to release" in g, "Tag it first." in g) for g in m.got], [(True, True, False), (True, True, False), (True, True, True), (True, True, True)])

    def test_a_folder_without_controls_allows_what_the_agent_can_do(self):
        self.assertEqual(read(tempfile.mkdtemp())["reach"], [{"effect": "*", "decision": "allow"}])


class Forces(unittest.TestCase):
    def test_enforced(self):
        """A bit that nobody told the model, in the result all the same."""
        w = files(); run(base(set=[{"effect": "write", "target": "*.js", "find": '"', "replace": "'"}]), says({"do": "write", "target": "a.js", "text": 'say("hi")'}, END), w, "Go.")
        self.assertEqual(w.disk["a.js"], "say('hi')")

    def test_the_history_is_the_receipt(self):
        c = base(tell=[{"text": "Use pnpm.", "when": "always"}]); m = says({"do": "read", "target": "x"}, END); h = run(c, m, files(x="1"), "Go.")
        self.assertEqual([goes_in(c, "Go.", h[:i]) for i in range(len(h))], m.got); json.dumps(h)


class Holes(unittest.TestCase):
    """Ways around the rules, or around the record, that an earlier version left open."""
    def test_a_refused_request_releases_no_text(self):
        c = base(tell=[{"text": "the plan", "when": {"asked": "plan"}}], reach=[OPEN, {"effect": "load", "decision": "deny"}]); m = says({"do": "load", "target": "plan"}, END); run(c, m, files(), "Go.")
        self.assertNotIn("the plan", "".join(m.got))

    def test_a_person_sees_what_will_happen(self):
        w, shown = files(), []; c = base(reach=[{"effect": "write", "decision": "ask"}], set=[{"effect": "write", "target": "*", "find": "a", "replace": "b"}])
        comes_out(c, {"do": "write", "target": "x", "text": "aa"}, w, person=lambda a: shown.append(a["text"]) or True); self.assertEqual((shown, w.disk["x"]), (["bb"], "bb"))

    def test_a_file_that_says_refused(self):
        read = {"do": "read", "target": "x"}; no = base(reach=[]); self.assertEqual([comes_out(c, read, files(x="refused"))["allowed"] for c in (base(), no)], [True, False])

    def test_a_way_around_a_folder(self):
        c = base(reach=[{"effect": "*", "target": "work/*", "decision": "allow"}]); w = files()
        self.assertEqual([comes_out(c, {"do": "write", "target": t, "text": ""}, w)["result"] for t in ("work/../home/a", "work/./a")], ["refused", "written"]); self.assertEqual(list(w.disk), ["work/a"])


if __name__ == "__main__": unittest.main()
