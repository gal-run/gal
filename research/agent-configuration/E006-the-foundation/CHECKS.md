# Reproducing the placement and release checks

From the programme directory, with Python 3.11 or later, run

```sh
python3 -IB scripts/place_rules.py | diff - E006-the-foundation/data/placement-20261214.tsv
python3 -IB scripts/test_place_rules.py
python3 -IB E006-the-foundation/reference/test_enforce.py
```

The [table](data/placement-20261214.tsv) counts each rule once per agent. The first three columns are disjoint
counts of available points. The last counts guidance, which needs no point. The calculation joins the settled
M13 and M15 codes by row and looks up M14 and M11 points with the corrected default caps. It follows E004 in
treating files as deliverables and counting a separately protected merge. A merge cannot give a guarantee at an
earlier turn end. To model the turn alone, omit the host. The counts assume a candidate point works as documented,
including where a cap has yet to be established. They are upper bounds on what these placements support.

For a particular rule, put this example in a temporary TOML file.

```toml
[[rule]]
id = "reply"
text = "Omit the draft marker from the final reply."
object = "reply"
settles = "handover"
check = { kind = "absent", paths = "-", pattern = "DRAFT" }
```

Run `python3 -IB scripts/place_rules.py /tmp/example.toml --agent V1 --settings protected`.
Expect failure because V1's default cap removes its end gate. V2 has a candidate point. Supplying
`--settings reachable` or omitting the assessment rejects even that placement. The assessment is an input from
the operator about all paths to the mechanism, including the settings and receipts. The checker cannot attest
to operating system isolation. The tool reports feasibility only. The reference compiler models a subset of
these points and runs trusted commands. Use only reviewed documents in isolated research workspaces.

Pass the final grid and each final cap series as positional JSON paths to
`python3 -IB scripts/audit_release.py`. The audit checks that the planned cells appear exactly once and
recomputes handover status from the recorded exit, result and file evidence. It cannot independently reconstruct
a deleted workspace. [The retry proof](formal/) explains why seeing a refusal below the limit is inconclusive.
