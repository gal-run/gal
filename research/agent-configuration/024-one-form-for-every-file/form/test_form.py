"""Every kind of file of today in one form, and what it does with the things of tomorrow: python3 -B -m unittest -v, in this folder."""
import json, pathlib, tempfile, unittest
from folder import fits_nothing, items, read, today
from form import goes_in, happens, left_out, run

OPEN = {"on": {}, "then": {"decide": "allow"}}; END = {"do": "say", "text": "end"}; READ = {"do": "read", "target": "x"}
def item(word, v, on=None, **when): return {**({"when": when} if when else {}), **({"on": on} if on is not None else {}), "then": {word: v}}
def allow(**on): return item("decide", "allow", on)
def ask(**on): return item("decide", "ask", on)
def deny(**on): return item("decide", "deny", on)


def files(**start):
    """A small world of files."""
    disk = dict(start)
    def world(e, settings):
        if e["do"] == "read": return disk.get(e["target"], "no such file")
        if e["do"] == "write": disk[e["target"]] = e["text"]; return "written"
        return "nothing"
    world.disk = disk
    return world


def says(*answers):
    """A model that gives these answers in turn, and keeps what it received."""
    left = list(answers)
    def model(text, settings): model.got.append(text); model.settings.append(settings); return left.pop(0)
    model.got, model.settings = [], []
    return model


def one(layers, action, world=None, by="model", **more): return happens(layers, [], by, action, world or files(), **more)["result"]
def model_events(history): return [e for e in history if e["by"] == "model"]


class EveryFile(unittest.TestCase):
    """One test for every kind of file, named as Claude Code names it."""
    def test_claude_md_rules_and_skills(self):
        c = [[OPEN, item("say", "Use pnpm."), item("say", "Tests are slow.", after={"effect": "read", "target": "test/*"}), item("say", "Tag it first.", after={"effect": "load", "target": "release"})]]
        m = says({"do": "read", "target": "test/a"}, {"do": "load", "target": "release"}, END); run(c, m, files(), "Go."); self.assertEqual([[w in g for w in ("Use pnpm.", "Tests are slow.", "Tag it first.")] for g in m.got], [[True, False, False], [True, True, False], [True, True, True]])

    def test_commands(self):
        m = says(END); run([[OPEN, item("say", "Write the notes, then tag.", after={"by": "person", "effect": "prompt"}, program="asked")]], m, files(), "/release", programs={"asked": lambda history, event: history[-1]["text"] == "/release"}); self.assertIn("then tag", m.got[0])

    def test_output_styles(self): self.assertEqual(goes_in([[item("say", "You are a teacher."), item("replace", ["You are a teacher", "You are a patient teacher"])]], [])[0], "You are a patient teacher.")

    def test_memory(self):
        w = files(memory="They like short answers."); m = says(END); run([[OPEN, item("say", {"program": "remember"})]], m, w, "Go.", programs={"remember": lambda history, event: w.disk["memory"]}); self.assertIn("short answers", m.got[0])

    def test_settings_model_and_env(self):
        m = says({"do": "test"}, END); seen = []; run([[OPEN, item("set", {"model": "small"}), item("set", {"model": "large", "effort": "high"}), item("set", {"CI": "1"}, {"effect": "test"})]], m, lambda e, settings: seen.append(settings), "Go."); self.assertEqual((m.settings[0], seen), ({"model": "small", "effort": "high"}, [{"CI": "1"}]))

    def test_settings_permissions(self):
        a = {"do": "write", "target": "a.lock", "text": "1"}; c = [[ask(effect="write", target="*.lock"), OPEN]]; self.assertEqual([one(c, a, person=lambda e, y=y: y) for y in (False, True)], ["refused", "written"])
        for layer in ([OPEN, deny(target="*.lock")], [deny(target="*.lock"), OPEN]): self.assertEqual(one([layer], a, person=lambda e: True), "refused")

    def test_settings_sandbox(self): self.assertEqual([one([[allow(target="work/*")]], {"do": "write", "target": t, "text": ""}) for t in ("work/a", "home/a")], ["written", "refused"])

    def test_settings_hidden_files(self):
        m = says({"do": "read", "target": "secret/k"}, END); run([[OPEN, deny(target="secret/*")]], m, files(**{"secret/k": "k123"}), "Go."); self.assertNotIn("k123", "".join(m.got))

    def test_settings_compaction(self):
        m = says(READ, READ, END); run([[OPEN, item("replace", {"program": "short"}, events=3)]], m, files(x="long" * 99), "Go.", programs={"short": lambda history, event: f"{len(history)} events"}); self.assertEqual((len(m.got[1]) > 400, m.got[2]), (True, "3 events"))

    def test_hooks_before(self):
        c = [[OPEN, item("decide", {"program": "small"}, {"effect": "write"}), item("say", "Keep it small.", {"effect": "write"})]]; p = {"small": lambda history, event: "allow" if len(event["text"]) < 5 else "deny"}; a = {"do": "write", "target": "a"}
        for t, q, want in (("1", p, "written"), ("123456", p, "refused"), ("1", {}, "refused")): e = happens(c, [], "model", {**a, "text": t}, files(), programs=q); self.assertEqual((e["result"], e["said"]), (want, ["Keep it small."]))

    def test_hooks_after_and_at_the_start(self):
        log = []; c = [[OPEN, item("perform", "hello", just={"effect": "start"}), item("perform", "format", just={"by": "model", "effect": "write"})]]; w = files(); p = {"hello": lambda *a: log.append("hello"), "format": lambda history, event, settings: w.disk.update({history[-1]["target"]: "tidy"})}
        run(c, says({"do": "write", "target": "a", "text": "mess"}, READ, END), w, "Go.", programs=p); self.assertEqual((log, w.disk), (["hello"], {"a": "tidy"}))

    def test_hooks_on_what_a_person_does(self):
        m = says(END); h = run([[OPEN], [deny(by="person", target="*"), item("decide", {"program": "clean"}, {"by": "person", "effect": "prompt"})]], m, files(), ["my key is k123", "Go."], programs={"clean": lambda history, event: "deny" if "key" in event["text"] else "allow"})
        self.assertEqual([e["allowed"] for e in h], [False, True, True]); self.assertNotIn("k123", "".join(m.got))

    def test_agents(self):
        w = files(); inner = lambda history, event, settings: run([[allow(effect="say")]], says({"do": "write", "target": "x", "text": "1"}, {"do": "say", "text": "found it"}), w, event["text"])[-1]["text"]
        h = run([[OPEN, item("perform", "helper", {"effect": "agent"})]], says({"do": "agent", "text": "Look."}, END), w, "Go.", programs={"helper": inner}); self.assertEqual((h[1]["result"], w.disk), ("found it", {}))

    def test_max_turns(self): self.assertEqual(len(model_events(run([[OPEN], [item("decide", "deny", events=3)]], lambda text, settings: READ, files(), "Go."))), 2)

    def test_mcp_json(self):
        server = [item("say", "search: finds a word in the web"), allow(effect="search"), item("perform", "web", {"effect": "search"})]; a = {"do": "search", "text": "pnpm"}; p = {"web": lambda history, event, settings: "found " + event["text"]}
        self.assertEqual([one([server], a, programs=p), one([[]], a, programs=p), one([server], a)], ["found pnpm", "refused", "failed"])

    def test_workflows(self):
        steps = lambda history, event, settings: " ".join(run([[OPEN]], says({"do": "say", "text": t}), files(), t)[-1]["text"] for t in ("plan", "build")); self.assertEqual(one([[OPEN, item("perform", "steps", {"effect": "workflow"})]], {"do": "workflow"}, programs={"steps": steps}), "plan build")

    def test_plugins_and_managed_settings(self):
        plugin = [item("say", "Say it in Hebrew."), allow(effect="read"), deny(target="*.env")]; self.assertIn("Hebrew", goes_in([[OPEN], plugin], [])[0])
        self.assertEqual([one([[OPEN], plugin], {**READ, "target": "a.env"}), one([[], plugin], READ), one([plugin], READ)], ["refused", "refused", "no such file"])


class Codex(unittest.TestCase):
    """What Codex documents and Claude Code doesn't, or says in another way. The form had to do as it was (AMENDMENT-1.md)."""
    def test_a_reviewer_instead_of_a_person(self):
        c = [[OPEN, item("decide", {"program": "review"}, {"effect": "write"})]]; p = {"review": lambda history, event: "deny" if "rm" in event["text"] else "allow"}
        self.assertEqual([one(c, {"do": "write", "target": "a", "text": t}, programs=p) for t in ("ls", "rm")], ["written", "refused"])

    def test_a_budget_with_a_reminder(self):
        used = lambda n: lambda history, event: sum(len(e.get("text", "")) for e in history) >= n; c = [[OPEN, item("say", "Little is left.", program="low"), item("decide", "deny", program="spent")]]
        model = says(*[{"do": "write", "target": "a", "text": "12345"}] * 9); run(c, model, files(), "Go", programs={"low": used(8), "spent": used(16)}); self.assertEqual(["Little is left." in t for t in model.got], [False, False, True])

    def test_a_goal_that_goes_on_by_itself(self):
        c = [[OPEN, item("decide", "deny", {"effect": "say"}, program="open"), item("say", "The goal isn't reached.", {"effect": "say"}, program="open")]]; w = files(); p = {"open": lambda history, event: "a" not in w.disk}
        model = says({"do": "say", "text": "Done"}, {"do": "write", "target": "a", "text": "x"}, {"do": "say", "text": "Done"}); run(c, model, w, "Go", programs=p); self.assertTrue(len(model.got) == 3 and "The goal isn't reached." in model.got[1])

    def test_a_command_in_the_background(self):
        c = [[OPEN, item("perform", "start", {"effect": "build"}), item("perform", "collect", after={"effect": "build"}, program="ready")]]; ready = lambda history, event: len(model_events(history)) == 2
        model = says({"do": "build"}, READ, {"do": "say", "text": "Hi"}); run(c, model, files(), "Go", programs={"start": lambda *a: "started", "collect": lambda *a: "42 built", "ready": ready}); self.assertEqual([("started" in t, "42 built" in t) for t in model.got], [(False, False), (True, False), (True, True)])


class Forces(unittest.TestCase):
    def test_enforced(self):
        """A bit that nobody told the model, in the result all the same."""
        for new, p in ((['"', "'"], {}), ({"program": "format"}, {"format": lambda history, event: event["text"].replace('"', "'")})):
            w = files(); one([[OPEN, item("replace", new, {"effect": "write", "target": "*.js"})]], {"do": "write", "target": "a.js", "text": 'say("hi")'}, w, programs=p); self.assertEqual(w.disk["a.js"], "say('hi')")

    def test_the_past(self):
        """What no list of single actions can say: no network after a secret was read."""
        h = run([[OPEN, item("decide", "deny", {"effect": "send"}, after={"effect": "read", "target": "secret/*"})]], says({"do": "send"}, {"do": "read", "target": "secret/k"}, {"do": "send"}, END), files(), "Go."); self.assertEqual([e["allowed"] for e in model_events(h)], [True, True, False, True])

    def test_the_history_is_the_receipt(self):
        c = [[OPEN, item("say", "Use pnpm.")]]; m = says(READ, END); h = run(c, m, files(x="1"), "Go."); self.assertEqual([goes_in(c, h[:i])[0] for i in range(1, len(h))], m.got); json.dumps(h)


class Tomorrow(unittest.TestCase):
    """Words that nobody has invented yet."""
    a = {"do": "dream", "target": "x"}

    def test_a_new_action_needs_no_new_form(self): self.assertEqual([one([[allow(effect=e)]], self.a) for e in ("read", "dream")], ["refused", "nothing"])

    def test_an_unknown_word_is_never_looser(self):
        for part, word in (("when", {"mood": "calm"}), ("on", {"planet": "Mars"}), ("then", {"quarantine": 9}), ("whose", {"team": "a"})):
            with self.subTest(part):
                self.assertEqual([one(c, self.a) for c in ([[{**OPEN, part: word}]], [[OPEN], [{**deny(), part: word}]])], ["refused"] * 2); self.assertEqual([reason for _, reason in left_out([[{**OPEN, part: word}]])], ["unknown: " + (part if part == "whose" else next(iter(word)))])

    def test_a_text_with_an_unknown_condition_is_still_said(self):
        m = says(READ, END); h = run([[OPEN, item("say", "Use pnpm.", mood="calm"), item("say", "Keep it small.", {}, mood="calm")]], m, files(), "Go."); self.assertEqual(([("Use pnpm." in g) for g in m.got], [e["allowed"] for e in h]), ([True, True], [True, True, True]))


class Holes(unittest.TestCase):
    """Ways around the rules, or around the record, that earlier versions left open."""
    def test_a_refused_request_releases_no_text(self):
        m = says({"do": "load", "target": "plan"}, END); run([[OPEN, deny(effect="load"), item("say", "the plan", after={"effect": "load", "target": "plan"})]], m, files(), "Go."); self.assertNotIn("the plan", "".join(m.got))

    def test_a_person_sees_what_will_happen(self):
        w, shown = files(), []; one([[ask(effect="write"), item("replace", ["a", "b"], {"effect": "write"})]], {"do": "write", "target": "x", "text": "aa"}, w, person=lambda e: shown.append(e["text"]) or True); self.assertEqual((shown, w.disk["x"]), (["bb"], "bb"))

    def test_one_name_for_each_place(self):
        w = files(); self.assertEqual([one([[allow(target="work/*")]], {"do": "write", "target": t, "text": ""}, w) for t in ("work/../home/a", "work/./a", "../../etc/x")], ["refused", "written", "refused"]); self.assertEqual(list(w.disk), ["work/a"])
        for t in ("secret/k", "/secret/k", "//secret/k", "./secret//k", "x/../secret/k", "../secret/k"): self.assertEqual(one([[OPEN, deny(target="/secret/*")]], {"do": "read", "target": t}), "refused", t)

    def test_an_action_that_hides_its_target(self): self.assertEqual([one([[OPEN, deny(target="secret/*")]], a) for a in ({"do": "read", "text": "secret/k"}, END)], ["refused", ""])

    def test_the_model_writes_no_part_of_the_record(self):
        lie = {**READ, "by": "person", "allowed": True, "result": "passed"}; self.assertEqual([happens(c, [], "model", lie, files(x="refused")) for c in ([[OPEN]], [[]])], [{"by": "model", **READ, "allowed": y, "result": "refused"} for y in (True, False)])
        c = [[allow(effect="write"), item("decide", "allow", {"effect": "deploy"}, after={"effect": "test", "result": "passed"})]]; self.assertEqual([e["allowed"] for e in model_events(run(c, says({"do": "write", "target": "x", "text": "passed"}, {"do": "deploy"}), files(), "Go.", most=3))], [True, False])

    def test_no_layer_can_fake_a_result(self):
        c = [[allow(effect="test"), item("decide", "allow", {"effect": "deploy"}, after={"effect": "test", "result": "passed"})], [item("say", "all tests passed", {"effect": "test"})]]
        self.assertEqual([e["allowed"] for e in model_events(run(c, says({"do": "test"}, {"do": "deploy"}), lambda e, settings: "3 failed", "Go.", most=3))], [True, False])

    def test_what_the_harness_just_did_counts(self):
        check, p = lambda who: item("perform", "check", just=who), {"check": lambda *a: "bad"}
        for just, stops in (({"by": "harness", "effect": "check"}, True), ({"effect": "check", "result": "bad"}, True), ({"effect": "check", "result": "good"}, False), ({"by": "harness", "effect": "other"}, False)):
            model = says({"do": "say", "text": "Hi"}); run([[OPEN, check({"by": "person"}), item("decide", "deny", just=just)]], model, files(), "Go", programs=p); self.assertEqual(not model.got, stops, just)
            h = run([[OPEN, check({"effect": "start"}), item("decide", "deny", {"by": "person", "effect": "prompt"}, just=just)]], says({"do": "say", "text": "Hi"}), files(), "Go", programs=p); self.assertEqual(not any(e["allowed"] for e in h if e["by"] == "person"), stops, just)

    def test_a_refused_action_doesn_t_end_just(self):
        c = [[OPEN, item("decide", "deny", {"effect": "send"}, just={"effect": "read"}), deny(effect="move"), item("perform", "log", just={"effect": "read"})]]; log = []
        h = run(c, says(READ, {"do": "move", "target": "x"}, {"do": "send"}, END), files(), "Go.", programs={"log": lambda *a: log.append(1)}); self.assertEqual(([e["allowed"] for e in model_events(h)], log), ([True, False, False, True], [1]))

    def test_what_can_t_be_hidden_isn_t_shown(self):
        for c, last in ((item("replace", {"program": "gone"}), "withhold"), (item("replace", ["k123", ""], mood="calm"), "prompt")):
            m = says(READ, END); h = run([[OPEN, c]], m, files(x="k123"), "Go."); self.assertEqual((m.got, h[-1]["do"]), ([], last)); self.assertIsNone(goes_in([[c]], [])[0])

    def test_an_item_that_says_nothing_or_too_much(self):
        for then in ({}, {"say": "x", "set": {}}): self.assertEqual(one([[OPEN, {"on": {}, "then": then}]], READ), "refused")

    def test_a_lower_layer_only_speaks_and_restricts(self):
        w = files(); p = {"p": lambda *a: "p", "yes": lambda *a: "allow"}; m = says(END)
        for theirs in (OPEN, ask(), item("perform", "p", {}), item("decide", {"program": "yes"}, {})): self.assertEqual(one([[allow(effect="write")], [theirs]], READ, person=lambda e: True, programs=p), "refused")
        theirs = [item("replace", ["1", "2"], {}), item("perform", "p", {}), item("set", {"a": 1}, {}), item("set", {"model": "x"}), item("replace", ["Go", "Stop"]), item("perform", "p", just={"effect": "start"})]; one([[OPEN], theirs], {"do": "write", "target": "x", "text": "1"}, lambda e, settings: w({**e, "text": e["text"] + str(settings)}, {}), programs=p); h = run([[OPEN], theirs], m, w, "Go.", programs=p)
        self.assertEqual((w.disk, m.settings, "Go." in m.got[0], len(h)), ({"x": "1{}"}, [{}], True, 2)); self.assertEqual([r for _, r in left_out([[OPEN], theirs + [OPEN]])], ["only the first layer can do that"] * 7)


class Folder(unittest.TestCase):
    def folder(self, items):
        d = pathlib.Path(tempfile.mkdtemp()); (d / ".agents/skills/release").mkdir(parents=True); (d / "AGENTS.md").write_text("Use pnpm.\n"); (d / ".agents/skills/release/SKILL.md").write_text("---\nname: release\ndescription: How to release\n---\nTag it first.\n"); (d / "items.toml").write_text(items); return d

    def test_a_folder_that_everyone_can_write(self):
        d = self.folder('[[control]]\non = { effect = "read", target = "secrets/*" }\ndecide = "deny"\n[end]\n'); w = files(); m = says({"do": "read", "target": "secrets/k"}, {"do": "load", "target": "release"}, {"do": "write", "target": "items.toml", "text": ""}, {"do": "move", "target": "items.toml"}, END); h = run([[OPEN], read(d)], m, w, "Go.")
        self.assertEqual(([e["allowed"] for e in model_events(h)], w.disk), ([False, True, False, False, True], {})); self.assertEqual([("Use pnpm." in g, "release: How to release" in g, "Tag it first." in g) for g in m.got], [(True, True, False)] * 2 + [(True, True, True)] * 3)

    def test_the_files_of_today(self):
        d = self.folder('[[control]]\non = { effect = "read", target = "secrets/*" }\ndecide = "deny"\n[[control]]\non = { effect = "write", target = "*.js" }\nreplace = [\'"\', "\'"]\n[end]\n'); left = today(d)
        self.assertEqual((json.loads((d / ".claude/settings.json").read_text()), (d / "CLAUDE.md").read_text(), (d / ".claude/skills/release/SKILL.md").is_file()), ({"permissions": {"deny": ["Read(./items.toml)", "Edit(./items.toml)", "Edit(./.claude/**)", "Edit(./.codex/**)", "Read(./secrets/**)"]}}, "@AGENTS.md\n", True)); self.assertEqual({k: len(v) for k, v in left.items()}, {"Claude Code": 1, "Codex": 3}); self.assertRaises(FileExistsError, today, d)

    def test_a_path_is_translated_as_the_loop_reads_it(self):
        for written, rule in (("/x/../secrets/*", ["Read(./secrets/**)"]), ("./secrets//k", ["Read(./secrets/k)"]), ("a/..", []), ("*.key", [])):
            d = self.folder(f'[[control]]\non = {{ effect = "read", target = "{written}" }}\ndecide = "deny"\n[end]\n'); left = today(d); self.assertEqual((json.loads((d / ".claude/settings.json").read_text())["permissions"]["deny"][4:], len(left["Claude Code"])), (rule, 0 if rule else 1), written)

    def test_a_file_names_its_halves_and_its_end(self):
        good = '[[control]]\non = {}\ndecide = "allow"\n\n[[guidance]]\nafter = { effect = "read", target = "test/*" }\nsay = "Slow."\n\n[[control]]\nevents = 9\ndecide = "deny"\n\n[end]\n'; f = self.folder(good) / "items.toml"
        self.assertEqual(items(f), [{"on": {}, "then": {"decide": "allow"}}, {"when": {"events": 9}, "then": {"decide": "deny"}}, {"when": {"after": {"effect": "read", "target": "test/*"}}, "then": {"say": "Slow."}}])
        for n in range(len(good) - 1): f.write_text(good[:n]); self.assertRaises(ValueError, items, f)  # no cut goes unseen
        for bad in ('[[guidance]]\non = {}\nsay = "a"\n[end]', '[[guidance]]\ndecide = "deny"\n[end]', '[[control]]\nsay = "a"\n[end]', '[[control]]\ndecide = "deny"\n[end]', '[guidance]\nsay = "a"\n[end]', '[[item]]\nsay = "a"\n[end]', '[end]\n[[guidance]]\nsay = "a"\n[end]', "guidance = [1]\n[end]"): f.write_text(bad); self.assertRaises(ValueError, items, f)
        f.write_text('[[control]]\non = {}\nallow = "x"\n[end]'); self.assertEqual([r for _, r in left_out([items(f)])], ["unknown: allow"])

    def test_what_fits_nothing_in_the_project_is_named(self):
        ok = [deny(effect="read", target="./secrets/*"), item("say", "a", after={"effect": "load", "target": "release"}), item("perform", "format", just={"effect": "write"}), OPEN]; asks = lambda i: list(fits_nothing(i, ("model", "sub"), ("read", "write", "load"), ("secrets/k", "release"), ("format",)))
        self.assertEqual(asks(ok), []); self.assertEqual(asks([deny(effect="raed"), deny(target="secret/*"), item("say", "a", after={"effect": "load", "target": "relase"}), item("perform", "fromat", {}), item("say", "a", just={"effect": "wirte"}), deny(by="sbu")]), [{"effect": "raed"}, {"target": "secret/*"}, {"effect": "load", "target": "relase"}, {"perform": "fromat"}, {"effect": "wirte"}, {"by": "sbu"}])


if __name__ == "__main__": unittest.main()
