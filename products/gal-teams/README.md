# GAL Teams

Give a person one conversation while workers choose their own next tasks.
GAL Teams 0.1.0 is a Go library and an offline command. It can coordinate
people, programs or model calls. The host runs the work.

## A shared question

Two editors are checking headings and captions. They disagree on spelling.
The lead sees one question with both recommendations. While it waits, a
free editor checks the links. The person chooses UK spelling once. Either
editor can now pick up either waiting task and see that answer.

Run the example in the Linux download.

```sh
./gal-teams --version
./gal-teams < examples/edition.tsv
```

From the source directory, run `go run ./cmd/gal-teams < examples/edition.tsv`.
Each line of output shows the state after one step. After the second
question, `Active` is empty and one question lists two owners. The link
check finishes before the reply. The final line shows three completed
tasks and a zero balance. Two starts, one independent check and two
resumes use five units.

## Use the library

Import `github.com/gal-run/gal/products/gal-teams` as `teams` in Go.
Keep the lead in the application and pass only the worker handle to
workers. Here is one turn inside a function returning an error.

```go
lead, workers, err := teams.New("edition-7", teams.Policy{Workers: 2, Questions: 2}, 5)
if err != nil {
    return err
}
if err := lead.Register(teams.Task{Name: "headings", Cost: 1}); err != nil {
    return err
}
claim, err := workers.Take("edition-7", "north")
if err != nil || claim == nil {
    return err
}
return claim.Ask(teams.Question{
    Title: "Which spelling?", Facts: "House style v7",
    Options: []string{"UK", "US"}, Suggestion: "UK",
})
```

The lead displays `lead.Inspect().Questions`. After the host verifies a
person's response, call `lead.Reply(scope, id, answer)` or
`lead.Refuse(scope, id)`. A resumed claim carries the answer. Take the ID
from the exact question the person saw.

One process owns the team. Define a fresh scope for every run, register
only ready work and review results before using them. The library makes
no external calls. The application owns authorization, storage and billing.

See [the contract](CONTRACT.md), [checks and limitations](CHECKS.md),
[the release guide](RELEASE.md) and [changes](CHANGELOG.md).
Code and proofs use [Apache-2.0](LICENSE). Text and examples use
[CC BY 4.0](LICENSE-TEXT).
