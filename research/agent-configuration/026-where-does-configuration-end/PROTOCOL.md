# 026. Where does configuration end, and where does context begin?

*Registered 23 December 2026, before anything below was proved or measured.*

The founder asked: "Do we need a compiler for our configuration format? How is agent configurations related to agent context (which is our next research domain, context engineering and context and harness enforcements) so we need to lay the grounds and basics for the next research to follow the fundemental properites. is context also a property of configurations? context priming also is a property of agent configurations? is it a variable? how do you define what's agent configuration and what's not? is there a mathematical representation to that?"

## The start

[Study 023](../023-physical-properties/) showed that every program around a model equals one loop with two functions. With the history *h*, the list of everything that has happened:

    x = g(h)        what goes in          guidance
    o = m(x)        what the model answers
    h' = c(h, o) + h   what comes of it   controls

This study gives the words of the questions a place in these three lines, and proves what follows. The definitions are ours, so a proof shows that they fit together and not that everybody uses the words like this.

- **Context** at a step is *x*, all that the model receives at this step.
- **Configuration** is the pair (*g*, *c*).
- **Priming** is *x* at the first step.

## What is to be proved

- **P1.** Context isn't a third property. It is determined by the configuration and the history.
- **P2.** The context changes in a run and the configuration doesn't. The same configuration can give two contexts, and two configurations can give the same one.
- **P3.** Priming doesn't determine the configuration: two configurations can begin with the same context and differ later. It does exactly when nothing in the guidance waits for an event.
- **P4.** Context is all that the model gets. If two contexts are equal, the answers are equal, whatever else differs. So context is the only way in which guidance acts.
- **P5.** What belongs to the configuration and what to the program around the model can't be seen in any run. The line between them is a convention about who can change it.
- **P6.** What a run wrote, such as a memory, is history for this run. If the next run begins with it, it is configuration for that one.

## The test for what configuration is

Something is configuration if the answer to all three is yes.

1. **Fixed:** was it there before the run, and does the run not change it?
2. **Effective:** is there a history for which changing it changes *g* or *c*?
3. **Free:** can somebody choose it without building another program or another model?

I put 20 things through it that people have asked about, such as a prompt, a memory, model weights, a tool's result and a system prompt. **It is a bad test** if one of the 1,016 fields of study 024 that change the agent fails it, or if it calls something configuration that study 001 excluded.

## The compiler

A compiler is needed if a configuration has something that must be computed before an agent can follow it, or if no agent can follow it directly. So:

- **C1.** Does the form have variables, functions, includes or anything else to be evaluated? Counted in its description.
- **C2.** If an agent doesn't read the form, a translator into the agent's own files exists exactly when the agent can receive everything that the form says (proposition 4 of the first paper). Which of the five words have a place in the files of Claude Code and Codex today?
- **C3.** Can one small program inside a real agent follow the items directly, so that nothing has to be translated? One test with Claude Code, whose hooks can call a program before and after an action. At most 12 requests.
- **C4.** Is there something that only a check before the run can find? We list what `left_out` can't see, such as an item that never applies.

## How much of the context is configuration

Measured in one made-up project with Claude Code and Codex, without asking a model: the size of the first input, and how much of it the maker wrote, how much comes from the project's files, and how much is the task. It is an example and not a rate.

## What I expect

P1 to P6 can be proved. C1: nothing to be evaluated. C2: less than half of the kinds of item have a place in Codex. C3: works for `say`, `decide` and `replace`. I don't know the shares of the context.
