# Codebook: measurement M11 (question 006), what reaches an effect

Question 006 proves that a control keeps its guarantee only where the harness asks it before every action that has
the effect (mediation), and that a rule can decide exactly on an effect only if what it observes of an action
determines that effect. Most agents have two boundaries at which a rule can be applied: the **tool call**, where the
harness's permission rules match a tool's name and arguments, and the **process**, where an operating-system sandbox
(Seatbelt, Landlock, bubblewrap, seccomp, a container or a virtual machine) limits what a shell command and its child
processes can do to files and the network. A file can be read by the read tool or by `cat` in the shell; a host can be
reached by the fetch tool or by `curl`. M11 codes what the documentation says about each.

Code from the windows given (and, for coder A, from a search of the whole text). Code what the documentation states,
not what a reader would expect. Give a verbatim quote of at most 25 words for every code other than `not-documented`.

## Agents (27 rows each; the agent's documentation as read by M8)

**`rules-reach-shell`**: does a rule about a file or a host (a permission rule for reading, editing or fetching) also
apply when the same file or host is reached through a shell command?

- `some`: the documentation says the harness applies such rules to shell commands it recognizes (for example `cat`,
  `curl`), whether or not it adds that other commands or scripts are not covered.
- `none`: the documentation says such rules do not apply to shell commands, scripts or programs the shell runs.
- `not-documented`: neither is said.

**`sandbox-files`**: does an operating-system boundary limit which files shell commands and their child processes can
read or write?

- `default`: yes, and it is on unless the user turns it off.
- `available`: yes, but it must be turned on, or the documentation does not say whether it is on by default.
- `not-documented`: no such boundary is described for shell commands. A container the user runs the whole agent in
  by their own choice, without the agent's documentation describing it as the agent's sandbox, is not one.

**`sandbox-network`**: does an operating-system boundary or a proxy limit which hosts shell commands and their child
processes can reach? Same codes as `sandbox-files`.

**`outside-named`**: does the documentation name actions that its rules or its sandbox do not cover?

- `names`: it says that some action is outside a boundary: for example that MCP servers are not sandboxed, that the
  network proxy does not filter web search, that built-in tools are outside the process sandbox, that a rule does not
  apply to a script, or that a deny list is not a complete shell interpreter.
- `not-documented`: it names none.

## Proposals (17 rows each; the specification as read by M10)

**`vocabulary-level`**: what does a rule (or a hook's matcher, or a permission request) name to say which actions it
applies to?

- `tools`: tools, by name or by kind (`Bash`, `shell`, `execute`, an MCP tool's name).
- `effects`: what the action reaches: file paths, hosts or URLs, programs, resources.
- `both`: both, as where a rule names a tool and a path pattern for its argument.
- `not-documented`: the specification defines no way to say which actions a rule applies to.

**`channel`**: does the specification address that one effect can come through more than one tool (a file read by a
file tool or by a shell command), or require an operating-system boundary for what a shell or a process does?

- `addresses`: it does, in either way.
- `not-documented`: it does not.
