# Amendment 2. All formats, and guidance and controls as the shape of the file

*Written on 23 December 2026, after M1 to M4 were measured for TOML, JSON and YAML, and before anything below was measured.*

The founder asked: "research all format and see if we need to invent a new one for agent configuration and check what's best for guidance and controls, is guidance and controls are going to be our format architecture?"

## A. All formats

The protocol took three candidates because agents use them. That leaves out formats that nobody has tried. The list of all candidates is now the list of languages that GitHub recognizes ([linguist](https://github.com/github-linguist/linguist), file `languages.yml`), because it is made by others and covers every format that is in real use there. Formats that it misses and that a search for configuration languages finds are added by name.

Each entry goes through these questions in order, and leaves at the first *no*:

1. Is it made to hold data or settings, and not a program, a drawing, a table or a document of one trade?
2. Can it hold the form: named values and lists inside each other, texts with line breaks, numbers?
3. Does reading it always end, without running anything? A configuration from a stranger must not be a program.
4. Can people write comments?
5. Is there a public description of the format, and a maintained reader in each of Python, JavaScript, Go and Rust?

What is left is measured with M1, as before. We also measure the best known formats that leave at question 4 or 5, so that nobody has to take the questions on trust.

## B. Guidance and controls as the shape of the file

The form of study 024 has one kind of item. Whether it is guidance or a control is decided by one line: with `on` it acts on an action, without it before the model answers. M1 shows the price. If that line is lost, a control becomes guidance, and the reader can't see it.

So we test a second way to write the same items. The file names the half: `[[guidance]]` or `[[control]]`. The words `when` and `then` aren't needed any more. A control without `on`, or guidance with it, is refused.

- **G1.** Both ways hold the same configurations. To be proved: to sort the items into two lists loses nothing that the loop can see.
- **G2.** Naming the half lowers the share of slips that are *changed*, and none is *changed and looser* any more.
- **G3.** Models write at least 95% of the items correctly in it. 24 more requests, with the same tasks.

If G1 to G3 hold, guidance and controls become the shape of the file. If G2 fails, the single kind of item stays, because it is simpler to explain.

## C. When a new format would be needed

As in amendment 1. In addition: if the winner has no slip that is *changed and looser*, the most that a new format can win is the rest of the class *changed*, and we report it.
