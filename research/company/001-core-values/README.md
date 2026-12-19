# Core values that hold for years, and the line between open and secret

**001 • GAL Research, company • 19 December 2026** · [Preregistration](prereg.md) · [Contract](SPEC.md) · [Proofs](formal/Line.lean) · [Reference](reference/line.py) · [Paper](paper/001.pdf) · [Proposed values](VALUES-proposal.md)

A company that wants to publish its work and also keep a few things secret needs a rule for which is which. If the
rule names products, vendors, laws or dates, it is out of date within a year. This study asks what GAL Runtime's core
values are, whether they are durable, whether they are enforced, and where the line between open and secret should
run so that it still holds in ten years.

## Answer

**Everything is open unless the item itself has one of six reasons to stay closed:** it is a credential; it is
personal data its subject has not chosen to publish; it is customer data or something a customer told us in
confidence; it would help an attacker; we have no right to redistribute it; or it is on the trade-secret register,
with an owner, a reason, a review date and a need-to-know list. The rule looks only at the item. It decides *whether*
an item may be published; a dated release plan may decide *when*. Publication is final.

That rule reproduces all 26 of the founder's recorded item decisions from October to December 2026, after two
refinements of the registered wording that the data forced (below). The values it sits in have not reversed in
the founder's dated record, but only 5 of the 14 commitments are enforced by a mechanism, and none of the 6 public
ones is.

## Setting

Corpus, fixed in the [preregistration](prereg.md): the company charter (17 November 2026), [`MISSION.md`](../../../MISSION.md)
(13 December 2026), the agent rules in force on 19 December 2026, and the founder's recorded decisions about
publishing specific items. The charter is not public: it holds personal details. This study quotes only its
value statements.

## Results

| Hypothesis | Registered test | Result |
|---|---|---|
| H1 durability | 0 reversals in the Mission, Method and Work themes | **Supported.** 22 statements in those themes, 0 reversals. Two are refinements: the mission broadened from dark energy to "the most complex things in the universe", which the charter had allowed for, and a communication rule was narrowed. ([corpus](data/corpus-20261219.json)) |
| H2 enforcement | at least 7 of 14 commitments enforced by a named mechanism | **Not supported: 5 of 14.** Enforced: founder decides, infrastructure as code, real work, measure (read back after a change), own infrastructure. All 5 are in the charter's "How we work". None of the 6 commitments in `MISSION.md` is enforced. ([commitments](data/commitments-20261219.json)) |
| H3 a line that lasts | a property-only rule reproduces 100% of recorded decisions | **Supported after two refinements; 23 of 26 (88%) with the registered wording.** ([decisions](data/decisions-20261219.json)) |

The three misses under the registered wording are why the rule above reads the way it does:

- The founder chose to publish **the founder's own CV, photo and biography**. The registered reason "personal data"
  would have kept them closed. The reason is now *personal data its subject has not chosen to publish*.
- In October the founder approved launch copy but held it until launch day. A property-only rule cannot express "not
  before the launch", and should not: the copy had no reason to stay closed, only a date. The rule now says it decides
  whether, and a release plan decides when.

Openness itself reversed direction several times in 2026: closed on 22 July ("everything's back to being
proprietary"), held for a launch on 19 October, reopened on 15 and 17 November and on 13 and 19 December. That
history was disclosed before the test and is the reason H1 tests the other themes. It is also the strongest argument
for writing the line down as a rule about items rather than as a decision about the company.

## The rule, proved

[`formal/Line.lean`](formal/Line.lean) states the rule in Lean 4 and proves, with no placeholders or added axioms:
every secret verdict names a reason the item has (`secret_is_justified`); an item with no reason is open
(`open_by_default`, `open_iff`); a trade secret needs a designation (`trade_secret_needs_designation`); and a published
item stays open whatever else is true of it (`published_stays_open`, `publish_is_final`). The rule's only argument is
the item, so it cannot depend on a date. Four mutations of these guarantees are each rejected by the checker
([record](data/proofs-20261219.txt)).

[`reference/line.py`](reference/line.py) implements the same rule. Its [tests](reference/tests.py) check each
theorem against all 128 combinations of properties, replay the decision set under both codebooks, and run five
negative controls, each of which must make a named test fail ([record](data/tests-20261219.txt)).

## What this proposes

[`VALUES-proposal.md`](VALUES-proposal.md) is a draft of the core values as one public file next to `MISSION.md`,
with the line above as its openness section and, for each value, the mechanism that enforces it or a note that
nothing does yet. The founder decides the final text.

## Limits

The decision set is small (26 items over ten weeks) and was coded by the same agent that wrote the rule; every coded
item, every excluded candidate and the reason for each exclusion are in the data file so that the coding can be
checked. Two refinements were made after seeing the data and are reported as such. The study does not test whether
values improve outcomes.

## Reproduce

`./check.sh` re-runs the proofs, the mutations, the reference tests and the negative controls, and compares them with
the records. It needs Lean 4.36 (`formal/lean-toolchain`) and Python 3.

## Licence

Text and data under [CC BY 4.0](../LICENSE-TEXT); code under [Apache-2.0](../LICENSE).
