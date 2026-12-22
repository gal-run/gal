# Amendment 2: observing what the selected tool sends (22 December 2026)

Registered before the arm below was built or run. `prereg.md` and the decision already recorded in `RESULT.md` are unchanged.

## What had been seen before registering this

All of phase A and phase B (`results-phase-*.md`), including that OpenPost was selected, and the parts of OpenPost's source that open network connections
(`internal/netguard/netguard.go`, `internal/platform/http.go`). No outbound post of any candidate had been captured.

## Why

Two halves were not measured: the payload a platform receives (H3) and "nothing is sent until a person publishes" (H4). OpenPost ignores proxy settings on
purpose, so an unmodified build cannot be observed from this seat.

## The arm

A second build of OpenPost at the same commit (`fae012c`) with one published patch (`harness/recorder.patch`): when the environment variable `STUDY_RECORDER` is
set, the function that dials platforms connects to that local address instead. Nothing else is changed: requests, headers, bodies, queueing and publishing are the
tool's own code. The recorder is a local TLS server that stands in for the platforms, records every request, and returns minimal answers. All credentials are
invented. No platform is contacted.

This tests the tool with a changed connection step. It is evidence about what the tool builds and when it sends, not about how any platform behaves.

## Tests

- **H3b.** For each platform that can be connected against the recorder, the post text inside the captured request is identical, code point for code point, to
  the text created through the API (the same two Hebrew strings as phase B). A platform whose request cannot be produced is reported as not measured, never as a pass.
- **H4b.** After a draft is created through the API and 60 seconds pass with the tool's workers running, the recorder has received no request that writes a post.
  After the separate publish call, it has received exactly one per connected platform.
- **H4c.** A repeated publish call for the same draft does not produce a second post.

## Controls

- Positive control for H4b: the publish call must produce a captured write. If it does not, the silence before it means nothing and H4b is void.
- Negative control for H3b: the comparison is also run against the text with one combining mark moved, and must report a difference.

## What the outcome changes

If H3b or H4b fails on any platform we use, OpenPost does not meet H3 or H4 and the decision rule is applied again without it, with Postiz put through the same arm.
