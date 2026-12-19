# Preregistration: what GAL Runtime can keep as a trade secret, and what publishing does to it

Registered 19 December 2026, before any statute, case or measurement below was read for this study. The commit that adds
this file is the registration. This is research, not legal advice.

## Question

Which of GAL Runtime's information can be protected as a trade secret, what does publishing it do to that protection, and
what must the company do to keep the protection for what stays closed?

## Regimes

The four regimes that apply to GAL Runtime's entities and users:

- United States federal law: the Defend Trade Secrets Act, 18 U.S.C. § 1836 ff., definition in § 1839(3);
- Missouri, the US company's state: the Uniform Trade Secrets Act as enacted, RSMo §§ 417.450–417.467;
- the European Union: Directive (EU) 2016/943, Article 2(1);
- Israel: the Commercial Torts Law, 5759-1999, section 5.

TRIPS Article 39(2) is read as the treaty baseline.

## Hypotheses

**H1 (one definition).** All four regimes require the same three elements:
1. the information is not generally known or readily accessible;
2. it has value because it is secret;
3. its holder takes reasonable measures to keep it secret.

Supported if the statute text shows all three in 4 of 4 regimes.

**H2 (publishing ends it).** In all four regimes, information that is generally known or readily accessible cannot be a trade
secret, so publishing it under an open licence ends protection for what was published, permanently. Supported if 4 of 4.

**H3 (GAL's measures).** These are measured on the closed monorepo and the company's access configuration on the
measurement date:
- *H3a:* at least one secrecy measure is in place: private repositories, a secret store, or per-role read access.
- *H3b:* no register exists that names which items are trade secrets and why.

Supported if H3a holds and H3b counts 0 designated items.

**H4 (formal).** In Lean 4, without `sorry`:
- an item that is published is not secret;
- an item designated secret is never published without a recorded release;
- every designated item is readable only by roles on its need-to-know list.

The reference implementation's tests assert each. A mutation of each must fail its test.

## Not tested

Litigation outcomes, damages, and any jurisdiction other than the four above. Counsel should review before anyone relies on
this study in a dispute.
