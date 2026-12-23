# registry service

A small Go service that serves the results of questions [001](../../../../research/agent-configuration/001-what-is-it-called/README.md), [002](../../../../research/agent-configuration/002-what-are-the-parts/README.md), [003](../../../../research/agent-configuration/003-how-do-the-parts-compose/README.md), [004](../../../../research/agent-configuration/004-what-is-portable/README.md), [005](../../../../research/agent-configuration/005-who-standardizes-what/README.md), [006](../../../../research/agent-configuration/006-what-must-a-standard-guarantee/README.md), [008](../../../../research/agent-configuration/008-behavioral-conformance/README.md) and [010](../../../../research/agent-configuration/010-configuration-effectiveness/README.md).

| Request | Answer |
|---|---|
| `GET /v1/agents` | the study's registry: 27 agents, the files their documentation names, the half of each, and the counts; question 002's parts of each agent, under the agent's own names; question 003's rules of each agent, for items that apply at the same time; what question 004 says each does with files written for another; how far question 006 says its rules reach; and, for the six clients question 008 started, which instruction files reach it; for Codex, which one question 010 says it follows |
| `GET /v1/parts` | question 002's table: 19 kinds with their effects and triggers, the 77 project paths the documentation names, and each agent's own names |
| `GET /v1/compose` | question 003's table: eight questions about items that apply together, the ways of combining found for each with their law and whether a control holds, and each agent's answer |
| `GET /v1/portable` | question 004's table: ten items, the project paths that hold each, and what each agent does with it: reads it, reads it with a limit, converts it or does not mention it |
| `GET /v1/standards` | question 005's table: 17 specifications, how many agents support each, and which part of which kind each defines |
| `GET /v1/reach` | question 006's table: whether a rule about a file or a host also holds in the shell, and whether a sandbox does |
| `GET /v1/loading` | question 008's rule for six clients: which instruction files reach each, from where, and up to which size |
| `GET /v1/followed` | question 010's counts for Codex: how often it kept a convention, by where it was written |
| `GET /v1/configurations/sample` | an invented configuration, grouped into guidance, controls and neither, with each part's effects, trigger and standards |
| `GET /healthz` | `{"status":"ok"}` |

It decides the halves, so no other part has to: a kind the study does not code is refused, not guessed. It has no database, no accounts and no outgoing requests, and uses only Go's standard library.

It listens on `127.0.0.1:8411`; set `GAL_REGISTRY_ADDR` to change that. There is no sign-in, because everything it serves is public.

```
go run .
go test ./...
```
