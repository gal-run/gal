# Amendment 6: the same idea inside an agent

*24 December 2026. Written before the first run with a real model.*

Claude Code is somebody else's program. `gal ask` can only start it anew with a better question. In our own agent, GAL Raptor, the same rule can stand where each question is made. It has been built in and is off unless it is switched on.

- What a finished request did is one short record with the name of a file that holds all of it.
- Of the running request, the last steps are whole, and earlier ones are one line each.
- The agent's own instructions and the texts of its tools are short.

Raptor runs the engine of Codex 0.179.0. The model is an open one of 35 billion parameters. The session is the one of amendment 5: the same 40 requests, in the same order, with the same judge. Both sides are one session of Raptor. P is Raptor as it is, and R has the switch on. The guard is the same on both sides: only files of the project, and no network.

| | Expectation | It fails if |
|---|---|---|
| E28 | P reads more than 5 times as much as R | less |
| E29 | R does as many of the 40 as P, less two at most | fewer |
| E30 | R costs less than P | more |
| E31 | in R, the last ten requests read less than a quarter more than the first ten | otherwise |

One run each first. If nothing is wrong with the test itself, two more each, and all are reported. It stops at one dollar.
