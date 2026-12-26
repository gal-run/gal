# gal numbers

Checks each number in your texts against where it comes from.

```
gal numbers                     every Markdown, HTML and text file here that git would take
gal numbers paper.md docs/      these files, and those of this folder
```

A number that is copied by hand goes stale when the calculation runs again. An agent copies numbers by hand too, and then says that it is done. So let a number name its source, in an HTML comment right after it. The page that is shown doesn't show the comment. In the text that you write, it looks like this:

> Checking took 1.0&lt;!--from results/time.json#/checking--&gt; of 5.7&lt;!--from results/time.json#/active--&gt; hours,
> 17.5%&lt;!--from results/time.json#/share as %--&gt; of them.

```
$ gal numbers
paper.md:1  the text says 5.7, and results/time.json#/active says 6.2
Checked 3 numbers: 1 with another value, 0 without a source that can be read.
```

It ends with 1 if a number differs, and with 2 if a source can't be read.

## The source

A file of your project, seen from the folder of the text:

- JSON, with the way to the field after `#`: `results/time.json#/runs/0/hours` (a [JSON Pointer](https://www.rfc-editor.org/rfc/rfc6901)).
- A file that holds only the number: `results/count.txt`.

A number counts as it is written, to its last digit: `5.7` says 5.66, and `5.70` doesn't. `1,234` and `1.5e-6` are read too. With `as %`, a share of 0.175 is written 17.5%.

Nothing outside of the folder is read, and only numbers are ever told. A comment inside code isn't checked, so you can write about them.

## As a check at the end of the work

```toml
[[control]]
on = { effect = "finish" }
decide = { program = "numbers" }
```

with `.agents/programs/numbers`:

```sh
#!/bin/sh
gal numbers 2>&1 && echo allow
```

`gal suggest --usual` offers both once a file of the project has such a comment. Then no agent finishes while a number and its source differ: it reads which line is wrong, and repairs it. To see that it holds, give it [two cases](try.md#a-rule-that-your-program-decides) and run `gal try --programs`.

## What it can't do

A number without a comment isn't checked, and a comment that is taken out isn't missed. LaTeX and PDF aren't read.
