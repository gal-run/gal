# Amendment 8: an agent that asks once

Written on 24 December 2026, before the first run.

## Why

Parts 1 to 7 made each question smaller. The number of questions stayed the same: 137 for 40 requests in Claude Code as it comes, and 133 with `gal ask`. Most of them ask nothing that the program couldn't know. One question opens a file that the request names. One starts the test that the request names. One says that everything is done.

An agent learns nothing of its model but its answers. So a question is needed only where the next step depends on something that neither the program nor an earlier answer has settled. We call this the depth of a request. An agent that acts once for each answer asks as often as it acts. An agent whose answer is a list of actions, with what must be true after them, asks as often as the request is deep.

## What is built

`study/once.py`. For each request:

1. The program puts the files that the request names into the question, and the files that belong to them by name.
2. The model answers once, with a list in the form of GAL: what to write, what to run, and what to say to the person when all of it went well. It has no tools.
3. The program carries out the list. It allows the same commands as in the other ways, and no file outside the project.
4. If everything went well, the request is done, and the model isn't asked again. If not, or if the model wanted to see something first, it is asked again with what happened.

## The comparison

The same 40 requests as in part 5, in the same project, with the same model (Claude Haiku 5.5) and the same hidden tests. Way A is Claude Code as it comes, one session. Way O is the new one. Claude Code has a new version since part 5 (2.1.358), so A runs again. Everything that Claude Code itself reports is counted, in both ways.

## What we expect

| | Expectation | Fails if |
|---|---|---|
| E36 | O reads at least 60 times less than A | it is less than 60 |
| E37 | O needs at most 48 questions for the 40 requests | it needs more |
| E38 | O gets at least 38 of the 40 right | it gets fewer |
| E39 | O costs at most a third of A | it costs more |
| E40 | O needs at most half the time of A | it needs more |

## What this can't show

The requests name their files, and each is small. Real requests often don't say where the fault is. Then the depth is larger, and the gain is smaller. This has to be measured on requests that name nothing, and on a public benchmark, before anything is said about agents in general.

That a program carries out what a model planned isn't new (Agentless, LLM-as-Code, Compiled AI and others). We claim nothing for that idea.
