# 011. How do instruction files change?

A typical edit preserves most of the preceding document. That observation can coexist
with substantial turnover over a series of edits. Here we measure line retention and
byte counts at fixed repository revisions. The controlled convention changes in
[010](../010-configuration-effectiveness/) ask a different question about client behavior.

[Protocol](PROTOCOL.md) · [Path and link decisions](PATHS.md) ·
[Histories](data/history-20261215.jsonl) · [Summary](data/summary-20261215.json) ·
[Independent readback](data/readback-20261215.jsonl)

## M47. Development histories

We used the 50 root `AGENTS.md` and 50 root `CLAUDE.md` paths from the dated
[E003 frame](../E003-what-are-the-use-cases/). They happen to come from 100 different
repositories. Each window ends at its recorded revision and contains up to 20 path
commits in the order returned by the public API. Seventeen windows reached that cap.
Of 796 returned revisions, 792 yielded a document. Four gaps affected three paths.
Twenty histories had one revision. The primary comparison includes the 77 complete
windows with two or more revisions. It neither joins adjacent edits across a gap nor
interprets a missing response as deletion.

| Unit | Windows | Grew | Shrank | Median change in bytes | Median initial lines retained |
|---|---:|---:|---:|---:|---:|
| `AGENTS.md` endpoints | 37 | 28 | 9 | +578 | 77.78% |
| `CLAUDE.md` endpoints | 40 | 34 | 6 | +1,116 | 80.67% |
| All complete endpoints | 77 | 62 | 15 | +892 | 78.72% |

For every earlier document, remove blank lines and strip whitespace at the edges.
Count repeated lines with their multiplicities. Divide the size of the multiset
intersection by the earlier line count. This permits arbitrary reordering and cannot
detect equivalent wording or identify an obsolete instruction.

Of 688 available adjacent pairs, 525 grew, 146 shrank and 17 kept the same length.
Their median byte change was +136.5 and median retention was 99.07%. One pair was
byte-identical. Both growth and shrinkage occurred within 51 of 100 windows and in
48 of 77 complete multi-revision windows. One path returned twice to earlier exact
content after an intervening change.

### How much depends on weighting?

These [additional analyses](data/weighting-20261215.json) follow inspection of the
primary results. Adjacent comparisons give frequently edited files extra weight.
For each of the 77 paths we therefore compared its own median adjacent retention to
its endpoint retention. With one observation per path, the medians were 97.87% and
78.72% respectively. Endpoint retention was lower on 63 paths, equal on 13 and higher
on one. The median within-path difference was −12.39 percentage points. Among the 66
paths with three or more revisions, 63 had lower retention over the full window.

Pooling initial lines instead gives 5,267 of 8,405 retained (62.67%). Including the
three paths with complete endpoints but internal gaps gives 64 increases in 80 windows
and median retention of 77.78%. Among 61 complete multiple-revision windows below
the cap the corresponding median was 78.72%. Excluding every window with a link
discrepancy leaves 71 and a median of 80.00%. These calculations weight paths, edits
or lines differently. They give no estimate of change per week or year.

## Tree structure and position

Ninety-nine endpoint trees were complete. One recursive response was truncated and
excluded. The complete trees contained 135 ordinary `AGENTS.md` files in 64 projects,
83 ordinary `CLAUDE.md` files in 59 and no ordinary `AGENTS.override.md`. In 23 trees
at least one directory contained more than one of the names. Thirty-five directories
did so. Nine trees contained the 71 ordinary `AGENTS.md` files beneath another ordinary
file of that name. The longest chain contained five.

For each ordinary `AGENTS.md`, sum its bytes and the bytes at ancestor sites. Five of
135 [chains](data/chains-20261215.json) in four trees exceeded 32,768 bytes. Four had
an individually long file. One combined 8,637, 9,249 and 15,082 bytes. All three
are below the reference limit, but together exceed it by 200. Scanning individual
file lengths would miss that chain. The [008 boundary probes](../008-behavioral-conformance/)
show that this kind of cumulative limit can matter under the tested Codex defaults.
We did not run a client in these projects.

Across both families, four histories ever exceeded that reference size and two ended
above it. There were 45 above-limit snapshots in four intervals. Available adjacent
pairs had three entries and two exits. The 32 KiB line is a hypothetical comparison
for `CLAUDE.md`. It says nothing about the default behavior of a Claude client.

## Reproduction and scope

Run `bash check.sh` from this directory with Python 3.12. It recomputes the summaries,
checks per-window commitments and performs a separate traversal of the parent indices.
To remeasure from public sources use two private, empty directories outside the checkout
and a GitHub CLI with read access. The calls can consume a substantial API allowance.

```sh
python3 -IB study/history.py fetch "$CACHE"
python3 -IB study/trends.py "$CACHE"
python3 -IB study/readback.py --original "$CACHE"
python3 -IB study/readback.py --fetch "$SECOND_CACHE"
```

The second retrieval independently checked the returned revisions, available endpoint
trees, document digests and line overlaps. It recovered the same 792 documents and
four gaps. The contents API required 12 Git object cross-checks. Eleven identified
differences between path and document bytes and one supplied the original bytes for
a recoded document. The ten paths with a reference discrepancy can miss changes to
the referred document when the path itself is unchanged. The public histories include
digests, revision identifiers, parent relationships and counts. Third-party document
bodies, commit messages and author metadata are excluded.

The frame selects repositories with readable prose at a known endpoint. Earlier revisions
can fall outside the returned window. Path renames, other branches and projects without
qualifying files are outside this design. Nothing here identifies intent, authorship,
task effectiveness or the cause of an edit.
