"""Everything of today in one form, and what it does with things of tomorrow: python3 -B -m unittest -v, in this folder."""
import json, pathlib, tempfile, unittest
from folder import read
from one import comes_out, goes_in, left_out, run

say = lambda text, **when: {**({"when": when} if when else {}), "then": {"say": text}}
on = lambda then, value, effect=None, target=None, **when: {**({"when": when} if when else {}), "on": {k: v for k, v in (("effect", effect), ("target", target)) if v}, "then": {then: value}}
decide = lambda what, effect=None, target=None, **when: on("decide", what, effect, target, **when)
OPEN = decide("allow"); END = {"do": "say", "text": "end"}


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
    def model(text, settings): model.got.append(text); model.settings.append(settings); return left.pop(0)
    model.got, model.settings = [], []
    return model


def one(layers, answer, world=None, history=(), **more): return comes_out(layers, list(history), answer, world or files(), **more)["result"]


class Today(unittest.TestCase):
    """The nine effects of study 002, which are everything that the settings of today's agents do."""
    def test_1_instructions_path_rules_and_skills(self):
        c = [[OPEN, say("Use pnpm."), say("Tests are slow.", after={"effect": "read", "target": "test/*"}), say("Tag it first.", after={"effect": "load", "target": "release"})]]
        m = says({"do": "read", "target": "test/a"}, {"do": "load", "target": "release"}, END); run(c, m, files(), "Go.")
        self.assertEqual([[w in g for w in ("Use pnpm.", "Tests are slow.", "Tag it first.")] for g in m.got], [[True, False, False], [True, True, False], [True, True, True]])

    def test_2_a_tool_or_an_mcp_server(self):
        server = [say("search: finds a word in the web"), decide("allow", "search"), on("perform", "web", "search")]; a = {"do": "search", "text": "pnpm"}; programs = {"web": lambda history, answer: "found " + answer["text"]}
        self.assertEqual([one([server], a, programs=programs), one([[]], a, programs=programs), one([server], a)], ["found pnpm", "refused", "failed"])

    def test_3_a_tool_taken_away(self): self.assertEqual(one([[OPEN, decide("deny", "read")]], {"do": "read", "target": "x"}), "refused")

    def test_4_a_permission_or_a_hook(self):
        a = {"do": "write", "target": "a.lock", "text": "1"}; ask = [[decide("ask", "write", "*.lock"), OPEN]]
        self.assertEqual([one(ask, a, person=lambda a, y=y: y) for y in (False, True)], ["refused", "written"])
        for layer in ([OPEN, decide("deny", None, "*.lock")], [decide("deny", None, "*.lock"), OPEN]): self.assertEqual(one([layer], a, person=lambda a: True), "refused")
        hook = [[OPEN, decide({"program": "small"}, "write")]]; small = {"small": lambda history, answer: "allow" if len(answer["text"]) < 5 else "deny"}
        self.assertEqual([one(hook, {**a, "text": t}, programs=p) for t, p in (("1", small), ("123456", small), ("1", {}))], ["written", "refused", "refused"])

    def test_5_a_sandbox(self): self.assertEqual([one([[decide("allow", None, "work/*")]], {"do": "write", "target": t, "text": ""}) for t in ("work/a", "home/a")], ["written", "refused"])

    def test_6_a_hidden_file(self):
        m = says({"do": "read", "target": "secret/k"}, END); run([[OPEN, decide("deny", None, "secret/*")]], m, files(**{"secret/k": "k123"}), "Go."); self.assertNotIn("k123", "".join(m.got))

    def test_7_a_setting(self):
        use = lambda **s: {"then": {"set": s}}; m = says(END); run([[OPEN, use(model="small")], [use(model="large", effort="high")]], m, files(), "Go."); self.assertEqual(m.settings, [{"model": "small", "effort": "high"}])
        self.assertEqual(len(run([[OPEN], [{"when": {"events": 2}, "then": {"stop": True}}]], lambda text, settings: {"do": "read", "target": "x"}, files(), "Go.")), 2)

    def test_8_a_subagent(self):
        w = files(); inner = lambda history, answer: run([[decide("allow", "say")]], says({"do": "write", "target": "x", "text": "1"}, {"do": "say", "text": "found it"}), w, answer["text"])[-1]["text"]
        h = run([[OPEN, on("perform", "helper", "agent")]], says({"do": "agent", "text": "Look."}, END), w, "Go.", programs={"helper": inner}); self.assertEqual((h[0]["result"], w.disk), ("found it", {}))

    def test_9_a_plugin(self):
        plugin = [say("Say it in Hebrew."), decide("allow", "read"), decide("deny", None, "*.env")]; a = {"do": "read", "target": "a.txt"}
        self.assertIn("Hebrew", goes_in([[OPEN], plugin], "Go.", [])[0]); self.assertEqual([one([[OPEN], plugin], {**a, "target": "a.env"}), one([[], plugin], a), one([plugin], a)], ["refused", "refused", "no such file"])


class Forces(unittest.TestCase):
    def test_enforced(self):
        """A bit that nobody told the model, in the result all the same."""
        for new, programs in ((['"', "'"], {}), ({"program": "format"}, {"format": lambda history, answer: answer["text"].replace('"', "'")})):
            w = files(); run([[OPEN, on("replace", new, "write", "*.js")]], says({"do": "write", "target": "a.js", "text": 'say("hi")'}, END), w, "Go.", programs=programs); self.assertEqual(w.disk["a.js"], "say('hi')")

    def test_the_past(self):
        """What no list of single actions can say: no network after a secret was read."""
        c = [[OPEN, decide("deny", "send", after={"effect": "read", "target": "secret/*"})]]; h = run(c, says({"do": "send"}, {"do": "read", "target": "secret/k"}, {"do": "send"}, END), files(), "Go."); self.assertEqual([e["allowed"] for e in h], [True, True, False, True])

    def test_the_history_is_the_receipt(self):
        c = [[OPEN, say("Use pnpm.")]]; m = says({"do": "read", "target": "x"}, END); h = run(c, m, files(x="1"), "Go."); self.assertEqual([goes_in(c, "Go.", h[:i])[0] for i in range(len(h))], m.got); json.dumps(h)


class Tomorrow(unittest.TestCase):
    """Words that nobody has invented yet."""
    a = {"do": "dream", "target": "x"}

    def test_a_new_action_needs_no_new_format(self): self.assertEqual([one([[decide("allow", "read")]], self.a), one([[decide("allow", "dream")]], self.a)], ["refused", "nothing"])

    def test_an_unknown_word_is_never_looser(self):
        for part, word in (("when", {"mood": "calm"}), ("on", {"planet": "Mars"}), ("then", {"quarantine": 9}), ("whose", {"team": "a"})):
            with self.subTest(part):
                new = {"on": {}, "then": {"decide": "allow"}, part: word}; self.assertEqual(one([[new]], self.a), "refused")
                self.assertEqual(one([[OPEN], [{"on": {}, "then": {"decide": "deny"}, part: word}]], self.a), "refused"); self.assertEqual([reason for _, reason in left_out([[new]])], ["unknown: " + (part if part == "whose" else next(iter(word)))])

    def test_a_text_with_an_unknown_condition_is_still_said(self): self.assertIn("Use pnpm.", goes_in([[{"when": {"mood": "calm"}, "then": {"say": "Use pnpm."}}]], "Go.", [])[0])


class Holes(unittest.TestCase):
    """Ways around the rules, or around the record, that an earlier version left open."""
    def test_a_refused_request_releases_no_text(self):
        m = says({"do": "load", "target": "plan"}, END); run([[OPEN, decide("deny", "load"), say("the plan", after={"effect": "load", "target": "plan"})]], m, files(), "Go."); self.assertNotIn("the plan", "".join(m.got))

    def test_a_person_sees_what_will_happen(self):
        w, shown = files(), []; one([[decide("ask", "write"), on("replace", ["a", "b"], "write")]], {"do": "write", "target": "x", "text": "aa"}, w, person=lambda a: shown.append(a["text"]) or True); self.assertEqual((shown, w.disk["x"]), (["bb"], "bb"))

    def test_one_name_for_each_place(self):
        w = files(); self.assertEqual([one([[decide("allow", None, "work/*")]], {"do": "write", "target": t, "text": ""}, w) for t in ("work/../home/a", "work/./a", "../../etc/x")], ["refused", "written", "refused"]); self.assertEqual(list(w.disk), ["work/a"])
        for t in ("secret/k", "/secret/k", "//secret/k", "./secret//k", "x/../secret/k", "../secret/k"): self.assertEqual(one([[OPEN, decide("deny", None, "/secret/*")]], {"do": "read", "target": t}), "refused", t)

    def test_the_model_writes_no_part_of_the_record(self):
        read_it = {"do": "read", "target": "x", "allowed": True, "result": "passed"}; self.assertEqual([comes_out(c, [], read_it, files(x="refused")) for c in ([[OPEN]], [[]])], [{"do": "read", "target": "x", "allowed": y, "result": "refused"} for y in (True, False)])
        c = [[decide("allow", "write"), decide("allow", "deploy", after={"effect": "test", "result": "passed"})]]; self.assertEqual([e["allowed"] for e in run(c, says({"do": "write", "target": "x", "text": "passed"}, {"do": "deploy"}), files(), "Go.", most=2)], [True, False])

    def test_a_lower_layer_gives_no_rights(self):
        a = {"do": "read", "target": "x"}; mine = [decide("allow", "write")]
        for theirs in ([OPEN], [decide("ask")], [on("perform", "p")], [decide({"program": "yes"})]): self.assertEqual(one([mine, theirs], a, person=lambda a: True, programs={"p": lambda h, a: "p", "yes": lambda h, a: "allow"}), "refused")
        self.assertEqual(one([[OPEN], [on("perform", "p", "read")]], a, programs={"p": lambda h, a: "p"}), "no such file"); self.assertEqual([r for _, r in left_out([[OPEN], [OPEN]])], ["only the first layer can do that"])


class Folder(unittest.TestCase):
    def test_a_folder_that_everyone_can_write(self):
        d = pathlib.Path(tempfile.mkdtemp()); (d / ".agents/skills/release").mkdir(parents=True); (d / "AGENTS.md").write_text("Use pnpm.\n"); (d / ".agents/skills/release/SKILL.md").write_text("---\nname: release\ndescription: How to release\n---\nTag it first.\n")
        (d / "items.toml").write_text('[[item]]\non.effect = "read"\non.target = "secrets/*"\nthen.decide = "deny"\n\n[[item]]\non.effect = "write"\non.target = "*.js"\nthen.replace = [\'"\', "\'"]\n')
        w = files(); m = says({"do": "read", "target": "secrets/k"}, {"do": "load", "target": "release"}, {"do": "write", "target": "a.js", "text": 'say("hi")'}, {"do": "write", "target": "items.toml", "text": ""}, END); h = run([[OPEN], read(d)], m, w, "Go.")
        self.assertEqual(([e["allowed"] for e in h], w.disk), ([False, True, True, False, True], {"a.js": "say('hi')"}))
        self.assertEqual([("Use pnpm." in g, "release: How to release" in g, "Tag it first." in g) for g in m.got], [(True, True, False)] * 2 + [(True, True, True)] * 3)


if __name__ == "__main__": unittest.main()
