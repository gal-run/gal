# Issues: what is broken and what needs doing

Our issues live inside git, next to the code, kept by [git-bug](https://github.com/git-bug/git-bug). There is no website to sign in to,
and GitHub's own issues are switched off.

## Read them

[open-issues.md](open-issues.md) shows the open ones, with nothing to install.

To have them all in your clone, closed ones too, and read them offline, get git-bug from [its releases](https://github.com/git-bug/git-bug/releases) (we use v0.12.0): download the file for your system, name it
`git-bug`, make it executable and put it in a folder on your `PATH`. Then, in your clone:

```sh
git bug pull                                          # fetch the issues
git bug bug status:open                               # list what is open
git bug bug status:open label:good-first-task         # list what suits a first patch
git bug bug show ISSUE                                # read one, by the first 7 characters of its number
```

A plain `git clone` or `git pull` does not bring the issues: `git bug pull` does. You need no account and no name for it.

## Report a bug, or suggest work

Send a plain-text message to the patch list, `patches@lists.gal.run`, with a subject that starts with `[BUG]` or `[IDEA]`. Say what you did, what you
expected and what happened, with the commit (`git rev-parse --short HEAD`) and your system. A maintainer reads it, files the issue and
answers on the list with its number.

You cannot push an issue yourself, because GitHub holds a read-only copy. An issue you make in your own clone stays there.

A report is public once a maintainer releases it, with your name and address as you sent them, and an issue's history cannot be erased. Leave out
passwords, keys and anything private. A security problem never goes here: see [`SECURITY.md`](../../SECURITY.md).

## Take one

Say on the list that you are working on it, so two people do not do the same thing. Nobody has to assign it to you. In your patch, name
the issue on a line of its own, above your sign-off:

```
Closes: git-bug ISSUE
```

A maintainer closes the issue when the patch is in `main`, and writes [open-issues.md](open-issues.md) again with
`python3 -I scripts/issues_page.py`.
