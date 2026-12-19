# Preregistration: core values that hold for years, and the line between open and secret

Registered 19 December 2026, before any measurement below was taken. The commit that adds this file is the registration;
anything this study reports later is compared against this text, and every departure is listed in the paper.

## Question

What should GAL Runtime's core values be, and where exactly is the line between what the company publishes and what it keeps
secret, written so that both still hold in ten years?

## Corpus

The founder's dated statements of how the company acts or what it holds itself to, from 1 January to 19 December 2026:

1. the company charter (17 November 2026);
2. `MISSION.md`, *The math in between* (13 December 2026);
3. the standing rules in force on 19 December 2026 (agent instructions and their enforcement files), each with its date;
4. the founder's recorded decisions about publication and licensing in 2026, each with its date.

A **statement** is one sentence (or one list item) that prescribes how the company acts or what it holds itself to.
Descriptions of facts, plans with a date, and quotations of others are not statements.

## Codebook (fixed here, before coding)

Each statement gets exactly one theme:

| Theme | Covers |
|---|---|
| Mission | the question the company pursues and why |
| Method | how a result is established: measurement, registration, public data, honesty about what is solved |
| Work | who does the work and how: agents and founder roles, real execution, infrastructure as code |
| Money | how the company pays for itself and what it charges for |
| Openness | what is published, under which licence, and what is kept closed |
| Safety | gates, approvals, and understanding before moving on |

## Hypotheses

**H1 (durability).** Across the dated corpus, no statement coded Mission, Method or Work is reversed (a later statement says
the opposite). Supported if the count of reversals in those three themes is 0.
*Prior observation, disclosed and not tested:* Openness statements changed direction at least twice in 2026 (a closing on
22 July, openings on 10 and 19 December). That is why the test is on the other themes.

**H2 (values that are enforced).** Of the 14 commitments in the charter's "How we work" (8) and `MISSION.md`'s "What you can
hold us to" (6), at least half already have a mechanical enforcement: a hook, a CI check, or a configuration that refuses the
contrary action. Supported if at least 7 of 14 have one, each named by file.

**H3 (a line that lasts).** A rule that mentions only properties of the item itself (and never a date, product, price, vendor,
law or headcount) puts every item in the decision set below into exactly one class: *open*, or *secret* with exactly one
reason. It reproduces every decision in that set. Supported if 100% of the decision set is reproduced and no item gets two
classes. The decision set is the founder's recorded decisions about specific items as of this registration, listed in the
paper with their dates and exact words. No decision made after this registration is added to the set.

## Formal check

The rule is stated in Lean 4. The following must be proved without `sorry`, using only the standard axioms:
- total: every item gets a class;
- deterministic: equal properties give equal classes;
- time-invariant: the class does not depend on a date;
- irreversible publication: an item that has been published is never classed secret again.

Each theorem maps to an assertion in the reference implementation's tests. A deliberate mutation of each guarantee must make
its test fail.

## Output

The paper proposes the core values as one public file, next to `MISSION.md`. The founder decides the final text; the
proposal is what this study supports, not what it decides.

## Not tested

Whether these values improve outcomes. Published work on that question is cited, not re-measured.
