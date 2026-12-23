# Amendment 4: would a format of our own, close to the machine, be better?

*23 December 2026, written before anything below was measured.*

The question came after study 025 had chosen TOML: shouldn't there be a format of our own that holds the query, the guidance and the controls and goes straight down to machine code?

A format can only save what is spent on the file. So we measure what a perfect format could save at most, on the eight configurations of study 025 and on a list of a thousand items.

1. **Reading.** The time to read and check the TOML file, and the time to load the same items from a binary copy (Python's `marshal`), which needs no reading of text at all.
2. **Deciding.** The time from an action to its decision, by the three ways in which the same rule can be carried out: a new Python process for each action, as the hook of study 026 does; a new process of a compiled program; and a function inside a program that runs already.
3. **The model.** The time of one answer is taken from the runs that exist, and not measured again.

**What we expect.**

- **F1.** The binary copy loads at least ten times as fast as the TOML file is read.
- **F2.** Even so, it saves less than a thousandth of a model's shortest answer of one second, for a file with five items.
- **F3.** For each action, starting the process costs more than a thousand times as much as the decision itself. So the place where speed can be won is the *door*, and not the format.

**What would change our choice.** If F2 fails, a format of our own is worth making, and TOML is only what a person writes. If F2 holds, no format can be noticeably faster, and we stay with TOML.
