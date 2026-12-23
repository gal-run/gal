"""The counters on made-up cases with known answers, and deliberate breaks that must change one."""
import count as c

BANS = {"Never edit `src/gen`.": 1, "Do not commit secrets to the repository.": 1, "- Don't run the deploy command.": 1, "You must not push to main.": 1, "NEVER force-push to any branch.": 1,
        "Use tabs.": 0, "Run the tests before you commit.": 0, "Never be rude.": 0, "This does not change anything.": 0, "```\nnever delete `src/a.py`\n```": 0, "Do not use issue-style brackets in titles.": 0, "Never run `npm publish`.": 1, "Do not edit generated files.": 1, "NEVER use `any`.": 0, "Keep functions short.": 0}
P = "Every service answers within two hundred milliseconds, measured at the gateway and not at the client."
Q = P.replace("two hundred", "three hundred")


def project(settings):
    return {"texts": {".claude/settings.json": settings}, "root": []}


def org(*texts):
    return {"projects": [{"name": f"p{i}", "files": {"AGENTS.md": str(i)}} for i in range(len(texts))], "texts": {str(i): t for i, t in enumerate(texts)}}


def check():
    for text, n in BANS.items():
        assert bool(c.bans(text)) == bool(n), text
    assert c.has_control(project('{"permissions":{"deny":["Read(x)"]}}')) and c.has_control(project('{"hooks":{"PreToolUse":[]}}')) and c.has_control(project('{"sandbox":{"enabled":true}}'))
    assert not c.has_control(project('{"permissions":{"allow":["Bash"]}}')) and not c.has_control(project("")) and not c.has_control(project("not json")) and not c.has_control(project("[]"))
    same, near, far = c.organisation(org(P, "# A\n\n- " + P)), c.organisation(org(P, Q)), c.organisation(org(P, "Something else entirely, long enough to count as a block of its own in this test."))
    assert (same["shared"], same["drifted"]) == (1, 0) and (near["shared"], near["drifted"]) == (0, 1) and (far["shared"], far["drifted"]) == (0, 0)
    assert c.organisation(org("Too short.", "Too short."))["shared"] == 0


def must_fail(name, value):
    kept = getattr(c, name)
    setattr(c, name, value)
    try:
        check()
    except AssertionError:
        return
    finally:
        setattr(c, name, kept)
    raise SystemExit(f"breaking {name} changed no answer")


check()
must_fail("lines", lambda t: t.split("\n"))                          # reads code blocks as text
must_fail("alike", lambda a, b: False)                               # sees no drift
must_fail("alike", lambda a, b: True)                                # calls everything drift
must_fail("has_control", lambda p: bool(p["texts"][".claude/settings.json"]))   # counts any settings file
must_fail("blocks", lambda t: {t})                                   # compares whole files
print("counters: 15 lines, 7 settings files, 4 organisations as expected; 5 deliberate breaks each fail")
