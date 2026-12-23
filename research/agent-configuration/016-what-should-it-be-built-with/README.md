# 016. What should it be built with?

*Asked and answered 23 December 2026. [Registration](PROTOCOL.md), written before the measurement. [Data](data/).*

## Answer

**We keep all four: a command, Rust for it, a Go service that keeps files, and a web app in Next.js. Each meets every need that we fixed before measuring. The service met them only after we
changed it.**

That isn't the same as "the best". Go and JavaScript would have met the needs of the command too. For the web app a simple template does the same page with a twentieth of the memory. The
tables below say what each choice costs us.

## A. Why a command

Four things have to be done: read the files, close a file, start the agents to test them, and show the result to a team ([015](../015-how-should-a-person-meet-it/)). This is reasoning, not
a measurement.

| Form | Reads your files | Writes a lock | Starts your agents | Runs in a pipeline | Works for every agent |
|---|---|---|---|---|---|
| **a command** | yes | yes | yes | yes | yes |
| a web page | only what you upload | no | no | no | yes |
| an extension of one editor | yes | yes | yes | no | only in that editor |
| a program between the agent and its model | no | no | no | in part | in part |
| a skill inside the agent | yes | yes | only itself | in part | no: it is advice, and the agent may not follow it |

Only a command does all of it. A web page is better for one thing, showing a team what was found, so that is all that ours does.

## B. Why Rust

The same small program in four languages: walk a project, read each settings file, print a line for each. The four print the same bytes. 100 runs each. *One file* means what a person can
start on a computer without the language.

| | Rust | Go | JavaScript | Python |
|---|---:|---:|---:|---:|
| 5,000 files, 95 of 100 runs end within | 8.7 ms | 12.1 ms | 42.9 ms | 35.9 ms |
| the same as one file | 9.4 ms | 12.3 ms | 37.8 ms | **163.6 ms** |
| size of that file | 0.6 MB | 2.4 MB | 126.1 MB | 12.1 MB |
| 2,000 damaged files: said *fine* and it isn't | 0 | 0 | 0 | 0 |
| packages by other people | 11 | 1 | 1 | 0 |
| built on this computer for how many of five systems | 2 | 5 | 1 | 1 |
| **meets the needs** | yes | yes | yes | no, as one file it is too slow |

The real `gal` answers for 5,000 files within 30.0 ms, is one file of 5.4 MB, and judged all 2,000 damaged files as the agents do.

So Rust stays. What decides nothing but is good to know:

- **For Rust:** Codex is written in Rust, and we read its settings with the same library as Codex. That matters: with an older version of the library we called a file broken that Codex
  accepts. We found it here and corrected it.
- **For Go:** one computer builds it for Linux, macOS and Windows. For Rust we need more tools, or a Mac. The real command also has 73 packages by other people.

## C. The service: right after a change

The first version read every report to make the list. With 1,000 projects and 16 people at once, the list took 373 ms, over our limit of 100. Now each file begins with one line for the list.

| 95 of 100 requests end within | One after the other, before | 16 at once, before | One after the other, now | 16 at once, now |
|---|---:|---:|---:|---:|
| the list of 1,000 projects | 89.9 ms | **372.7 ms** | 11.5 ms | 40.9 ms |
| one project | 0.5 ms | 8.3 ms | 0.6 ms | 7.4 ms |
| a new report | 0.8 ms | 8.2 ms | 3.2 ms | 10.4 ms |
| the list of 10,000 projects (not a need) | 962 ms | 2,120 ms | 132.5 ms | 274.3 ms |

A new report takes longer now, because the service waits until the report is safely on the disk. We stopped the service hard 200 times while it was writing. It had answered *kept* 6,635 times. Every
report could be read afterwards, and no half-written file was left. The first version left 41.

So files are enough, and no database is needed for a team. With 10,000 projects the list takes longer than a person waits without noticing.

## D. The web app: kept, and the hardest one to defend

The page of one project, made by our web app and by a Go program of 105 lines with the same words.

| | Next.js, ours | Go template |
|---|---:|---:|
| what the browser gets | 118.8 kB | 10.4 kB |
| 95 of 100 requests end within | 11.5 ms | 2.8 ms |
| memory | 368 MB | 17 MB |
| packages by other people | 16 | 0 |
| something else to install on your server | Node 24 | nothing |
| a script in a name | shown as text | shown as text |

It meets both needs, so by our rule it stays. But a team that runs it itself would have an easier time with one program. **If we rebuild a part, it should be this one**, and the page above is
most of the work.

## What we expected, and what we found

| Expected | Found | |
|---|---|---|
| Rust and Go pass all needs of the command | they do | right |
| Python and JavaScript can't be one file | both can. Python is then too slow, JavaScript isn't | **wrong** |
| Python is too slow on the large project | not as a script: 35.9 ms | **wrong** |
| The service passes with 1,000 projects | it failed with 16 people at once | **wrong**, and corrected |
| The web app passes, and a template needs less of everything | both | right |
| The web app is the hardest to defend | yes | right |

## Where each choice of the product stands

| Choice | Study | How firm |
|---|---|---|
| which problem to solve | [014](../014-how-does-it-reach-everyone/) | measured on 320 reports, not by asking people |
| two questions, four commands | [015](../015-how-should-a-person-meet-it/) | derived from 014 and tested on real agents. Whether people find it simple isn't measured |
| a command, and a web page for teams | this one, A | reasoning |
| Rust, Go, files instead of a database | this one, B and C | measured |
| Next.js | this one, D | measured. It passes, and a simpler one passes too |
| the names `scan`, `lock`, `try` and `send` | [017](../017-which-words-and-colours/) | no shared word exists. That no slip runs another command is proved |
| the colours | [017](../017-which-words-and-colours/) | calculated for the web app and eight terminals, and changed |

## What this doesn't show

- One Linux computer. Nothing here was measured on a Mac or on Windows.
- An AI wrote the four programs. Somebody who knows one of the languages well could write a faster one.
- The needs are ours. Other needs could give another answer.
- Nobody was asked whether they prefer a command to a page.

## Changes to the plan

- The sample settings for Codex lacked a line without which Codex doesn't start. We added it and measured the languages again. The first run is not used on this page.
- The service was measured twice: [before](data/service-before.json) and [after](data/service.json) the change.

## Reproduce

```sh
bash check.sh                                   # the numbers on this page, from the data
study/build.sh WORK                             # the four programs, each as one file and for five systems
python3 study/measure.py language WORK GAL      # then: install, service, web
```
