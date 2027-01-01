# When can a scheduler act alone?

[Paper 0.4.0](rights.pdf) · [Text and primary sources](paper.md) · [Protocol](PROTOCOL.md) · [Summary](data/summary-20270101.json) · [Cases](data/cases-20270101.csv) · [Forty-place comparison](data/frontier-20270101.csv)

This study concerns **decentralized admission in a distributed system**. A local promise is binding, no messages arrive during the period, and separate queues may hit all their peaks at once. The result changes if claims can be coordinated, requests redirected or the set of possible demands restricted.

## Reproduction

From this directory run `sh check.sh` with Lean 4.36.0, Python 3.12.3, a POSIX shell and GNU core utilities. No external Python packages or network access are required. The check pins the protocol, checks the [formal specification](Rights.lean), rejects unexpected axioms, verifies every dated file, runs [independent tests](test_quotas.py) and demands two specific failures in isolation. The design was recorded locally before measurement without a third-party timestamp.

```sh
set -eu
out=$(mktemp -d)
lean -j 1 -DwarningAsError=true Rights.lean > "$out/spec"
python3 -IBS experiment004.py "$out/spec" "$out/generated"
diff -r data "$out/generated"
python3 -IBS typeset.py > "$out/rights.tex"
(cd "$out" && SOURCE_DATE_EPOCH=1798761600 tectonic -X compile --only-cached --untrusted rights.tex)
cmp rights.pdf "$out/rights.pdf"
```

The last three commands use [the shared layout](../../agent-configuration/papers/full.py), Pandoc 3.15, Tectonic 0.17.0 and the populated TeX cache. The PDF includes six linked sources. Rendering may vary across environments.

## Proof and implementation

[quotas.py](quotas.py) contains the independent implementation. [experiment004.py](experiment004.py) enumerates bursts directly, checks that the returned witness attains the guarantee and compares it to the formal result. Slash-separated vectors follow scheduler order. The serialized reference has full knowledge and zero coordination cost.

| Lean result | Assumptions and executable assertions |
|---|---|
| `simultaneous`, `dominated` | Deterministic local responses with attainable maxima and jointly possible inputs. `all_rules` checks the full product and dominance for every rule pair through capacity three. `test_nonmonotone` catches use of the value at peak in place of the maximum. |
| `conserved`, `overlap`, `concentrated` | Nonnegative, disjoint rights. `test_burst`, `test_last_place` and `test_refuse_duplicates` check concurrent local offers and zero service. `all_rules` checks concentrated bursts at every safe rule pair. |
| `lower`, `attained` | Two peak bounds at most capacity, a reachable full burst and full quota split. `check` compares each two-scheduler case to Lean, the subset rule and the direct minimum. It also checks a legal witness, including the zero-capacity reference. |
| `bestSplit`, `balanced`, `forty` | Unrestricted full bursts for two peers or the specified forty-place experiment. `trial` compares all common peaks, quota choices and splits of demand with the checked optimum. `test_common_peak` preserves the thresholds. |

The scripts require separate failures when ignoring one scheduler and when admitting a quota total one above capacity. Lean uses only propositional extensionality, classical choice and quotient soundness or no axioms. The general subset result is argued in the paper. The three-scheduler check is finite. Neither proves production behavior. Identity, clock alignment, queue state and the absence of duplicate assignments need separate evidence.

Draft for author review with AI assistance. [Apache-2.0](../LICENSE) covers code and [CC BY 4.0](../LICENSE-TEXT) covers text, figures and data.
