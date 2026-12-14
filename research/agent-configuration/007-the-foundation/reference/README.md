# Reference code of question 007

[`foundation.py`](foundation.py) implements [the draft](../spec/SPEC.md) for two agents, Claude Code and Codex. It is
one file, uses only Python's standard library, and needs bubblewrap on Linux for the process boundary.

```sh
python3 foundation.py resolve managed.toml user.toml project.toml > resolved.json   # the law over layers, highest first
python3 foundation.py compile claude resolved.json /path/to/workspace                # writes .claude/settings.json
python3 foundation.py compile codex resolved.json                                     # prints `codex -c` overrides
python3 foundation.py receipts /path/to/workspace                                     # what was delivered and decided
```

## What it compiles

**Claude Code** gets a `.claude/settings.json` with three parts:

- its own permission rules where its tools name their effects: `Read(./notes/**)` for a read control, `Edit(...)` for
  a write control, `WebFetch(domain:...)` for a connect control;
- a `PreToolUse` hook on every tool. It decides file tools on the file: the path after symbolic links, and the
  inode, so a hard link in the workspace is the file it names. It decides search tools by overlap, on absolute paths, and denies a search of a folder that holds a hard link to a
  protected file. It runs every
  shell command under bubblewrap, with every path a read control denies masked, every path a write control denies
  read-only, and every hard link to such a file in the workspace treated the same. It denies tools whose effects it
  cannot determine (`unknown_tools`);
- `SessionStart` and `UserPromptSubmit` hooks that deliver guidance;
- protection of the configuration itself. Writes are denied at both boundaries to `.claude/`, to `.foundation/`, to
  the resolved configuration and to `foundation.py`. The hook creates the two folders before it starts bubblewrap, so
  that they exist to be bound read-only.

An absolute target is written `//path` in Claude Code's rules, which read `/path` as relative to the settings file.

Every hook has `onFailure: "block"`, so a hook that cannot run blocks the call. Every delivery and decision is
appended to `.foundation/receipts.jsonl` in the workspace.

**Codex** gets a permission profile for its own sandbox:

- `deny` for each path a read control denies;
- `read` for each path a write control denies;
- the network proxy's domain rules for connect controls.

Relative targets are scoped to `:workspace_roots`. An absolute target is a key of its own.

## Limits

- **The hook can only allow a rewrite.** Claude Code and Codex both accept a rewritten command from a hook only with
  `permissionDecision: "allow"`. A wrapped shell command therefore skips an `ask` rule the user wrote for the shell.
  The protocols have no way to say "rewrite, and decide as you would have".
- **Globs are expanded when the command starts.** Bubblewrap masks the files that exist then, as Codex does. A file
  created later inside a masked folder is masked; one created elsewhere that matches a glob is not.
- **Hosts are not decided for shell commands.** Without a proxy, bubblewrap can remove the network (a control on
  `*`) but cannot tell hosts apart. Codex's profile can, through its network proxy.
- **Codex gets its sandbox only.** No hook is compiled for Codex, so its runs leave no receipts. Its own protection
  of `.codex` applies only when the folder exists.
- **Hard links outside the workspace are not found.** Bubblewrap masks paths. A protected file that also has a name
  outside the workspace can be read under that name. Only a boundary that decides on the file itself, such as a label
  attached to the inode, closes this route.

## Tests

`python3 -m unittest -v test_foundation` (21 tests). They cover:

- the law across layers, and globs inside and outside the workspace;
- decisions on file, search, listing and unknown tools, and on a symbolic link and a hard link;
- a search of the workspace's parent folder, and of a folder that holds a hard link;
- the configuration protecting itself, from the Write tool and from the shell;
- seven shell routes to a protected file, through real bubblewrap: `cat`, Python, a symbolic link, a hard link, a
  copy through `/tmp`, a recursive `grep`, and a glob-protected file;
- writes in and outside the workspace;
- receipts, delivery, both compilations with relative and absolute targets, and failing closed.
