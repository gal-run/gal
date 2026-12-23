# 027. How far can agent configuration be scaled down, up and out, and what are its limits?

*Registered 23 December 2026, before anything below was proved or measured.*

The founder asked: "research configurations down the machine code scale and give it mathematical expression, is this the bottom of scalling down (zooming in at the fundemental physical level), what about scaling up or out? Do we know how many configurations or use cases are possible with the agentic fabric? can we define the limits? can we define what can be done with it and what are the limits of agentic configurations and give them a theory with mathematical expressions? so we know what's physically possible to do with them? after we understand where the maximum limits go to on a math level, we understand how to best structure the format to support such expression, in the most direct and simple way with the least amount of loss and maximum efficiency on every level: comfort, performance, simplicity, complexity, etc."

## The start

As in studies [023](../023-physical-properties/) and [026](../026-where-does-configuration-end/): *x = g(h)*, *o = m(x)*, *h' = c(h, o) + h*. A configuration is the pair (*g*, *c*). Two configurations that no run of any model can tell apart are one.

## A. Down: is machine code the bottom?

- **A1.** The smallest difference between two configurations is one value at one place: another text at one history, or another outcome for one history and one answer. To be proved from the theorems of study 023. A control that only permits or refuses is then a table of single bits.
- **A2, measured.** One permission rule as a compiled program: how many machine instructions does a decision execute? Counted one by one, with the processor's single-step mode, on this computer.
- **A3, calculated.** The same rule as a sentence in the context: how many tokens, and how many operations of a model with *N* parameters, at 2*N* for each token ([Kaplan et al.](https://arxiv.org/abs/2001.08361)).
- **A4, calculated.** What physics asks for one bit: the energy to erase it.

## B. How many configurations are there?

- **B1.** With *X* possible inputs, *O* possible answers, *S* possible outcomes of an answer, and runs of *n* steps, there are *T* = 1 + *O* + … + *O*^(*n*−1) histories at which the model is asked. I claim that there are exactly *X*^*T* · *S*^(*O*·*T*) configurations that can be told apart. To be proved, and to be counted by brute force for small numbers, with all models.
- **B2.** A file of *b* bits can say at most 2^*b* of them, so almost none. To be proved.
- **B3.** In the form of study 024: *k* conditions on the past and *a* patterns of actions tell at most 2^*k* · 2^*a* cases apart.
- **B4.** How large must a file be until nobody can try all its contents? Compared with the most operations that the observable universe can have made, about 10^120 ([Lloyd](https://arxiv.org/abs/quant-ph/0110141)).

## C. Out: many agents

- **C1.** Any number of agents with their own configurations, models and contexts, and any rule for who is next, equals one agent. To be proved. If it holds, everything in this theory holds at every size.
- **C2.** What more agents give and what they don't: *n* tries raise the chance for a decision with *m* missing bits to at most *n* · 2^(−*m*) (study 020), and work whose longest chain has *D* steps takes at least *D* steps with any number of agents.

## D. What can be done at all?

- **D1.** Controls can guarantee that something never happens exactly when it can always be refused: from every history that is still good there is an outcome that keeps it good. To be proved. This is known for monitors of programs as safety.
- **D2.** No configuration can guarantee for every model that a task gets done, if at every point there is an answer that doesn't do it. To be proved.
- **D3.** What fits into a step: at most *N* log2 *V* bits for *N* tokens out of *V* (study 023).

## E. What follows for the file

- **E1. Loss.** A slip and a wish can be the same change. If a reader accepts every change that a person may want, it can't refuse the same change as a slip. To be proved. So the question for a format isn't "no loss" but which slips it can show without standing in the way.
- **E2. Efficiency.** For the eight configurations of study 025, the characters of each format that aren't content, and how many bits the choices themselves need.
- **E3. Speed.** The time to read the file and to decide on one action, in the compiled program of A2.
- **E4. Fewer words?** With programs as values two words would be enough, one for each function. We say what the other three buy.

## What I expect

A2: fewer than 1,000 instructions. A3: more than a million times as many operations for a model with 10^11 parameters. B1: the brute force agrees. E2: more than half of the characters in our file aren't content.

**The theory is of little use** if it says nothing that changes the file or its reading. I list what it changed.
