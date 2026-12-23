# Amendment 4. Where the line between guidance and controls runs in the file

*Written on 23 December 2026, after the models had written the halves (G3) and before any slip in them was seen.*

**What was seen.** G3 held: 121 of 123 items right. The one file with a mistake shows the doubt of amendment 3. Claude Haiku 5.5 put the formatter that starts after a change under `[[control]]` and gave it an empty `on`. Study 001 would agree with it: there, hooks and limits are controls, because the harness carries them out and the model doesn't read them.

**A second line.** So there are two ways to draw it:

- **By place** (amendment 2). A control is an item with `on`.
- **By reader.** Guidance is what the model gets: `say`, `set` and `replace` before it answers. Everything else is for the harness and is a control: every item with `on`, a program that starts by itself (`perform`), and a limit (`decide` without `on`).

In the second, the reader refuses guidance with `on`, `perform` or `decide`, and a control with neither `on` nor a `when`.

**What is measured.** The same as before: the slips, and 24 requests with the same tasks. To be proved: sorting items into two lists loses nothing as long as items of the same kind stay on the same side.

**The decision.** If the slips of the two are within 0.1 percentage points and models write at least 95% in both, the line by reader wins, because it agrees with study 001 and puts no documented control under guidance. If models do worse than 95% with it, the line by place wins.
