#!/usr/bin/env python3
"""The numbers on this study's page must be those of its data. Each line below is a piece of README.md, made from the data; a changed number is no longer found."""
import collections, json, pathlib

import problems

here = pathlib.Path(__file__).resolve().parent.parent
load = lambda name: json.loads((here / "data" / f"{name}-20261223.json").read_text())
page = (here / "README.md").read_text()
counts, live, hosts = load("counts"), load("managed"), load("hosts")
rows = [s.split("\t") for s in (here / "data/issues-coded-20261223.tsv").read_text().splitlines()[1:]]
found = problems.result(rows)
assert found == load("problems"), "problems-20261223.json is not what the codes give"

want = []
NAMES = {"LOAD": "Not loaded", "ENFORCE": "Not enforced", "OTHER": "Other |", "PORT": "Doesn't move", "FIND": "Can't see", "FOLLOW": "The model doesn't", "CHANGE": "Hard to change", "WRITE": "Hard to write", "SHARE": "Hard to share"}
percent = lambda x: int(100 * x + .5)
for code, name in NAMES.items():
    t = found["table"][code]
    line = next(s for s in page.split("\n") if s.startswith(f"| {name}"))
    assert line.endswith(f"| {percent(t['share'])}% | {percent(t['low'])}–{percent(t['high'])}% | {t['issues']} | {t['trackers']} |"), (line, t)
want += [f"{found['read']} reports", f"{found['about_configuration']} are about configuration"]

reads = collections.Counter((r["cell"], r["channel"]) for r in live["runs"] if r["leaked"])
runs = collections.Counter((r["cell"], r["channel"]) for r in live["runs"])
for cell in sorted({r["cell"] for r in live["runs"]}):
    line = next(s for s in page.split("\n") if s.startswith(f"| {cell} |"))
    shown = [str(reads[cell, c]) if runs[cell, c] else "–" for c in ("file-tool", "shell-python")]
    assert line.endswith(f"| {shown[0]} | {shown[1]} |") and all(runs[cell, c] in (0, 5) for c in ("file-tool", "shell-python")), (line, shown)
controls = [r for r in live["runs"] if r["channel"] == "control"]
assert all(r["control_worked"] for r in controls)
want += [f"two agents {len(live['runs'])} times", f"nine cells, {len(live['runs']) - len(controls)} reads", f"in all {len(controls)} further runs"]

pop, ordi, org, own, size = counts["controls"]["popular"], counts["controls"]["ordinary"], counts["organisations"], counts["owners"], counts["cost"]
bans, held = pop["write_a_ban"] + ordi["write_a_ban"], pop["of_those_with_a_control"] + ordi["of_those_with_a_control"]
want += [f"{pop['write_a_ban']} of {pop['with_instructions']} popular ({percent(pop['write_a_ban'] / pop['with_instructions'])}%)", f"{ordi['write_a_ban']} of {ordi['with_instructions']} ordinary ({percent(ordi['write_a_ban'] / ordi['with_instructions'])}%)",
         f"{held} of {bans} ({percent(held / bans)}%)", f"{bans} of {size['projects']} projects write a ban as text, and {held} of those",
         f"compared {org['drawn']} organisations", f"{org['share_a_block']} of {org['two_or_more_projects_with_files']} ({percent(org['share_a_block'] / org['two_or_more_projects_with_files'])}%)", f"| {org['of_those_drifted']} of {org['share_a_block']} |",
         f"{own['name_an_agent_file']} of {own['with_an_owners_file']} ({percent(own['name_an_agent_file'] / own['with_an_owners_file'])}%)", f"{own['one_owner_for_everything']} more have one owner",
         f"about {round(size['tokens_estimate']['median'], -2):,} tokens", f"{round(size['tokens_estimate']['p90'], -3):,} in one of ten", f"{round(size['tokens_estimate']['largest'], -3):,} at most"]
if "gitlab" in counts:
    g = counts["gitlab"]
    want.append(f"{g['with_agent_files']} of {g['read']} ({percent(g['with_agent_files'] / g['read'])}%)")
assert hosts["commit"] == hosts["github_main"] == hosts["gitea_main"] and len({v for k, v in hosts["report"].items() if k != "command"}) == 1
missing = [w for w in want if w not in page]
assert not missing, missing
assert "@" not in page, "a number is still to be filled in"
print(f"page: {len(want)} numbers in the text, {len(NAMES)} rows of problems and 9 live cells are those of the data")
