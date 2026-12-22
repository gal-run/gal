# Sources

Read **after** the preregistration was committed (`prereg.md` says so). No threshold or hypothesis in it comes from any source below. The
"read" column is the honest depth: **abstract** means the abstract or a search-result excerpt of the paper, not its full text; nothing in the
paper cites a number from a source beyond what that depth shows. Read on 20 December 2026. The kernel's own onboarding documents are listed in
study 004's `sources.md`.

## Newcomers' barriers and what projects write down

| Source | Read | What it says that matters here |
|---|---|---|
| I. Steinmacher, M. A. Graciotto Silva, M. A. Gerosa, D. F. Redmiles, "A systematic literature review on the barriers faced by newcomers to open source software projects", *Information and Software Technology*, 2015 (journal) and the IFIP OSS 2014 conference version "Barriers faced by newcomers to open source projects: a systematic review" | abstract | The review retrieved 291 studies from four digital libraries; the conference version, on 21 studies, groups the barriers in five categories: social interactions, finding a way to start, documentation problems, code issues, newcomers' knowledge. The nine artifacts of M1 are, in these terms, what a project writes down against the second and third. |
| GitHub, *Open Source Survey 2017*, opensourcesurvey.org/2017 (5,500 randomly sampled respondents from over 3,800 repositories, and over 500 from other platforms); a summary analysis is arXiv:1706.02777 | secondary coverage (SD Times, InfoQ, TNW) and the survey site's listing; the question wording was **not** confirmed | Incomplete or confusing documentation is reported as the most frequent problem, by 93% of respondents (the 93% is quoted by SD Times; InfoQ says "over 90%"). |
| "The Introduction of README and CONTRIBUTING Files in Open Source Software Development", arXiv:2502.18440 (2025) | abstract | On 714 CONTRIBUTING files in Debian-packaged projects: projects neither write these files as prevailing advice says nor in a way consistent with a causal effect on growth or contribution activity. |
| "From First Patch to Long-Term Contributor: Evaluating Onboarding Recommendations for OSS Newcomers", arXiv:2407.04159 | abstract | On 1,155 GitHub projects and five Gerrit projects: four recommendations correlate positively with the acceptance of a newcomer's first patch in most contexts, four depend on context, four correlate negatively for most projects. |
| Tourani, Adams, Serebrenik, "Code of conduct in open source projects", SANER 2017 | title and abstract excerpt | Described as the first empirical study of codes of conduct in open-source projects; eleven are in common use. |
| "Beyond Adoption" (ICSE 2026), on codes of conduct | abstract excerpt | Adopting a code of conduct is followed by a short-term rise in existing contributors' disengagement and very limited effects on long-term disengagement. |

## Newcomers who come back

| Source | Read | What it says that matters here |
|---|---|---|
| Pinto et al., 2016, as cited in arXiv:2601.23142 | **only as cited** | Nearly half of contributors make a single contribution and never return. The measure differs from M3b (a second commit within a year of the first), so the two numbers are not compared. |
| "Do Good, Stay Longer? Temporal Patterns and Predictors of Newcomer-to-Core Transitions in Conventional OSS and OSS4SG", arXiv:2601.23142 (2026, preprint) | abstract | Most newcomers become inactive after their first contributions. |
| Ouf and Guizani, "Same Project, Different Start: How Contribution Events Shape Activity and Retention in Open Source", arXiv:2604.22120 (2026, preprint) | abstract | A matched cohort of 2,001 event-based and 2,001 other contributors in 330 projects: event contributors more often became core (12.1% against 9.6%) and stayed longer (median 8.2 against 4.8 months); a newcomer's first 12 weeks strongly indicate the trajectory. |
| Lee, "One-Time Contributors to FLOSS", ACM 2018 (DOI 10.1145/3178315.3178327) | title and abstract excerpt | Proposes to study one-time contributors as a group of their own. |
| Alderliesten and Zaidman, "An Initial Exploration of the 'Good First Issue' Label for Newcomer Developers", 2021 (TU Delft) | abstract excerpt | 4,792 issues carried the label or an equivalent, 1.5% of all issues; a recurring complaint was that labelled tasks may not match real open-source work. |
| Huang et al., "Characterizing and predicting good first issues", ESEM 2021; Hao et al., arXiv:2603.27136; Hoshikawa et al., arXiv:2604.27532 | titles and abstract excerpts only | On the label's use, its prediction and newcomer retention; no number is taken from them. |

## How the results sit next to them

The paper (to come) says this in full; here is the short form, so that no reader mistakes agreement for confirmation.
- **H3** (a median of 30% come back within a year) agrees in direction with "most newcomers do not return", and is a different measure.
- **H2** (rho 0.415 with an interval from 0.017 to 0.739, rho 0.493 with the deeper search) is a weak association. It agrees with the 2025 study of
  CONTRIBUTING files and with the mixed 2024 evidence on onboarding recommendations in saying that **writing a file is not shown to cause
  return**; this study cannot show cause either.
- **H1** (79% have a contributing guide, 50% a code of conduct among these 24) concerns large and well-known projects; the surveys and the
  Debian study use other samples and other detection, so the percentages are not comparable.
