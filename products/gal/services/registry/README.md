# registry service

A small Go service that serves the results of questions [001](../../../../research/agent-configuration/001-what-is-it-called/README.md), [002](../../../../research/agent-configuration/002-what-are-the-parts/README.md), [003](../../../../research/agent-configuration/003-how-do-the-parts-compose/README.md) and [004](../../../../research/agent-configuration/004-what-is-portable/README.md).

| Request | Answer |
|---|---|
| `GET /v1/agents` | the study's registry: 27 agents, the files their documentation names, the half of each, and the counts; question 002's parts of each agent, under the agent's own names; question 003's rules of each agent, for items that apply at the same time; and what question 004 says each does with files written for another |
| `GET /v1/parts` | question 002's table: 19 kinds with their effects and triggers, the 77 project paths the documentation names, and each agent's own names |
| `GET /v1/compose` | question 003's table: eight questions about items that apply together, the ways of combining found for each with their law and whether a control holds, and each agent's answer |
| `GET /v1/portable` | question 004's table: ten items, the project paths that hold each, and what each agent does with it: reads it, reads it with a limit, converts it or does not mention it |
| `GET /v1/configurations/sample` | an invented configuration, grouped into guidance, controls and neither, with each part's effects and trigger |
| `GET /healthz` | `{"status":"ok"}` |

It decides the halves, so no other part has to: a kind the study does not code is refused, not guessed. It has no database, no accounts and no outgoing requests, and uses only Go's standard library.

It listens on `127.0.0.1:8411`; set `GAL_REGISTRY_ADDR` to change that. There is no sign-in, because everything it serves is public.

```
go run .
go test ./...
```
