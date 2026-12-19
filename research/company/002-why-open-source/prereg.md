# Preregistration: why GAL Runtime should open source its research and the code built on it

Registered 19 December 2026, before any measurement below was taken. The commit that adds this file is the registration.

## Question

Should GAL Runtime publish its research, and then the code built on that research, as open source, keeping only what must
stay secret ([003](../003-trade-secrets/))? If so, how should publishing work so that the company never maintains two copies of
the same thing?

## Hypotheses

**H1 (two sources cost).** These are measured on the closed monorepo's main and on this repository's main as of the
measurement date.
- *H1a:* at least one file's content (the same Git blob) is present in both trees.
- *H1b:* the code and data in the closed monorepo that exist only to keep licence and provenance boundaries total at least
  1,000 lines. They are selected by the rule fixed in `study/` before it runs: paths naming licences, relicensing or exact-source
  checks, plus the licensing documents.

Supported if both H1a and H1b hold.
*Prior observation, disclosed and not tested:* the monorepo's exact-source checks failed continuously from 26 November to
19 December 2026, after a file move re-added licence notices that an earlier relicensing had removed.

**H2 (closing what was open loses it).** Three registered cases where a vendor moved a widely used open-source project to a
source-available licence:
- Elasticsearch and Kibana (announced January 2021);
- Terraform (announced August 2023);
- Redis (announced March 2024).

Supported if, in all 3, a fork under an open-source licence published a generally available release within 12 months of the
announcement. Dates come from the vendors' announcements and the forks' own release records.

**H3 (the procedure is safe).** A publishing procedure is modelled in Lean 4. It moves an item, never copies it. It refuses an
item with a secrecy reason, and it treats publication as irreversible. The following are proved without `sorry`:
- moving keeps one maintained location per item;
- copying makes two;
- the procedure never publishes an item that has a reason;
- the published set only grows.

The reference implementation's tests assert each theorem. A mutation of each must fail its test.

## Cited, not tested

The value of open-source software to the economy and to firms, and the citation advantage of research that shares its data
and code. The paper quotes the published estimates exactly and does not re-measure them.

## Exclusions

Personal projects of the founder and anything holding personal or health data are out of scope for publication and for
these measurements.
