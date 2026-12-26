# gal time

Shows where the time of your agents went.

```
gal time                        every session of the last 7 days
gal time --days 30              of the last 30
gal time path/to/project        only the sessions that were started there, or below
gal time SESSION.jsonl          one session
```

```
$ gal time
Where the time of your agents went in the last 7 days
5 sessions (Claude Code 3, Codex 1, GAL Raptor 1), 11:29 added up (hours:minutes)

  waiting for your answer     4:22   38 %
  programs running            2:39   23 %
  the model at work           1:49   16 %
  the agent had stopped       2:39   23 %

You were asked 3 questions. The longest waited 3:32 for your answer, the middle one 0:47.

By folder      in all  your answer  programs    model  stopped
~/work/shop      9:28         4:19      1:44     1:11     2:14
~/work/api       2:01         0:03      0:55     0:38     0:25

Stopped means that the agent had ended its turn, also if work that it left in the background still ran. A wait for your permission counts as a program's time.
```

## What the four mean

| | |
|---|---|
| **waiting for your answer** | the agent had asked you a question (`AskUserQuestion` in Claude Code, `request_user_input` in Codex) |
| **programs running** | a command or a tool was running, or waited for your permission: the lists don't tell these two apart |
| **the model at work** | the model was thinking and writing |
| **the agent had stopped** | it had ended its turn, and the next message hadn't come yet. Work that it left in the background counts here too |

Agents that work side by side are each counted, so the sum can be longer than the day. Helpers (subagents) have lists of their own. They aren't counted, so no time is counted twice. A session that you resumed or forked can begin with the lines of the one before; they are counted once.

## What it reads

| Agent | Where it keeps its sessions |
|---|---|
| Claude Code | `~/.claude/projects`, or `CLAUDE_CONFIG_DIR` |
| Codex | `~/.codex/sessions`, or `CODEX_HOME` |
| GAL Raptor | `~/.local/share/gal-raptor/engine-home/sessions`, or `GAL_RAPTOR_ENGINE_HOME` |

Of these lists `gal time` takes the times, the names of tools and the folders. It never takes a text, keeps nothing and sends nothing. Gemini CLI and OpenCode aren't read yet.
