# What runs the scheduler?

Cloud Computing study 006 · 0.6.0 · Draft for author review

[Paper with both tables](scheduler.pdf) · [Text](paper.md) · [Protocol](PROTOCOL.md) · [Release-specific source register](data/sources-20270101.md) · [BibTeX](references.bib) · [Raw repetitions](data/trials-20270101.csv)

We inspected one decision site in each of fifteen upstream components, including two decentralized providers. Their languages span Go, Python, C++, Java, C and Rust. One class of system cannot stand in for all the others. Each row in [the observations](observations.json) names the project, family, symbol, responsibility and version. The table is a manual source inspection. The script checks file types, families, release URLs and counts. It cannot independently verify the semantic classification. Tags were read as published and their signatures were not checked. No third-party project was installed or executed.

The local counting programs all agreed with study 005. C++ had the lowest median on every batch. Go fell inside the predeclared factor on every batch. The article explains why Go is the candidate for the complete independent planner and what would disqualify it. The threshold is an engineering preference. The measurement provides no evidence about speed in production.

## Reproduce

Run study 005 first to regenerate the Lean-checked expectations. Then run `sh check.sh` here on Linux with CPython 3.12.3, Go 1.26.12 and GNU C++ 13.3.0. The scripts require no external packages. [measure.py](measure.py) checks 1,134 triples per implementation, separately counts the four large answers, verifies the schedule of saved observations and regenerates the summary. Removing the shared constraint must fail. The order of two state results is immaterial to the triple. The post-study product must check named assignments separately.

To repeat the timing locally, write into a different directory. Times depend on the machine and concurrent activity. Use the archived data when reproducing the paper.

```sh
set -eu
out=$(mktemp -d)
CGO_ENABLED=0 GOTOOLCHAIN=local GO111MODULE=off go build -trimpath -buildvcs=false -o "$out/go-kernel" kernel.go
g++ -O3 -std=c++17 -Wall -Wextra -Werror kernel.cc -o "$out/cpp-kernel"
python3 -IBS measure.py measure "$out/go-kernel" "$out/cpp-kernel" "$out/fresh.csv"
python3 -IBS measure.py report "$out/fresh.csv"
python3 -IBS typeset.py > "$out/scheduler.tex"
(cd "$out" && SOURCE_DATE_EPOCH=1798761600 tectonic -X compile --only-cached --untrusted scheduler.tex)
cmp scheduler.pdf "$out/scheduler.pdf"
```

The last three commands also need [GAL's layout](../../agent-configuration/papers/full.py), the Lua filter, the GAL mark, Pandoc 3.15, Tectonic 0.17.0 and a populated cache. The protocol was committed locally before measuring these programs. Prior Python results and some project languages were known. This is a purposive panel and a small benchmark on one host. Codex helped with inspection, drafting, programs and typesetting.

Code uses [Apache-2.0](../LICENSE). The text and generated data use [CC BY 4.0](../LICENSE-TEXT). Linked projects retain their own terms.
