# 030. What is an agent made of, and where does each part belong? Protocol

*Written on 23 December 2026, before anything was sorted or measured. By then we had collected the field names of ten systems and had read those of one, ATIF 2.0.*

## Why

The founder listed seven words (guidance, controls, query, transcript, context, session, memory) and asked whether all of them belong in the format, now called GAL. Then: "it's not just those 7, it could be less, it could me much more, research properly", and about the states: "research and see what's the best for all use cases". The main paper sorts the seven words. It never asked whether the list is complete.

## Q1. Which words are there?

**What we collect.** Every field that ten published schemas give to an agent, a run, a session or a step: ATIF 2.0, Codex, the Agent Client Protocol 2, the OpenAI Agents SDK, the Model Context Protocol, Letta's agent file, Google ADK, OpenTelemetry for generative AI, A2A and LangGraph. `study/fields.py` takes the names out of the schemas, so nobody chooses them.

**How we sort.** Each name gets the first kind that fits:

| Kind | The question |
|---|---|
| rule | does somebody write it before the run, to decide what the model gets or what happens to its answer? |
| given | is it the model, or the world in which the agent works? |
| event | does it say what happened at one step, and can nothing else tell it? |
| worked out | can it be computed from the kinds above? |
| label | does it only name, number or show something? If all of these were exchanged for others, the same would happen |

**Expected.** Every name has one of the five kinds. **What would refute it:** a name that changes what an agent does and that is none of the five.

**What it can't show.** One person sorts, so another one can disagree about single names. All of them are in `data/fields.json` with their kind.

## Q2. How few are enough?

The world is made a part of the theory. An agent asks the model, and what it then does is a question to the world. With guidance *g*, controls *c*, the model *m* and the world *w*, one step is

*h* → *h* with *w*(*c*(*h*, *m*(*g*(*h*)))) added.

**Expected, each as a theorem:**

- **T1.** These four and the start decide the whole run.
- **T2.** None of the four can be left out: for each there are two agents that differ only there and do different things.
- **T3.** Two configurations do the same with every model and every world exactly when their controls ask the world the same whatever the model answers, and their guidance gives the model the same wherever its answer matters. So the world adds no third property.
- **T4.** The transcript is all that a run needs to go on. Everything else that a session holds is worked out from it.
- **T5.** A clock, chance and other agents need no place of their own. Each is a part of the world.

## Q3. Where should each part lie?

**Four ways:**

| Way | Rules | Transcript |
|---|---|---|
| one file | `.gal` in the project | in the same file, before its last line |
| two files, one form | `.gal` in the project | a `.gal` file for each session, on the person's computer, one `[[query]]` for each step |
| two files, lines | `.gal` in the project | one JSON line for each step, on the person's computer (what the product does today) |
| two files, ATIF | `.gal` in the project | ATIF 2.0 events, on the person's computer |

**Every use case that we can think of,** each with a test that can fail. `study/cases.py` runs them.

| | Use case | What has to hold |
|---|---|---|
| U1 | a long session | a step stays under 10 ms at 10,000 steps |
| U2 | several actions at once | none is lost |
| U3 | the computer stops while something is written | nobody reads something else than what happened without noticing it |
| U4 | somebody edits the rules while a session runs | neither the edit nor a step is lost |
| U5 | the agent keeps notes for itself | what it may write can't change a rule |
| U6 | strange text in a command | it stays a text |
| U7 | a team shares the rules in git | two people who only worked get no conflict |
| U8 | a command holds a password | it doesn't get into git with the rules |
| U9 | two sessions at once in one project | they don't mix |
| U10 | the project's folder can't be written to | the rules hold all the same |
| U11 | going on at another computer | the same decisions there, after copying |
| U12 | handing over the whole agent in one file | joined and taken apart again, nothing is changed |
| U13 | a rule changes in the middle of a session | the new rule knows what happened before |
| U14 | another tool wants to read what happened | how many tools read it today |

**The rule for choosing, written before the results.** A way that changes a rule, loses a person's text or shows something private in one case is out. Of the others, the one that passes the most cases wins. If two pass the same, the one that needs fewer readers wins.

**Expected.** One file fails U4, U5, U7, U8 and U10. Two files in one form fail U1 when everything is read again at each step. Study 026 proved that four small facts for each rule are enough, so a small file with these facts should keep every step under 2 ms at any length, in every form.

## Q4. Is it in the product?

What Q1 to Q3 show goes into `gal apply` and `gal follow`, with a test for each use case that the product has. What it doesn't have is named.
