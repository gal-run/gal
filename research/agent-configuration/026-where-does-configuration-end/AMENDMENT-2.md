# Amendment 2. Context, history and memory in one form, and how fast and how sure it is

*Written on 23 December 2026. Q1 and Q2 were measured before this page was written, so they are reports and no predictions. The expectations of Q3 and Q4 were written before anything of them was built.*

The founder asked four questions while the form went into the product: whether context and memory can go into it, so that it is dynamic in every state; why the transcript, the context window and the memory aren't in it beside the rules; whether it can be convenient and fast; and whether it needs a language of its own, close to machine code, safe in its use of memory and checked by mathematics.

## Q1. Does a program for both agents follow all of it, with a memory?

The product's `gal follow` takes the place of [study/hook.py](study/hook.py), for Claude Code and for Codex. A script answers in the place of the model, so the same actions come every time. A second session has to know what the first one wrote into `MEMORY.md`.

## Q2. Should the history be stored in the form too?

An event and a pattern have the same words, so it is possible. [study/speed.py](study/speed.py) times one step of the real program in sessions of 0 to 100,000 events, and reads the same history as JSON lines and as TOML. The rule: it goes into the form if a step stays about as fast.

## Q3. How much of the past does a session have to carry?

- **R1.** What an item says at a step can be worked out from a small state and the present event, without the history. The state holds, for each item: whether its `after` was met, whether its `just` is met now, whether the last action is still going on, and how many steps there were. An item that asks a program is the exception, because a program gets the whole history.
- **R2.** The next state depends on the state and the new event alone.

If both can be proved, the file is the rule book of a state machine, and "stateful" has an exact meaning: the file stays the same, and the state is what changes.

## Q4. Is what the product does what was proved?

Until now the product was compared with the study's program `form.py`, and the theorems of study 023 speak about a model of the rules and not about that program. So the rules get written once more as a program in Lean, from the text of study 024. About this program we prove:

- **R3.** One refusal is enough, whatever the other items say.
- **R4.** Another item never makes anything looser.
- **R5.** The order of the items doesn't matter.
- **R6.** A word that the reader doesn't know never makes anything looser.

Then it runs on the 3,000 cases of study 024, and on 1,000 new ones with actions of several parts, which `form.py` doesn't know.

**Expected:** all six can be proved, and the three programs agree in all 3,000 cases. A difference is reported with its cause, whichever program is wrong.

**What this won't show:** the product's own source isn't proved. It is compared with a proved program, case by case. How a pattern such as `secrets/*` is matched to a name isn't proved either: the theorems hold for every way to match, and the matching is only compared.
