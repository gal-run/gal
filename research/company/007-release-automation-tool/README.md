# Which open-source tool should publish a release to every platform we use?

**007 • GAL Research, company • 22 December 2026** · [Preregistration](prereg.md) · Amendments [1](results-phase-a.md), [2](prereg-amendment-2.md), [3](prereg-amendment-3.md) · [Paper](paper/007.pdf)

A release should reach every place we post, from one text, without a person copying it nine times, and without anything going out before a person says so.

## Answer

**OpenPost**, among the tools we could run. It is open source (AGPL-3.0), has code for all eight of our platforms, takes a draft from a script, keeps Hebrew intact, and needs only
Postgres. In our test it sent nothing for 60 seconds after a draft was created, sent exactly one post to each of five platforms after the publish call, and sent no duplicate when asked twice.

**Postiz** passed every test both tools were put through. It lost on footprint: it also needs Redis and a Temporal server. TryPost could not be run here, so it is not ruled out.

## Results for OpenPost

| Test | Result |
|---|---|
| H1 open-source licence, at least 6 of 8 platforms | **supported**, AGPL-3.0, 8 of 8 in its source |
| H2 a script can create a draft, no browser | **supported** |
| H3 Hebrew is stored byte for byte | **supported** |
| H3b Hebrew reaches the platform unchanged | **not supported as registered**, 4 of 5; **supported as corrected**, 5 of 5 (LinkedIn requires escaped parentheses) |
| H4, H4b nothing is sent until a person publishes | **supported**, 0 posts before, 10 of 10 after |
| H4c publishing twice posts once | **supported** |
| H5 credentials from files or the environment | **from source only**, not run |

## What this does not show

- **No real platform was contacted.** A local recorder stood in for Bluesky, Facebook, LinkedIn, Threads and X, and OpenPost was built with a four-line change that connects to it
  ([`harness/recorder.patch`](harness/recorder.patch)). This shows what the tool sends and when, not how a platform answers.
- Instagram, TikTok and YouTube need a picture or a video and were not tested. Neither was any post with media.
- The corrected H3b was written after its result was seen.
- Whether each platform lets a tool post for us is a separate question: [`platforms.md`](platforms.md).
- Choosing a tool is not adopting it. Nothing is installed yet.

## Reproduce

`bash check.sh` recomputes the verdicts from the captured requests and runs the tests that must fail when the evidence is changed. `harness/` holds what is needed to run it again.
