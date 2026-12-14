# Reading the evidence

M17 is a paired experiment. One main record in live-20261214.jsonl is one client request.
An initial record is shared across both test suites. Its compatibility bit refers to v1.
The paths table recomputes both outcomes using the stored expression. A retry has its own assigned suite.
The two pilot records are excluded. The usage fields are the client's token counters.
Paths and controls are branches on the same underlying inputs. Never add their model usage as if they
were separate calls. The original outcomes and receipts are checked by study/verify.py.

M18 reports the ordinal M13 row and neighbor, similarity (cosine on counts of lowercase character
trigrams with boundary spaces), nearest label and the majority baseline. Ties break by source order for
neighbors and lexical order for the majority. The separate routing records use the retained unit text
alone. The 15 omissions follow the filter in study/route_test.py. The second comparison uses the
same subset for both predictors. The reference tiers are proposed interpretations made by AI coders.
The synthetic challenge is a separate task and its labels are hidden from the client.

M19 uses the dynamic enumeration in study/verify.py and the external observations from study/field.py.
The field table keeps agent, case, repository, parser outcome, diff entry count, published resolution
and patch digest. Unknown is kept out of the denominators. All measured inputs are projections.
The original study reports and the sensitivity analysis are rebuilt by check.sh.

## Optional reconstruction

From the E007 directory, use the cache of public files from E003. For each file listed in the M13 sample
the cache must contain its verified SHA-256 followed by .md as the filename. The sheet is third-party
text and should be kept outside this checkout. Use a fresh output directory.

    python3 -IB ../scripts/rule_units.py sheet ../E003-*/data/rules-sample-*.json "$CACHE" > "$OUT/sheet.jsonl"
    python3 -IB study/interpretation.py .. "$OUT/interpretation.csv" "$OUT/sheet.jsonl"
    diff -u data/interpretation-20261214.csv "$OUT/interpretation.csv"
    python3 -IB study/route_test.py .. data/routing-20261214.jsonl "$OUT/sheet.jsonl"

For a new model measurement, inspect the three scripts and their data before choosing a client. These
commands use a signed-in Codex CLI, its subscription and a fresh destination. The routing test supplies
public, filtered instruction specimens to the client. It requires gitleaks. No model is used by check.sh.

    python3 -IB study/measure.py "$OUT/new" "$CACHE" --live --clients codex
    python3 -IB study/translate.py "$OUT/translation.jsonl" --live "$CACHE"
    python3 -IB study/route_test.py .. "$OUT/routing.jsonl" --live "$OUT/sheet.jsonl"

The hashes in study/freeze.sha256, study/challenge.sha256 and study/routing.sha256 identify the files used
for the measurements. These are local integrity checks, without external preregistration.
