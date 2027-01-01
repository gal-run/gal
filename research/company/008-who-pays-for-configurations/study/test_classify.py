"""Synthetic projects with known answers and deliberate breaks. Run python3 test_classify.py."""
import classify as c

F, L = 0o100644, c.SYMLINK


def made(root=(), claude=(), cursor=(), github=(), link=(), **texts):
    names = {"agents": "AGENTS.md", "claude_md": "CLAUDE.md", "inner": ".claude/CLAUDE.md", "settings": ".claude/settings.json"}
    t = {names[k]: v for k, v in texts.items()}
    mode = lambda ns: {n: (L if n in link else F) for n in ns}
    return {"root": mode(root), "claude": mode(claude), "cursor": mode(cursor), "github": mode(github), "texts": t}


DENY = '{"permissions": {"deny": ["Read(./.env)"]}%s}'
CASES = [
    ("no agent files", made(root=["README.md", "src"], github=["workflows"]), dict(families=[], left_out=None, pair=None, deny=None)),
    ("uninspected folder only", made(github=["instructions"]), dict(families=[], files=[], left_out=None)),
    ("folder beside settings", made(claude=["settings.json"], github=["instructions"]), dict(families=["claude"], files=[], left_out=27)),
    ("folder beside Copilot file", made(github=["instructions", "copilot-instructions.md"]),
     dict(families=["copilot"], files=[".github/copilot-instructions.md"], left_out=24)),
    ("one shared file", made(root=["AGENTS.md", ".agents"], agents="x"), dict(families=["shared"], left_out=2, pair=None)),
    ("Claude Code only", made(root=["CLAUDE.md"], claude_md="x"), dict(families=["claude"], left_out=13, pair=None)),
    ("nested Claude", made(claude=["CLAUDE.md"]), dict(files=[".claude/CLAUDE.md"], left_out=25)),
    ("both Claude paths", made(root=["CLAUDE.md"], claude=["CLAUDE.md"]),
     dict(files=["CLAUDE.md", ".claude/CLAUDE.md"], left_out=13)),
    ("nested beside AGENTS", made(root=["AGENTS.md"], claude=["CLAUDE.md"]), dict(left_out=2)),
    ("a link", made(root=["AGENTS.md", "CLAUDE.md"], link=["CLAUDE.md"], agents="x", claude_md="AGENTS.md"), dict(families=["claude", "shared"], left_out=2, pair="link")),
    ("the same text", made(root=["AGENTS.md", "CLAUDE.md"], agents="a  b\n", claude_md="a b"), dict(pair="same")),
    ("an import", made(root=["AGENTS.md", "CLAUDE.md"], agents="x", claude_md="@AGENTS.md\n"), dict(pair="names")),
    ("empty root", made(root=["AGENTS.md", "CLAUDE.md"], agents="", claude_md=""), dict(pair="same")),
    ("empty root takes priority", made(root=["AGENTS.md", "CLAUDE.md"], claude=["CLAUDE.md"],
                                       agents="text", claude_md="", inner="text"), dict(pair="two")),
    ("unused nested link", dict(made(root=["AGENTS.md", "CLAUDE.md"], agents="a", claude_md="b", inner="a"),
                                claude={"CLAUDE.md": L}), dict(pair="two")),
    ("empty nested", made(root=["AGENTS.md"], claude=["CLAUDE.md"], agents="x", inner=""), dict(pair="two")),
    ("two texts", made(root=["AGENTS.md"], claude=["CLAUDE.md"], agents="use tabs", inner="use spaces"), dict(families=["claude", "shared"], pair="two")),
    ("Cursor and Copilot", made(root=[".cursorrules"], cursor=["a.mdc"], github=["copilot-instructions.md"]), dict(families=["copilot", "cursor"], left_out=19)),
    ("a deny without the sandbox", made(claude=["settings.json"], settings=DENY % ""), dict(families=["claude"], left_out=27, deny="no sandbox")),
    ("skills alone", made(root=[".agents"]), dict(left_out=27, files=[])),
    ("a deny with it", made(claude=["settings.json"], settings=DENY % ', "sandbox": {"enabled": true}'), dict(deny="sandbox")),
]


def wrong():
    return [name for name, project, want in CASES if any(c.classify(project)[k] != v for k, v in want.items())]


def broken(name, value):
    old = getattr(c, name)
    setattr(c, name, value)
    try:
        return wrong()
    finally:
        setattr(c, name, old)


if __name__ == "__main__":
    import count
    import parts
    folders = [made(github=["instructions"]), made(github=["instructions"], root=[".mcp.json"]),
               made(github=["instructions", "copilot-instructions.md"]),
               made(github=["instructions"], root=["AGENTS.md"]), made(github=["instructions"], root=[".agents"])]
    audited = count.tally(folders)
    assert audited["scope_audit"] == {"projects": 5, "markers": 5, "without_file": 4, "membership_unknown": 2,
                                     "unknown_with_mcp": 1, "nested": 0, "nested_without_root": 0, "observed": 3,
                                     "h1": 2, "h3": 2, "possible_h1_gains": 1, "possible_h3_losses": 2}
    assert audited["bounds"] == {"eligible": [3, 5], "H1_two_or_more_agents": [count.share(2, 5), count.share(5, 5)],
                                 "H3_five_or_more_left_out": [count.share(0, 5), count.share(4, 5)]}
    assert count.tally([])["bounds"]["eligible"] == [0, 0]
    assert count.tally(folders[:1])["bounds"]["H1_two_or_more_agents"] == [count.share(0, 1), count.share(1, 1)]
    assert c.classify(folders[0])["uninspected_instructions"]
    assert audited["H1_two_or_more_agents"] == audited["H3_five_or_more_left_out"] == count.share(2, 3)
    assert audited["families"]["copilot"] == count.share(1, 3)
    assert parts.tally(folders)["with_agent_files"] == 3
    # A short linked file can contain its own instructions. Either member can name the other.
    def linked(text):
        return made(root=["AGENTS.md", "CLAUDE.md"], agents="See CLAUDE.md", claude_md=text)

    short = made(root=["AGENTS.md", "CLAUDE.md"], agents="Run tests", claude_md="@AGENTS.md\nKeep backups.")
    cases = [short, linked("x" * 199), linked("x" * 200), linked("x" * 201),
             linked("x" * 197 + "    \n y"), linked(""), made(), made(root=["AGENTS.md"])]
    assert parts.tally(cases)["names"] == {"claude_under_200": 4, "claude_200_or_more": 2}, "report length only"
    assert parts.tally([])["names"] == {"claude_under_200": 0, "claude_200_or_more": 0}
    assert count.tally(cases)["pairs"] == {"names": 6}

    projects = [made(), made(claude=["settings.json"]), made(root=["AGENTS.md"]), made(root=["CLAUDE.md"])]
    totals = count.tally(projects)
    h1 = "H1_two_or_more_agents"
    assert totals[h1] == {"n": 2, "of": 3, "percent": 66.7}, "H1 must count documented readers"
    assert count.tally([made()])[h1] == {"n": 0, "of": 0, "percent": None}
    assert count.tally([made(root=[".agents", ".gemini"])])[h1]["n"] == 0
    assert count.tally([made(root=["AGENTS.md", ".agents"])])[h1]["n"] == 1
    # A project can have two files with the same single reader. Count that reader once.
    from unittest.mock import patch
    both = made(root=["AGENTS.md", "CLAUDE.md"])
    with patch.dict(c.READS, {"AGENTS.md": {"a"}, "CLAUDE.md": {"a"}}):
        assert count.tally([both])[h1]["n"] == 0
        c.READS["CLAUDE.md"] = {"b"}
        assert count.tally([both])[h1]["n"] == 1
    assert totals["H3_five_or_more_left_out"] == {"n": 2, "of": 3, "percent": 66.7}, "wrong H3 denominator"
    assert totals["left_out_median"] == 13
    assert count.tally([made()])["H3_five_or_more_left_out"] == {"n": 0, "of": 0, "percent": None}
    assert wrong() == [], wrong()
    assert broken("SYMLINK", -1) == ["a link"]
    assert broken("plain", lambda t: t) == ["the same text"]
    assert broken("READS", {**c.READS, "CLAUDE.md": c.READS_AGENTS}) == ["Claude Code only", "both Claude paths"]
    assert broken("deny", lambda p: "no sandbox") != []
    assert broken("SHARED", {"AGENTS.md"}) == ["skills alone"]
    assert broken("OTHER", c.OTHER | {".agents"}) == ["one shared file"]
    import re
    real = re.search
    c.re = type("no_import", (), {"sub": staticmethod(re.sub), "search": staticmethod(lambda *a: None), "I": re.I})
    assert wrong() == ["an import"], wrong()
    c.re = re
    import collect
    old = {"isFork": False, "isArchived": False, "pushedAt": "2026-12-02T00:00:00Z"}
    assert collect.kept(old) and not any(collect.kept({**old, **no}) for no in ({"isFork": True}, {"isArchived": True}, {"pushedAt": "2026-11-30T00:00:00Z"}))
    print(f"ok: {len(CASES)} projects, 7 breaks caught")
