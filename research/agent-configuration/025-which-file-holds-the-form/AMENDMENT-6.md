# Amendment 6. The form is called GAL

*Written on 23 December 2026, on the same day as amendment 5 and before anything was released. No measurement of this study changes.*

The founder asked: "Isn't this format is gal (governing agentic layer) .gal and guidance and controls and query and the stateful should be in it?", and then decided for the name GAL and the ending `.gal`.

**The file** is now `.agents/rules.gal`. The reasons of amendment 5 for the place stay: it belongs to no maker.

**Is the ending taken?** GenePix, a program for microarrays in biology, uses `.gal` for its lists of genes. On GitHub we counted on 23 December 2026:

| Search | Files |
|---|---:|
| all files that end in `.gal` | 1,592 |
| the same, with the word `control` in them | 83 |
| files named `rules.gal` | 1 |
| files that end in `.gal` in a folder `.agents` | 0 |

So nobody uses the name in the place where agents look.

**What it costs.** Inside, the file is still TOML, but an editor doesn't know that from the ending and shows it without colours. For GitHub one line in `.gitattributes` says it: `*.gal linguist-language=TOML`.

**What the name covers.** The rules, as `[[guidance]]` and `[[control]]`, and since [study 030](../030-what-an-agent-is-made-of/) also what happened, as `[[query]]`.
