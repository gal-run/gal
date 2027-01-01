<img src="mark.svg" alt="GAL" width="56">

# GAL Capacity

Find a largest group of requests that can start with the same named placements in every state the caller supplies.

**Local development build 0.1.0-dev.3.** This Go package and executable provide a nonbinding comparison. The system that owns a resource must still validate, reserve and eventually release it. There is no network or cloud dependency.

## Run the example

Use Go 1.26.12 to build from source. From this directory run the following.

```sh
CGO_ENABLED=0 GOTOOLCHAIN=local GOPROXY=off go build -trimpath -buildvcs=false -o gal-capacity ./cmd/gal-capacity
./gal-capacity --epoch demo --revision 7 --at 10 < examples/shared.json
```

The two jobs `local` and `other` can start at A and B. They use one CPU unit at each site and share one unit of service. Choosing `flex` first can leave both waiting. The response gives the assignment, its cost on each axis and alternative assignments after another observation.

Call `capacity.Evaluate(document, capacity.Reference{Epoch: "demo", Revision: 7, At: 10})` from Go. Inspect the status before reading the result. An exact zero and missing evidence have different meanings.

## Evidence

The [contract](CONTRACT.md) describes the caller's obligations. [Tests and proof mapping](CHECKS.md) explain the limits. [Release qualification](RELEASE.md) is separate from the [changes](CHANGELOG.md).

Cloud Computing study 005 establishes the calculation. Study 006 compares 15 upstream decision sites and three implementations. Study 007 bounds the information needed to compare partial placements. The planner retains the full costs of the chosen requests. Alternatives and commitments come from their owners. The program has no service process, data collector, scheduler plug-in or write credentials.

The binary archives include the Go runtime notices. Extract an archive for the matching platform and run the example command above. The Go entry point and the build command require the source archive. Consult [RELEASE.md](RELEASE.md) for the verification status of each target.

## License

[Apache-2.0](LICENSE) covers the code. [CC BY 4.0](LICENSE-TEXT) covers the text and example data. The GAL name and mark identify GAL Runtime and are outside both licenses. Codex assisted with research, implementation and testing.
