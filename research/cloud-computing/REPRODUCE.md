# Reproduce study 001

Work from `research/cloud-computing` in GAL. The supplied archive also contains the shared typesetting files. The measurements use Python 3.12.3 and Lean 4.36.0 with their standard libraries. No package manager, cloud account, private trace or running service is needed. Use a local environment with no network access.

## Inspect the design

Read [the protocol](PROTOCOL.md) before the results. The first two columns of each machine are available CPU units and GiB. The three decision bits in the [CSV](data/cases-20270101.csv) record a sufficient whole-cloud sum, a sufficient eligible sum and the existence of a feasible machine, respectively. A one is a pass. The eligibility order is A, B, both. Within a group, B's memory varies fastest, then B's CPU, A's memory and A's CPU.

The assignment lists in the [results](data/results-20270101.json) name the worker for each duration in order, counting workers from zero. The proposed percentage thresholds are inputs chosen for a later field test. They are not measured rates.

## Check the record

```sh
set -eu
out=$(mktemp -d)
sha256sum -c data/protocol-20270101.sha256
lean -DwarningAsError=true formal/Capacity.lean > "$out/proof.log"
grep 'axioms' "$out/proof.log"
python3 -IB reproduce.py "$out/proof.log"
python3 -IB test_study.py
mkdir "$out/fresh"
python3 -IB reproduce.py "$out/proof.log" --output "$out/fresh"
cmp "$out/fresh/cases-20270101.csv" data/cases-20270101.csv
cmp "$out/fresh/results-20270101.json" data/results-20270101.json
```

Inspect the proof log for any unexpected axiom. The checked version uses only Lean's standard `propext`, `Classical.choice` and `Quot.sound`. Lean emits the placement decisions independently. Python compares each decision, recomputes the schedules and checks both generated files. Preserve dated observations. A study with changed definitions needs its own date and record.

| Checked statement | Implementation evidence | Assumption |
|---|---|---|
| `criteria`, `order`, `rename` | Every row in `placements`, the independent arithmetic in `test_independent_counts` | Common units in a complete two-machine snapshot |
| `fragmented`, `localEnough`, `incompatible` | `test_split`, `test_boundary_and_eligibility` and the row comparison | One indivisible request |
| `twoClaims` | `test_two_claims` for pairs of requests against one balance | Claims are serialized by one owner |
| `hold` | `test_stale_release` and the three observations | Each return is confirmed once, with the correct identity |
| `worker`, `fleet` | `batch` checks a capacity bound against every example's optimal finish, including idle workers | One worker per task, fixed gap, integral times |
| `five`, `attain`, `indivisible` | `test_gaps` and `test_indivisible` plus an exhaustive search | All tasks ready together, durations fixed |

The additional tests check duplicate, conflicting, missing and invalid reports. The caller must know which reports share a physical source. The proofs do not establish the accuracy of that mapping, network measurements, synchronization of real claims, stability of a resizing policy or correctness of the Python interpreter.

## Negative control

Use a temporary copy to replace the local placement decision with a sum. The test must fail for admitting the split request.

```sh
set -eu
bad=$(mktemp -d)
cp test_study.py "$bad/"
sed 's/any(fits(free, demand) for free in candidates)/fits(total(candidates), demand)/' study.py > "$bad/study.py"
if python3 -IB "$bad/test_study.py" Claims.test_split > "$bad/test.log" 2>&1
then exit 1
fi
grep 'split capacity admitted' "$bad/test.log"
```

## Typeset

The [layout](../agent-configuration/papers/full.py) uses GAL's mark, Pandoc 3.15, Tectonic 0.17.0 and a populated TeX cache. To rebuild without fetching files, use the following from this directory. The paper is readable as Markdown even without these tools.

```sh
set -eu
doc=$(mktemp -d)
python3 -IB typeset.py > "$doc/cloud-computing.tex"
(cd "$doc" && SOURCE_DATE_EPOCH=1798761600 tectonic -X compile --untrusted --only-cached cloud-computing.tex)
```

## Sources

The keys in [references.bib](references.bib) correspond to the links in the [paper](paper.md) and [supplement](supplement.md). The argument uses `graphene`, `balloon`, `placement` and `cilk`. The comparison also uses `watcher`, `condor`, `tardis`, `backfill`, `resize`, `neon` and `koordinator`. Project documentation can change. The experiments use none of the projects' binaries or data.
