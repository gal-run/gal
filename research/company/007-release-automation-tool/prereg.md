# Preregistration: which open-source tool should publish a release to every platform we use

Registered 21 December 2026. The commit that adds this file is the registration. Hypotheses H1 to H5 are registered before any
candidate was installed, any licence file was read, or any platform list was checked for this study.
This is research, not legal advice, and it changes no product by itself (see "Decision rule").

## Why this study exists

Founder, 21 December 2026: "a release should trigger a bunch of workflows, including posting everywhere (we should get the best open source tool and
connect all of our social platforms), brevo email to the list, git tag, complete CI CD pipeline, etc". Our rule is that every decision is a study first.
This study decides only the posting tool. The tag, the CI/CD pipeline and the e-mail step are separate decisions with their own studies.

## Disclosure: what was read before registering

Two web searches were run on 21 December 2026 to find candidates. Their results are listicles and vendor comparisons, several of them paid placements,
and are used only to name candidates, never as evidence of any property. The names that came back: Postiz (reported AGPL-3.0, self-hosted, API and MCP),
Mixpost (a Lite edition reported MIT; the API and MCP reported as paid Pro features), TryPost (reported REST API, Node SDK, MCP, self-hosted, 12 networks;
licence not read), OpenQuok (reported AGPL-3.0), OpenPost (reported MIT, a Go single binary). Nothing in this paragraph has been verified. Two workflow tools
(n8n, Activepieces) are added by us as a second arm because they connect to platforms without being social schedulers.

## Question

Is there one self-hosted tool under an open-source licence that can publish a release post, from a CI job and without a browser, to the platforms we
use, keep our Hebrew text intact, and hold nothing published until a person approves?

## Our platforms (the target set, stated before counting)

LinkedIn (a personal profile and a company page), Facebook page, Instagram, Bluesky, X, Threads, TikTok, YouTube. Known today: X is suspended, and there
is no company TikTok or YouTube account. So "supported" is judged against the tool's published API, not against our current accounts.

## Hypotheses (each is falsifiable)

- **H1, licence and platforms.** At least one candidate carries an OSI-approved licence for everything it ships to us (no paid tier holds the API) and
  lists at least 6 of the 8 target platforms in its own source (provider code or published docs, counted by a script from the repository, not from a README).
- **H2, triggerable from CI.** On that candidate, a script can create a post as a draft through an authenticated HTTP API call, with no browser, from a file,
  and read the stored post back.
- **H3, Hebrew survives.** A Hebrew test text (right-to-left, with Latin product names, digits and the Hebrew quotation marks) read back from the tool
  after storage is byte-identical to what was sent, and the payload the tool builds for a provider adapter (captured with that adapter stubbed) is too.
- **H4, a person decides.** The tool has a draft or approval state in which nothing is sent to a provider until an explicit publish action, and the API
  lets a script create posts only in that state.
- **H5, secrets stay out of the tool's UI.** Provider credentials can be supplied through environment variables or files (so Vault can inject them) and are
  not required to be typed into a web form stored in its database.

## Method

For each candidate: record the licence file and its SPDX identifier from the repository root; count provider modules by script; run it self-hosted in a
container on the seat with every provider adapter stubbed and no real credentials; create a draft through the API with the Hebrew test text; read it back;
capture the outbound payload at the stub; try to publish through the API without the approval step; list how credentials are configured. The second arm
(n8n, Activepieces) is run the same way for H2 to H5 and for the number of platforms with an existing node or piece. No real platform account is used in this
study; a chosen tool's real-provider behaviour is a later study.

## Controls (a harness that cannot fail measures nothing)

- A negative control for H3: send a text containing a character the harness knows a naive pipeline mangles (a combining mark inside Hebrew text) and require
  the harness to flag a tool that alters it.
- A negative control for H4: a stub that records any outbound call, and a run in which the approval step is bypassed on purpose, which the harness must
  report as a failure.
- A baseline run first: the harness against a trivial echo service that stores and returns posts, which must pass H2 and H3 and fail H4.

## Decision rule

Choose the candidate that satisfies H1 to H5 with the most target platforms. Ties go to the more permissive licence (MIT or Apache-2.0 over AGPL-3.0),
then to a release within the last 90 days, then to the smaller footprint. If none satisfies H1 to H5, the result is the gap, stated, and the second arm
decides whether a workflow tool plus direct platform APIs is the better route. No product change follows from this study alone: adopting the chosen tool
is a release with its own post.

## What would change our mind

A licence that restricts running the tool for our own releases (for example an AGPL network clause that we cannot meet), a tool whose approval step can be
bypassed through its own API, or Hebrew text altered at storage. Any of these removes a candidate even if it covers every platform.

## What this study does not cover

Whether any platform allows automated posting under its terms of service (a separate, legal-reading study), the e-mail step, the git tag, the CI/CD design,
and the real-provider review each platform requires of a developer app.
