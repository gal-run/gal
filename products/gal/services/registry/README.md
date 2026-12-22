# registry service

A small Go service that serves the results of [question 001](../../../../research/agent-configuration/001-what-is-it-called/README.md) and [question 002](../../../../research/agent-configuration/002-what-are-the-parts/README.md).

| Request | Answer |
|---|---|
| `GET /v1/agents` | the study's registry: 27 agents, the files their documentation names, the half of each, and the counts; and question 002's parts of each agent, under the agent's own names |
| `GET /v1/parts` | question 002's table: 19 kinds with their effects and triggers, the 77 project paths the documentation names, and each agent's own names |
| `GET /v1/configurations/sample` | an invented configuration, grouped into guidance, controls and neither, with each part's effects and trigger |
| `GET /healthz` | `{"status":"ok"}` |

It decides the halves, so no other part has to: a kind the study does not code is refused, not guessed. It has no database, no accounts and no outgoing requests, and uses only Go's standard library.

It listens on `127.0.0.1:8411`; set `GAL_REGISTRY_ADDR` to change that. There is no sign-in, because everything it serves is public.

```
go run .
go test ./...
```
