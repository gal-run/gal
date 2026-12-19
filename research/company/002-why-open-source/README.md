# Why open source? One source of code, not two

**002 • GAL Research, company • 19 December 2026** · [Preregistration](prereg.md) · [Contract](SPEC.md) · [Proofs](formal/Publish.lean) · [Reference](reference/publish.py) · [Paper](paper/002.pdf)

GAL Runtime keeps a closed monorepo and publishes research in an open one. Every time something is published by
copying it, the company gets a second copy to keep in step with the first. This study asks why a company like this
one should open source at all, what keeping two trees costs, and how to publish without ending up maintaining the
same thing twice.

## Answer

**Open source by moving, not copying.** A move leaves one maintained copy; a copy leaves two
(`move_keeps_single_source`, `copy_makes_two_sources`). Publish only what has no reason to stay closed
([study 003](../003-trade-secrets/)), review it first because publication cannot be undone (`publication_is_irreversible`),
and then retire the closed copy. Over time, more of the closed tree should be moved out than kept in step.

Closing an open project does not take it back. In all three recent cases where a company moved a widely used open
project to a more restrictive licence, the community shipped an open fork within six months.

## Results

| Hypothesis | Registered test | Result |
|---|---|---|
| H1a two trees share bytes | at least 1 identical file in both trees | **Supported: 5** identical files in both trees. 2 are licence texts. The other 3 are the logo, a Terraform lock file and the Lean toolchain pin, which appears in 9 places in the open tree. ([measurements](data/measurements-20261219.json)) |
| H1b keeping them apart costs code | at least 1,000 lines of boundary machinery | **Supported: 52,838 lines in 62 files.** 19 scripts (4,857 lines) and 15 tests (2,403) check licences, exact sources, import isolation and provenance; 28 documents (45,578) index them. |
| H2 closing does not close | 3 of 3 relicensed projects get an open fork with a general release within 12 months | **Supported: 3 of 3.** ([forks](data/forks-20261219.json)) |
| H3 move, don't copy | Lean proofs, no placeholders | **Proved.** 6 theorems; 4 mutations rejected. ([record](data/proofs-20261219.txt)) |

| Relicensed project | Licence change announced | Open fork | First general release | Days |
|---|---|---|---|---|
| Elasticsearch | 14 January 2021 | OpenSearch | 1.0.0, 13 July 2021 | 180 |
| Terraform | 10 August 2023 | OpenTofu | 1.6.0, 10 January 2024 | 153 |
| Redis | 20 March 2024 | Valkey | 7.2.5, 16 April 2024 | 27 |

*Disclosed before measuring and not tested:* the closed tree's exact-source checks were failing from 26 November to
19 December. Boundary machinery is not only large; it breaks.

## Why open source at all

The economics are well studied. In most US manufacturing industries, firms rely on secrecy and lead time more than
on patents to profit from an invention (Cohen, Nelson and Walsh 2000). Firms that build on open code reveal
selectively, publishing some of their work and keeping some (Henkel 2006, on embedded Linux), and companies take
part in open source for reasons an economist can model (Lerner and Tirole 2002). For research,
openness has a measured return: papers whose data sit in a public repository receive 9% more citations (95% CI 5%
to 13%; Piwowar and Vision 2013), and papers that link their data receive up to 25.36% more (Colavizza et al. 2020).

For this company the deciding argument is different and local: its mission and its research commitments are
public ([`MISSION.md`](../../../MISSION.md): "Open"), and every closed copy of public work is a second source that
the measurements above show costs code to maintain and breaks.

## Limits

H1 measures one company's two trees on one day. H2 covers the three cases named in the preregistration; it shows
that forks happened, not how well they did afterwards.
The proofs cover a model of places and publications, not the real repositories.

## Reproduce

`./check.sh` re-runs the proofs, the mutations, the reference tests and the negative controls. The measurements need
the closed tree: `study/measure_two_sources.py CLOSED_REPO CLOSED_COMMIT OPEN_REPO OPEN_COMMIT`. The fork dates come
from each fork's public release list and the announcements cited in [sources](sources.md).

## Licence

Text and data under [CC BY 4.0](../LICENSE-TEXT); code under [Apache-2.0](../LICENSE).
