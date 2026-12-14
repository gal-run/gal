# Codebook: what would make a judged rule exact (M15, question E005)

The unit is one rule from question E003's measurement M13 that both settles on something a mechanism can see (form
`S`, `B` or `P`; object `C`, `F`, `A`, `H` or `U`) and needs judgement to decide (decision `J`). The row gives the rule
and the headings above it. Code it from the rule and its headings alone.

A judged rule leaves something for a reader to decide. The question for every row:

> What would its author have to add so that a program (a pattern, a path list, a parser, a linter, a test, a
> count) could decide it, without changing what the rule asks?

## Codes

| Code | What the rule leaves to judgement | Examples |
|---|---|---|
| `quantity` | a number: a size, a count, a duration, a frequency or a threshold. Stating the number makes the rule exact | "Keep functions small", "Avoid long-running builds", "Commit often", "Keep the summary short" |
| `extent` | a set it names by description: which files, commands, cases, changes or labels it covers. Listing or marking the set (a path list, a label, a pattern, a list of commands) makes the rule exact | "Do not edit generated files", "Document breaking changes", "Type all API responses", "Run the relevant tests" |
| `quality` | a property of meaning, quality or intent, which no number or list captures without changing what the rule asks | "Use clear names", "Prefer readability over cleverness", "Write idiomatic code", "Keep changes minimal and focused" |

A rule with more than one judged part takes the code of its hardest part: `quality` over `extent` over `quantity`. It
becomes exact only when every part can.

A rule that some tool already decides once configured (a linter rule for "no magic numbers", a formatter for a style)
is coded by what its author would have to add: usually the tool and its setting, which is `extent`.

## Fields

Coder B answers one line per row: `row<TAB>code`. Coder A's file adds a note.

## Process

1. Coder A codes every row.
2. Coder B codes every row blind to coder A. Agreement is Cohen's kappa.
3. Disagreements are settled by reading the rule and its headings again; the settled code and the reason go into the
   coded file.
