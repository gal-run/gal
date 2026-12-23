# Trade secrets: what keeping one requires, and what publishing does to it

**003 • GAL Research, company • 19 December 2026** · [Preregistration](prereg.md) · [Contract](SPEC.md) · [Proofs](formal/Secret.lean) · [Reference](reference/register.py) · [Paper](paper/003.pdf)

A company that publishes by default still keeps some things back. Some of them are trade secrets: information worth
something because competitors do not have it. This study reads the law of trade secrets in the four regimes that
matter to GAL Runtime, asks what it takes to keep one, and checks what the company does today. *It is research, not
legal advice.*

## Answer

**The four regimes agree on one definition, and publication ends protection in all of them.** Information is a
trade secret only while it is not generally known, has value because it is secret, and is the subject of reasonable
measures to keep it secret. GAL Runtime has the measures (private repositories, a secrets store) but no register of
what it treats as a trade secret, so it could not show today which items those measures are for.

The fix is small and fits an open-by-default company: **name trade secrets instead of assuming them.** An item is a
trade secret only while it has a register entry with an owner, a reason, a review date and a need-to-know list, and
only those people can read it. Each reviewed batch of work re-checks the register; anything released moves to the
open side ([`VALUES.md`](../../../VALUES.md), "Trade secrets are named, not assumed", from study 001). Most of what the company keeps closed is
not a trade secret at all but a credential, personal data or customer data, which other rules protect.

## Results

| Hypothesis | Registered test | Result |
|---|---|---|
| H1 one definition | the three elements appear in 4 of 4 regimes | **Supported: 4 of 4**, and in the TRIPS baseline. ([regimes](data/regimes-20261219.json)) |
| H2 publication ends it | publication defeats protection in 4 of 4 | **Supported: 4 of 4.** Each regime's first element is "not generally known"; the US Supreme Court says so directly. |
| H3a measures exist | at least 1 secrecy measure in place | **Supported.** All 3 repositories on the company's forge are private; 37 folders of the closed tree integrate the secrets store. ([measurements](data/measurements-20261219.json)) |
| H3b no register | 0 trade-secret registers | **Supported: 0.** 1,346 policy and documentation files searched. 4 use the phrase "trade secret"; none designates an item. |
| H4 the register works | Lean proofs, no placeholders | **Proved.** 6 theorems; 4 mutations rejected. ([record](data/proofs-20261219.txt)) |

### The definitions, side by side

| Regime | Not generally known | Value from secrecy | Reasonable measures |
|---|---|---|---|
| US federal, 18 U.S.C. § 1839(3) | (B) "not being generally known to, and not being readily ascertainable through proper means by, another person" | (B) "derives independent economic value, actual or potential" | (A) "the owner thereof has taken reasonable measures to keep such information secret" |
| Missouri, RSMo § 417.453(4) | (a) "not being generally known to, and not being readily ascertainable by proper means by other persons" | (a) "Derives independent economic value, actual or potential" | (b) "the subject of efforts that are reasonable under the circumstances to maintain its secrecy" |
| EU, Directive 2016/943 Art. 2(1) | (a) "not ... generally known among or readily accessible to persons within the circles that normally deal with the kind of information" | (b) "has commercial value because it is secret" | (c) "subject to reasonable steps under the circumstances ... to keep it secret" |
| Israel, Commercial Torts Law § 5 | "שאינו נחלת הרבים ושאינו ניתן לגילוי כדין בנקל על ידי אחרים" (not public knowledge *and* not readily and lawfully discoverable by others) | "אשר סודיותו מקנה לבעליו יתרון עסקי על פני מתחריו" (whose secrecy gives its owner a business advantage over competitors) | "ובלבד שבעליו נוקט אמצעים סבירים לשמור על סודיותו" (provided its owner takes reasonable measures to keep it secret) |

A translation note: WIPO's English text of the Israeli law joins the first element's two parts with "or". The Hebrew
joins them with "and" (ושאינו). This study quotes the Hebrew.

On publication, *Ruckelshaus v. Monsanto Co.*, 467 U.S. 986 (1984): "Once the data that constitute a trade secret are
disclosed to others, or others are allowed to use those data, the holder of the trade secret has lost his property
interest in the data."

## The register, proved

[`formal/Secret.lean`](formal/Secret.lean) models the shared definition and the register, and proves: publishing
ends a trade secret (`publishing_ends_trade_secret`); nothing the company can do afterwards makes published
information secret again (`no_operation_restores_secrecy`); the batch review never publishes an unreleased
designated item and keeps it a trade secret (`review_never_publishes_a_designated_item`,
`review_keeps_a_designated_secret`); and granting a reader keeps the measures exactly when that reader is on the
need-to-know list (`grant_on_list_keeps_measures`, `grant_off_list_breaks_measures`).

[`reference/register.py`](reference/register.py) implements the register check. Its [tests](reference/tests.py)
map each theorem to assertions and run five negative controls ([record](data/tests-20261219.txt)).

## Limits

This is a reading of statutes and one leading case, not legal advice, and not a survey of how courts in each
regime apply "reasonable measures". The H3 search covers policy and documentation folders of the closed tree by a
fixed rule; a register kept elsewhere would have been missed, which is itself a reason to keep it in one named place.

## Reproduce

`./check.sh` re-runs the proofs, the mutations, the reference tests and the negative controls. The statute texts
are quoted from the saved pages listed with their SHA-256 in [sources](sources.md). The measurements need the closed
tree: `study/measure_secrecy.py CLOSED_REPO CLOSED_COMMIT FORGE_REPOS_JSON`.

## Licence

Text and data under [CC BY 4.0](../LICENSE-TEXT); code under [Apache-2.0](../LICENSE).
