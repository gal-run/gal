# Amendment 5. Where the file lies, and what it is called

*Written on 23 December 2026, when the form went into the product. No measurement of this study changes.*

The studies used `items.toml` and named no place. The product needs one. We asked for three things: a place that belongs to no maker, a name that says what is inside, and a name that nobody uses for something else.

**The place** is `.agents/`. Skills already lie there for all agents.

**The name** is `guidance-and-controls.toml`. We counted how often other names are taken in public code on GitHub, on 23 December 2026:

| Name | Files that have it |
|---|---:|
| `items.toml` | 1,810 |
| `configuration.toml` | 1,736 |
| `controls.toml` | 740 |
| `guidance.toml` | 110 |
| `guidance-and-controls.toml` | 0 |

`.agents/agents.toml` is used too, in 22 files. A name that is taken would make a program read a file that means something else.

**In one file, and not in two.** The two halves share the last line `[end]`. With two files, one of them could be missing, and nobody would notice.
