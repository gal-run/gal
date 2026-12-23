# 016. What should it be built with?

*Registered 23 December 2026, before anything below was measured. It takes the place of the product questions P005 (which language) and P006 (which backend), and of the part of P002
(which form) that [015](../015-how-should-a-person-meet-it/) left as an argument.*

## Why now

Every choice in the product needs a written reason. Four had none: a command line, Rust, a service in Go that keeps files, and a web app in Next.js. They came from what we had or from
a direction, and no study compared them with anything else.

## The rule that decides

The product exists already, and its tests pass. So the question isn't which tool is best. It is whether the one we have meets the needs.

1. **It meets every need**: we keep it, and write down what another choice would have saved.
2. **It fails a need that another choice meets**: we change it, or write down how we meet the need in another way.
3. A need is fixed below with its number, before the measurement. Whatever we measure beside the needs is told and doesn't decide.

## The needs

| Need | Where it comes from | Passes when |
|---|---|---|
| A. The form reaches the files, the agents and the pipeline | 015's four operations | it can do scan, lock and try on the reader's own computer |
| B1. An answer before the reader notices | 015: the first answer | 95 of 100 runs of the program end within 100 ms, on a project of 5,000 files |
| B2. Nothing else to install | 014: half of the reports about loading are from people who had just set something up | one file, on a computer without the language |
| B3. A broken file never breaks the answer | 014: a broken settings file is one reason that nothing loads | no crash and no wrong "fine" in 2,000 damaged settings files |
| C1. A team's projects open at once | 100 ms again | 95 of 100 requests end within 100 ms with 1,000 projects: the list, one project, and a new report |
| C2. A stop in the middle loses nothing | a report is written while a computer goes down | after 200 hard stops while writing, every report on the disk can be read |
| D1. A page opens on a slow phone | the same people | the page's own files are under 200 kB as sent |
| D2. A page of another person can't run code | names in a report come from outside | a name with a script in it is shown as text |

100 ms is the limit below which a person feels that a thing answers at once ([Nielsen 1993](https://www.nngroup.com/articles/response-times-3-important-limits/), after Miller 1968).

## What is measured

**A, the form.** No measurement: for each form, what it can reach. A command, a web page, an extension of one editor, a program between the agent and its model, and a skill inside
the agent.

**B, the language of the command.** The same small program in Rust, Go, Python and JavaScript. It does the part of `gal scan` that costs time: it walks a folder with the same limits,
reads each JSON and TOML file and each skill's header, and prints a line for each. The four must print the same bytes, or the comparison doesn't count. Measured: 100 runs each in
turn, on a project of 5,000 files and on one of 10. Beside the needs: the size of what a person installs, the number of packages by other people, the lines, and for how many of five
systems (Linux and macOS on two processors, Windows on one) this Linux computer can build it without tools from elsewhere.

**C, the service.** The real one, with 1,000 and then 10,000 projects of the size that `gal scan` writes: 200 requests of each kind, one after the other and 16 at once. Then 200
hard stops while it writes.

**D, the web app.** The real one, against the same project page made by the Go service from a template. Measured: what the browser gets, the packages by other people, and the
memory.

## What I expect

Rust and Go both pass B. Python and JavaScript fail B2. JavaScript passes B1 on the small project and Python doesn't on the large one. The service passes C1 with 1,000 projects and
fails it for the list with 10,000, because the list reads every file. The web app passes D, and the template needs less of everything. So I expect that we keep all four, and that
the web app is the hardest one to defend.

## What this can't show

- One Linux computer. Nothing is measured on a Mac or on Windows.
- One person wrote the four programs, an AI. Somebody who knows one of the languages better could write a faster one.
- Whether people prefer a command to a page. Nobody was asked.
- What it costs to find people who can work on it.
