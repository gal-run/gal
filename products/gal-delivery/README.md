# GAL Delivery

Decide whether a project can take its next delivery step. A library can
automate a merge, require a review for a release and leave deployment off.
A change to the tested tree or rules invalidates the earlier proposal.

GAL Delivery 0.1.0 is a Go library and an offline command. The command
reads two JSON documents and prints one proposal. It cannot contact a
forge, accept an approval, upload a package or remove a branch.

## Try it

In the extracted Linux x86-64 binary directory, run

```sh
./gal-delivery --version
./gal-delivery examples/policy.json <examples/change.json
```

From source, run `go run ./cmd/gal-delivery examples/policy.json <examples/change.json`
with Go 1.26.12. No external Go packages are needed.

The example proposes merging change `pr-42` on `main`. The first result
is `ready`. Change the scope in a copy of the observation from `ordinary`
to `protected` and the result becomes `review`. Change the receipt to
`unknown` after an interrupted operation and the result becomes
`reconcile`. In that case read the destination before trying again.

## Use the library

Import `github.com/gal-run/gal/products/gal-delivery` as `delivery`.
Keep the policy in a trusted location separate from change content.
The observer must independently verify the fields in the
[observation contract](CONTRACT.md).

```go
p, observation, err := delivery.Read(policyReader, observationReader)
if err != nil {
    return err
}
proposal, err := delivery.Assess(p, observation)
if err != nil {
    return err
}
return delivery.Dispatch(ctx, recipient, proposal.ID, lookupApproval)
```

The application supplies a `Recipient` and any trusted approval lookup.
Use the proposal ID to find an independent decision for that exact
change. The ID is public. Never use it as a credential. The library
rechecks the facts and invokes the recipient at most once per call.
[The concurrent test](dispatch_test.go) illustrates the required atomic
boundary with an in-memory store.

The [release guide](RELEASE.md) covers both downloads, checksums and
reproduction. [Checks](CHECKS.md) link the decision rule to the
independent Lean specification. Code uses the Apache License 2.0.
Text and example data use CC BY 4.0.
