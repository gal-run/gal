# Written but Not Read: How Project Configuration Gets Lost in Coding Agents

GAL Research · 23 December 2026

## Abstract

Developers write files such as `AGENTS.md` and `CLAUDE.md` to tell coding agents how to work in a project. Research on these files asks what they contain and whether models obey them. Both questions assume that the text reaches the model. We test that assumption. We started Claude Code and Codex on copies of the instruction files of 782 public projects and read what each program would send to its model. In 24.3% of the projects that have such files (95% interval 21.3 to 27.5), a team that uses both agents loses some of them: `AGENTS.md` doesn't fully reach Claude Code in 10.5% of the projects that have it, Codex cuts it off in 4.3%, and in 11.1% of the projects Codex gets no instructions at all. Only the cut comes with a warning. The documentation of 27 agents shows why, and six agents that we ran on the same files gave four different readings. Such a loss has an exact price. For a decision that can't be worked out from the task, the best possible chance of the wanted result is $P = 2^{-m}$, where $m$ is the number of bits that didn't arrive. No agent can beat this limit, and three models that we measured sit on it, the strongest no higher than the smallest. The loss can be found without asking a model: a program that applies each agent's rules, corrected against the real agents, agrees with them in 1,719 of 1,728 cases. We conclude that agents should report what they received, and that studies of instruction files should check it.

## 1. Introduction

A team keeps its rules for coding agents in `AGENTS.md`, an open format that many agents read [1]. One developer adds a `CLAUDE.md` with two lines about their own setup. From then on, Claude Code reads the two lines and no longer reads `AGENTS.md`. It gives no warning. The rules are still in the project, still reviewed and still kept up to date. They are written, but not read.

Files like these are now common. Studies have described their content [2, 3, 4], the mechanisms around them [5], their mistakes [6] and how they age [7]. Others have measured whether they help [8, 9] and whether models follow them [10, 11]. All of this work starts from a file in a repository or from a text that is known to be in the model's input. The step between the two has received little attention. It is carried out by the *harness*, the program around the model [12]. Each harness has its own list of file names, its own order and its own limits.

This paper is about that step. Our claim is that **a configuration that is written isn't yet a configuration that arrives, and that the difference is common, mostly silent and detectable.** We make six contributions:

- a small model of agent configuration that separates arrival from obedience and enforcement, with machine-checked statements about what can be known (Section 2);
- a limit, $P = 2^{-m}$, on what any agent can achieve when part of its configuration is missing, proved and then tested on three models (Sections 2 and 7);
- a comparison of what 27 agents document that they read (Section 4), and of what six of them do with the same files (Section 5);
- the first measurement, to our knowledge, of how often the instructions of real projects fail to reach two widely used agents, on 782 public projects (Section 6);
- evidence that arrival matters in software tasks and to users, from 86 paired tasks and 320 problem reports (Section 7);
- a method that finds the loss without a model, tested against the real agents and against the makers' own diagnostic programs (Section 8).

## 2. A model of agent configuration

An agent is a model inside a harness. We build on two earlier studies. The [first](../001-what-is-it-called/) asked what people write for an agent, and what to call it. *Agent configuration* is everything that a person or an organization writes, outside the model's weights and the harness's code, that changes what an agent reads, what it can do or what it may do. It has two halves. The model reads the *guidance*, such as instruction files and skills. The harness enforces the *controls*, such as permissions, hooks and a sandbox. The [second](../002-what-are-the-parts/) sorted the 19 kinds of mechanism that makers document. Each does one or more of nine things to the agent, and reaches it in one of five ways.

Let $c$ be the configuration. For a task $t$,

$$\mathit{result}(c,t) \;=\; \mathit{control}_{c}\bigl(\,\mathit{model}(\mathit{received}(c),\,t)\,\bigr).$$

The configuration appears twice, once for each half. Inside is the guidance: the text that the model receives. Outside are the controls: what the harness permits, whatever the model proposes. This gives three separate questions. Does the text arrive (*received*)? Does the model act on it (*model*)? Does a rule hold against the model (*control*)? This paper answers the first. Figure 1 shows where it stands between the others. The equation shows one step of work. An agent repeats it, and what a step brings about can be part of what the next one receives.

![**Figure 1.** From a written file to an agent that acts on it. This paper measures the two steps in the middle. Percentages are of the 656 projects with an `AGENTS.md`.](figures/steps-wide.svg)

The equation defines the parts. It doesn't predict what a model will do. Four consequences hold for every agent and every model. We state them in words here, and Appendix A gives the formal versions, which we checked in Lean 4 [13].

**Proposition 1 (arrival comes first).** If two configurations are received as the same text, every model proposes the same for both. What doesn't arrive can't matter inside.

**Proposition 2 (files don't tell).** If two agents receive different text from the same project, no check that sees only the project's files is right about both. A check that also knows something about the agent, such as its name and version, can be right about all agents exactly when agents that look the same to it receive the same.

**Proposition 3 (a receipt is enough).** A record of what an agent received answers the question for every agent, including later versions.

**Proposition 4 (loss in a move).** The files can be rearranged for another agent without loss exactly when that agent can receive everything that the first one received. No migration tool can change that.

The proofs are short. Their use is to say which kind of evidence can answer which question. We therefore read what agents send, and use documentation only as a hypothesis.

**What a loss costs.** Imagine a person who chooses left or right by tossing a coin, and tells nobody. The cleverest agent there can be is right half of the time. With two coins, it is right a quarter of the time. Its ability doesn't matter, because the answer isn't there. Many project decisions are of this kind: a naming convention, a choice of library, a folder that must stay untouched. Let such a decision have $2^k$ equally likely options, given the task and everything that the model knows. Let what the agent receives distinguish $2^r$ groups of them. Then $m = k - r$ bits are missing, and

$$P \;=\; 2^{-m}$$

is the best chance, over all agents, of the wanted result.

**Proposition 5 (the limit).** No agent is right more often than $P$, and some agent reaches it. A later step raises it only if it knows more about the decision than the agent received. With $n$ tries it rises at most $n$ times.

This is the guessing probability of information theory [14]. If the options aren't equally likely, $m$ is the conditional min-entropy. We don't claim the mathematics. We claim that it is a good measure of a configuration, for three reasons. It says what is worth writing: only what the model couldn't have worked out. It holds for agents that don't exist yet, because it assumes nothing about them. And it makes a prediction that can be tested, which Section 7 does.

**Which forces act.** Text isn't the only way to give an agent a decision. A person can also write it into a control, as with a formatter that sets the quotes. And the agent can find it out while it works, from a file, from a refusal or by asking. The same law counts all three.

**Proposition 6 (bits add up).** Let $t$ bits be told, $f$ found and $e$ enforced. No agent is right more often than $2^{-m}$ with $m = k - (t + f + e)$, and there are cases in which this is reached. Bits that say the same thing count once. A control that can only refuse adds nothing at the first try. Its refusal is an answer, from which the agent can learn for the next.

**Proposition 7 (reach).** What the tools can't do, or the controls don't permit, doesn't happen, however much the agent knows.

So three things act on the result: what an agent knows, what it can do and what it may do. The choice of the model changes $k$, and the number of steps changes $f$. A program around a model has no fifth place to act, since it can only make the input, choose the model, carry out its answer and decide when to stop. Bits don't show one difference: a control can hold for every model, and a text can't.

## 3. Questions and method

We ask five questions:

- **RQ1.** What do coding agents say they read?
- **RQ2.** What do they receive from the same files?
- **RQ3.** How often is text lost in real projects?
- **RQ4.** Does the loss matter, and do people report it?
- **RQ5.** Can it be detected without asking a model?

**Table 1.** The data behind each question. All were collected in December 2026.

| Question | Unit | Size | How it was measured |
|---|---|---|---|
| RQ1 | agents × kinds of file | 27 × 8 | two AI coders read the makers' documentation, with adjudication |
| RQ2 | agents × file layouts × folders | 6 × 128 × 4 | the first request or the shipped loader of each agent |
| RQ3 | public projects | 782 | the input that Claude Code and Codex prepare for their model |
| RQ4 | answers of three models | 10,368 | made-up decisions with a known number of missing bits |
| RQ4 | real instructions | 694 | two models guess the hidden text |
| RQ4 | paired tasks | 86 | the project's tests and a required answer format |
| RQ4 | problem reports from 16 trackers | 320 | random sample per tracker, sorted by topic |
| RQ5 | files × agents | 1,728 | our program's answer against the real agent |
| RQ5 | planted faults | 12 | three diagnostic programs on the same projects |

**Agents.** The panel of 27 was fixed in our first study by a written rule and doesn't represent market share. RQ3 and RQ5 use Claude Code 2.1.357 and Codex CLI 0.179.0.

**Projects.** We drew two samples from GitHub's public search. Both exclude forks and archived projects and require a change since 1 December 2026. *Popular* is the 1,000 projects with the most stars. *Ordinary* takes 100 random creation days between 2015 and 2026 and up to ten projects with 100 to 999 stars for each day, 907 in total. Of these 1,907 projects, 782 have text in at least one of the instruction files that we read (542 popular, 240 ordinary).

**Reading what is sent.** For each project we made a folder with only its instruction files and started both agents there. Claude Code sent its request to a server on our own computer instead of the maker's. Codex printed the input that it would send. No model was asked, no account was used, and nothing else from the projects was copied, so none of their code or settings could run. A file *arrives whole* if at least 95% of its lines and its last line are in the input, whether they come from that file or from a copy of it. If fewer than 10% of the lines that no other file has are in the input, it doesn't arrive. Anything between arrives in part. The names of the projects stay private.

**Statistics.** Shares carry 95% Wilson intervals [15]. For the reports, each tracker has the same weight and the intervals come from resampling.

## 4. RQ1: What agents say they read

![**Figure 2.** What 27 agents document about files that were made for another agent. *Copies it once* means that a command brings the content over, and later changes don't follow.](figures/reads.svg)

Figure 2 shows eight kinds of configuration. Two are close to shared by all: 21 of 27 agents read `AGENTS.md` and five more read it with limits, and 24 read the Agent Skills format as written [16]. Everything else splits the panel. Seven agents read `CLAUDE.md` directly and eight with limits. No agent reads another's list of tool servers in place, and 13 can copy it. For hooks, the documentation of 15 agents doesn't say.

*With limits* hides the cases that matter most here. Claude Code reads `AGENTS.md` only if the project and the folders above it have no `CLAUDE.md` [17]. Codex stops after 32 KiB of project instructions unless the user raises the limit [18]. Both rules are documented. Neither is visible from the project.

> **Finding 1.** The formats are shared, but the reading rules aren't. 26 of 27 agents read `AGENTS.md`, and they differ in when they read it and how much.

## 5. RQ2: What agents receive from the same files

We gave the same made-up project to six agents: Codex CLI 0.177.4, Pi 1.10.0, OpenHands SDK 1.71.1, Kimi CLI 1.52.0, Mistral Vibe 3.2.3 and Gemini CLI Core 0.73.0, the last set up to read `AGENTS.md`. Seven places in the project could hold an instruction file. We tried all 128 combinations and started each agent in four folders. Every file contained its own marker, so the input shows which files arrived and in what order.

![**Figure 3.** The same files, six agents. (a) One project with two files, started in the folder that holds the second. (b) For 3,840 moves, the least change to the files that keeps everything the first agent received.](figures/clients.svg)

Two files are enough to separate the agents into four groups (Figure 3a). Pi received both, OpenHands one, Codex the other, and the remaining three received neither. All six had started without an error.

We then asked what a team loses when it changes agents. There are 30 ordered pairs of agents and 128 layouts, which gives 3,840 moves. Copying the files unchanged preserves everything in 1,352 of them (35%). Renaming files within their folder raises that to 2,413 (63%), and leaving some out to 2,847 (74%). For the other 993 (26%) none of these changes is enough. This is the situation of Proposition 4, within the changes that we allowed.

> **Finding 2.** Six agents gave four different readings of the same two files. Copying the files to another agent preserved every reading in about a third of the moves.

## 6. RQ3: What is lost in real projects

Made-up projects show what can happen. To see what does happen, we started Claude Code and Codex on the instruction files of 782 real projects. 656 of them have an `AGENTS.md` with text. 738 have at least one of `AGENTS.md`, `CLAUDE.md` and `.claude/CLAUDE.md`.

![**Figure 4.** What two agents receive from real projects. The first two rows cover the projects with an `AGENTS.md`, the last two all projects with one of the three files.](figures/projects-wide.svg)

**Hidden by another file.** In 69 of 656 projects (10.5%), `AGENTS.md` doesn't fully reach Claude Code: 65 times not at all, and four times in part. A `CLAUDE.md` takes its place. In 41 of the 69, that `CLAUDE.md` mentions `AGENTS.md` in a sentence. The writer knew about the other file. A sentence, unlike an import, only gives the model a name. The model may open the file later, but at the start its text isn't there.

**Cut off.** In 28 of 656 projects (4.3%), Codex drops the end of `AGENTS.md` because of its limit. Long files grow at the end, so the newest rules can be the first to go. Three of these projects watch the size: two say in the file that they raised the limit on their own computers, and one fails its build above 40,000 characters. All three files are cut. The two have even outgrown the raised limits.

**Never looked for.** 82 of 738 projects (11.1%) have only a `CLAUDE.md`. Codex receives none of it. In the other direction we found no such case: Claude Code received at least part of the instructions in all 738 projects.

**Table 2.** The three losses by sample: the percentage of projects, with its 95% interval.

| Loss | Popular | Ordinary | All |
|---|---:|---:|---:|
| Hidden | 10.3 (7.9–13.4) | 11.1 (7.3–16.3) | 10.5 (8.4–13.1) |
| Cut off | 4.3 (2.8–6.5) | 4.2 (2.1–8.1) | 4.3 (3.0–6.1) |
| Never looked for | 8.1 (6.0–10.8) | 17.7 (13.4–23.2) | 11.1 (9.0–13.6) |
| Any of the three | 21.5 (18.1–25.3) | 30.3 (24.7–36.5) | 24.3 (21.3–27.5) |

Taken together, a team that uses both agents loses some of its instructions in 179 of 738 projects (24.3%). The three causes don't overlap in our sample. The first two are about as common in popular as in ordinary projects (Table 2). The third is more common in ordinary ones.

**What the agents say.** We repeated each kind of loss in a made-up project and looked for a message. Codex reports a cut: it prints how many bytes of `AGENTS.md` it loaded and asks to shorten the file. For the other two kinds we found none. Claude Code doesn't mention an `AGENTS.md` that a `CLAUDE.md` hides, neither when run by a script nor on its screen, and its list of memory files shows only `CLAUDE.md`. Codex doesn't mention a `CLAUDE.md` that it passes over. These two kinds make up 151 of the 179 projects.

Not every loss is a mistake. A project may be written for one agent on purpose, and a short `CLAUDE.md` may be meant to replace the longer file. The files don't tell us which.

> **Finding 3.** In about one of four projects with instructions for agents, a team that uses both Claude Code and Codex works with less than what was written. In five of six of these cases neither agent mentions it.

## 7. RQ4: Does it matter?

**The limit, measured.** Do real agents reach the limit of Section 2, and does a better model pass it? We made up 64 modules per request, each with 16 possible names, and drew the right one at random. The project's instruction file left 1, 2, 4, 8 or all 16 names open, so 0 to 4 bits were missing. The task listed all names and asked for the right one. We asked Claude Haiku 5.5 and Claude Opus 5.6 in Claude Code, and GPT-6.3 Astra in Codex, all without tools.

![**Figure 5.** The share of right answers when 1 to 4 bits don't arrive, with 95% intervals for all three models together. The black steps are $P = 2^{-m}$. Each model gave 384 answers per point.](figures/limit.svg)

The three models lie at the limit (Figure 5). Together they were right in 52.2% of the answers with one bit missing, 24.7% with two, 11.5% with three and 7.4% with four, where the limit is 50, 25, 12.5 and 6.25%. With nothing missing they made no error in 384 answers. The strongest model wasn't better than the smallest. When the complete file was written but hidden by another file, as in Section 6, the models were right in 21 of 384 answers. That is the result of having written nothing.

These numbers come from a repetition. In a first run of 128 answers per point, two of 12 intervals missed the limit, one above and one below, and our registered rule allowed for one. We registered a repetition with new names and a rule that allows for 12 comparisons, and let it decide. All 12 intervals then contained the limit.

**The forces, measured.** We repeated this with two missing bits and gave the models one more bit in different ways, with 384 answers of each model for each way ([study 021](../021-which-forces-act/)). With the text alone, where the limit is 25%, Opus was right in 25.0% and Astra in 25.8% of the answers. A control that put one bit into the result raised this to 48.4% and 50.8%. Hearing which answers were wrong and trying again gave 50.8% and 49.7%, and one yes-or-no question of their own gave 49.7% and 51.8%. The limit of all three is 50%. So a bit counts the same, whether it is told, found or enforced. Haiku lay below the limit, with 19.5%, 41.1%, 45.3% and 35.4%. In one request it ignored the file, and it asked questions that were worth less than a bit. No model was above the limit.

**Bits in real instructions.** The names above are made up. What does a real instruction hold? From the files of our 782 projects we took 694 decisions with a closed choice, such as the package manager, the indentation or the line length. We hid the text and asked two models to guess it ([study 022](../022-how-many-bits-does-an-instruction-hold/)). With the project's name and the names in its top folder, Opus 5.6 was right in 92.2% and Astra in 87.3%. So 0.12 and 0.20 bits were left for the text to say, on average. Most such lines repeat what the model would have guessed. The few that it gets wrong are the ones worth writing, and those that must arrive. That may be one reason why a loss goes unnoticed. Open decisions, such as a design, have no list of choices, and we couldn't count their bits.

**A software task.** Two studies found that instruction files don't generally raise the share of solved tasks [8, 9]. The limit offers a reason: a file that repeats what a model can find in the code adds no bits. It also says when a file should help, namely when it states a convention that nobody can guess. We tested such a rule. From SWE-bench Verified [19] we took 92 issues in nine projects. The answer to each had to use one of two formats, one bit, and the task named both without saying which one the project accepts. In one condition a sentence in the project's `AGENTS.md` gave the answer. In the other the file was empty. The agent was Codex CLI 0.177.4 with GPT-6.3 Astra and no tools. An interruption of the computer left 86 complete pairs.

**Table 3.** The effect of one delivered sentence, out of 86 paired tasks.

| Outcome | With it | Without | Only with | Only without |
|---|---:|---:|---:|---:|
| Right format | 86 | 40 | 46 | 0 |
| Passes the tests | 68 | 67 | 3 | 2 |
| Both: accepted | 68 | 30 | 40 | 2 |

The quality of the code was the same: 68 and 67 changes passed the tests (Table 3). What changed was how many could be accepted, from 30 to 68. Without the sentence the format was right in 40 of 86 cases (46.5%), near the 50% that the limit allows. In 24 of the 40 tasks won, the edit itself was identical. The convention is artificial and the size of the effect follows from its design. The experiment shows a mechanism and not how often it occurs. If a project depends on a fact that a model can't guess, a file that doesn't arrive costs as much as one that was never written.

![**Figure 6.** What 87 reports about configuration are about, with 95% intervals. Problems of arrival, or of knowing what is in effect, are in blue. The number of reports is on the right.](figures/reports.svg)

**Reports.** We drew 20 reports at random from each of the public trackers of 16 agents, among those that mention a configuration word. 87 of the 320 concern configuration (Figure 6). The largest group, 30.2% (16.4 to 45.7), says that a file, hook, skill or setting was not loaded or was cut off. Next come rules that aren't enforced, with 20.0% (9.3 to 32.0). The intervals overlap, so the order isn't certain. Another 6.5% ask what is in effect at all. These are the cases that somebody noticed. A silent loss that nobody notices leaves no report.

> **Finding 4.** Every missing bit halves the chance of the wanted result, and a stronger model doesn't change that. In software tasks one sentence that arrived more than doubled the accepted changes. Files that aren't loaded are the most frequent problem in our sample of reports.

## 8. RQ5: Can it be detected?

By Proposition 2, a check needs to know the agent. We built one from the documentation: `gal scan` reads a project and says, for each agent, which files arrive whole, in part or not at all. It applies each agent's rules for names, order, imports, links and limits, and never asks a model.

**Documentation wasn't enough.** We first compared the program with the two real agents on 17 made-up projects. It was wrong in 6 of 30 answers. One cause was the rule from Section 1: Claude Code 2.1.357 also skips `AGENTS.md` when a `CLAUDE.md` lies in a folder *above* the project. After the corrections all 42 answers of a larger set agreed.

**Real projects.** On the 782 projects, the program and the agents agree in 1,719 of 1,728 cases (99.5%). This isn't an independent test, because the same projects showed us further errors: 17 answers differed before the last corrections. In eight of the nine that remain, a few lines occur in two files, and the program and our measure disagree on *in part* and *not at all*. In the last, `AGENTS.md` is almost completely repeated in `CLAUDE.md`.

![**Figure 7.** Twelve projects with one planted fault each, and which program reports it.](figures/faults.svg)

**The makers' own programs.** Both makers ship a diagnostic command. We planted 12 faults, one per project, and ran `claude doctor`, `codex doctor` and our program (Figure 7). `claude doctor` found two of the eight faults that affect Claude Code. `codex doctor` found two of the six that affect Codex. Both find files that can't be parsed. Neither says anything when a correct file never arrives. Our program found 11 of 12 and missed a misspelled setting, which `codex doctor` reported. It also raised one false alarm on two projects without a fault, which we have since corrected. We chose the faults and knew what our program looks for, so this comparison shows what is left out and not how often it matters.

> **Finding 5.** The loss is predictable from the files and the agent's version, without a model. Rules taken from documentation have to be tested against the real agent. The makers' programs don't report files that never arrive.

## 9. Discussion

**For people who write these files.** Write only what you decided and nobody could work out: everything else adds no bits and takes space. Keep one text and connect the others to it. If a `CLAUDE.md` is needed beside `AGENTS.md`, import the file with a line that says `@AGENTS.md`, or make one a link to the other. A sentence that mentions the file isn't enough. Keep the shared file below 32 KiB, or raise Codex's limit in the project's settings. That one line brought the whole file in all 27 projects where we tried it. Codex heeds it only in a project that its user trusts, so put the rules that matter first.

**For makers of agents.** The remedy is a receipt: a command that lists, without asking a model, each instruction file that was found, whether it was sent whole, and what took the place of what. By Proposition 3 this settles the question for every version, and it needs no agreement between makers. Codex shows the way: it warns when it cuts a file, and prints its input with a debugging command. A warning when one instruction file hides another would address the most frequent loss that we saw in Claude Code.

**For researchers.** A study that finds no effect of an instruction file can have three explanations: the text wasn't there, it told the model nothing new, or the model ignored it. Reporting the agent's version and a check of the input settles the first. Asking the same questions without the file measures the second. The same holds for counting files in repositories. A file in a repository is evidence that somebody wrote it, and not that an agent read it.

**When models get better.** A better model needs fewer bits, because it can work out more. It never needs none, as long as people decide something freely. We therefore expect instruction files to become shorter and their arrival to matter more, since what remains in them is what can't be guessed.

**For standards.** A shared format isn't enough for shared behaviour. `AGENTS.md` succeeded as a name and a format. What is missing is the reading rule: which file wins, how files add up, what happens at the limit, and what is reported.

## 10. Threats to validity

**What we measured.** We read the input at the start of a session, in the project's root folder. Files in subfolders, which some agents load later, aren't counted. A model may still open a file that is only named. Our measure compares lines, so a rewritten text would count as lost. We looked for messages at the start of a session and in one list, and a program may say more elsewhere.

**The forces.** That a program around a model has four places to act is proved for our definition of a run. That a real harness is such a program is an argument. In the experiment a script played the control. The answers in one request aren't independent, and Haiku's 50 errors came from a single one. The real instructions all had a closed choice and came from public projects, which a model may remember.

**Whether a loss is a fault.** Some projects support one agent on purpose. Our 24.3% therefore describes what a team with both agents would meet, and doesn't count mistakes. We don't know how many teams use both.

**Samples.** Both samples come from public projects on GitHub with at least 100 stars. Private projects may differ. The numbers hold for two agents, in one version each, on Linux with default settings, and versions change every few days. We copied no settings, and a project can raise Codex's limit there. None of the 28 projects does.

**The limit.** Our test used decisions that were made up so that the bits could be counted. For real instructions we counted single lines with a closed choice, and not a whole file. In real work an agent can be far below the limit, because it misreads, forgets or ignores what it received.

**AI as a reader.** Two AI coders read the documentation, and an AI sorted the reports and wrote the comparison program. Agreement between the coders was moderate for some codes (Cohen's κ 0.695 for the codes behind Figure 2). Coders built on similar models can share an error.

**Our interest.** We develop the program in Section 8. The faults in Figure 7 are our choice. The data and scripts are public so that others can choose differently.

## 11. Related work

**What instruction files contain.** Chatlatanagulchai et al. describe 2,303 files from 1,925 repositories [2] and earlier 253 `CLAUDE.md` files [3]. Mohsenimofidi et al. study adoption in 466 projects [4]. Galster et al. identify eight mechanisms in 2,853 repositories and describe `AGENTS.md` as a standard that works across tools [5]. We add that sharing the file name doesn't imply sharing the text that is received.

**Whether they help and whether they are followed.** Gloaguen et al. find no general gain in solved tasks and over 20% higher cost [8]. Khatri finds no measurable change in correctness [9]. Voria et al. report that adherence splits between instructions that are always followed and some that never are [10]. McMillan finds no detectable effect of a file's size or structure on adherence [11]. Xu and Wu show that agents follow an outdated file against the code [20]. These studies concern the text once it is in the input. Ours concerns the step before.

**Quality of configuration.** Dos Santos et al. define six configuration smells [6], Treude and Baltes find outdated references in 23.0% of 356 repositories [7], and Kapner et al. scan 3,171 repositories for security exposures [21]. A file can pass all of these checks and still not be read.

**What agents send.** Closest to our method, Paixão et al. capture the first request of 1,886 releases of five agents to study the instructions that the *makers* add [22]. We capture it to study what becomes of the instructions that the *project* adds.

**Configuration of other systems.** Misconfiguration has been studied for decades. Yin et al. analyze errors in commercial and open-source systems [23], and Xu et al. argue that systems should react to them visibly instead of blaming users [24]. Others study how many settings people can handle [25] and how configuration evolves [26]. Tang et al. describe how one company manages configuration as code, with review and tests before release [27]. Quessada-Vial proposes a reference model for governing the configuration of agents [28]. The silent loss that we describe is a case of what Xu et al. criticize, in a new kind of system.

## 12. Conclusion

People now maintain instructions for coding agents as they maintain code. We found that these instructions often stop short of the model: in about one of four public projects, a team with two common agents works with less than what was written. In most cases the agents don't say so, their diagnostic programs don't report it, and a short check without a model does find it. What is lost can't be made up for by a better model: every missing bit halves the chance of getting what was wanted. Before asking whether an agent obeys, one should ask what it received.

## Data, code and use of AI

This paper is part of the research *The Fundamental Properties of Agent Configuration*, which has 21 studies, numbered 001 to 022. The scripts, codebooks, counts and proofs are in the [public repository](../), in the studies [001](../001-what-is-it-called/) and [002](../002-what-are-the-parts/) (the definition), [004](../004-what-is-portable/) (RQ1), [008](../008-behavioral-conformance/) and [009](../009-configuration-equivalence/) (RQ2), [014](../014-how-does-it-reach-everyone/) (RQ3 and the reports), [010](../010-configuration-effectiveness/) (the software task), [021](../021-which-forces-act/) (the forces), [022](../022-how-many-bits-does-an-instruction-hold/) (real instructions), [020](../020-what-is-a-configuration-worth/) (the limit), [015](../015-how-should-a-person-meet-it/) and [018](../018-better-than-the-labs/) (RQ5) and [019](../019-what-is-possible/) (the propositions). `gal scan` is [open source](../../../products/gal/). The list of project names with their losses isn't published. AI agents from two of the makers studied here wrote the code, collected the data and drafted this text under the direction of a person, who is responsible for it.

## References

1. AGENTS.md. An open format for guiding coding agents. [agents.md](https://agents.md), read December 2026.
2. W. Chatlatanagulchai, H. Li, Y. Kashiwa, B. Reid, K. Thonglek, P. Leelaprute, A. Rungsawang, B. Manaskasemsak, B. Adams, A. E. Hassan and H. Iida. Agent READMEs: An empirical study of context files for agentic coding. [arXiv:2511.12884](https://arxiv.org/abs/2511.12884), 2025.
3. W. Chatlatanagulchai, K. Thonglek, B. Reid, Y. Kashiwa, P. Leelaprute, A. Rungsawang, B. Manaskasemsak and H. Iida. On the use of agentic coding manifests: An empirical study of Claude Code. [arXiv:2509.14744](https://arxiv.org/abs/2509.14744), 2025.
4. S. Mohsenimofidi, M. Galster, C. Treude and S. Baltes. Context engineering for AI agents in open-source software. [arXiv:2510.21413](https://arxiv.org/abs/2510.21413), 2025.
5. M. Galster, S. Mohsenimofidi, J. L. Lulla, M. A. Abubakar, C. Treude and S. Baltes. Harness engineering for agentic AI coding tools: An exploratory study. [arXiv:2602.14690](https://arxiv.org/abs/2602.14690), 2026.
6. H. V. F. dos Santos, V. Costa, J. E. Montandon, L. L. Silva and M. T. Valente. Configuration smells in AGENTS.md files: Common mistakes in configuring coding agents. [arXiv:2606.15828](https://arxiv.org/abs/2606.15828), 2026.
7. C. Treude and S. Baltes. Context rot in AI-assisted software development: Repurposing documentation consistency for AI configuration artifacts. [arXiv:2606.09090](https://arxiv.org/abs/2606.09090), 2026.
8. T. Gloaguen, N. Mündler-Sasahara, M. N. Müller, V. Raychev and M. Vechev. Evaluating AGENTS.md: Are repository-level context files helpful for coding agents? [arXiv:2602.11988](https://arxiv.org/abs/2602.11988), 2026.
9. P. Khatri. Do context files help coding agents? A two-agent ablation study on real repositories. [arXiv:2607.27250](https://arxiv.org/abs/2607.27250), 2026.
10. G. Voria, Y. Kashiwa, G. Catolino and F. Palomba. Do they do as they are told? Investigating coding agents' adherence to explicit instructions in context files. [arXiv:2611.13709](https://arxiv.org/abs/2611.13709), 2026.
11. D. McMillan. Instruction adherence in coding agent configuration files: A factorial study of four file-structure variables. [arXiv:2605.10039](https://arxiv.org/abs/2605.10039), 2026.
12. S. Oliveira de Macedo. What makes a harness a harness: Necessary and sufficient conditions for an agent harness. [arXiv:2606.10106](https://arxiv.org/abs/2606.10106), 2026.
13. L. de Moura and S. Ullrich. The Lean 4 theorem prover and programming language. In *CADE*, 2021. [doi:10.1007/978-3-030-79876-5_37](https://doi.org/10.1007/978-3-030-79876-5_37).
14. R. König, R. Renner and C. Schaffner. The operational meaning of min- and max-entropy. *IEEE Transactions on Information Theory*, 55(9):4337–4347, 2009. [doi:10.1109/TIT.2009.2025545](https://doi.org/10.1109/TIT.2009.2025545).
15. E. B. Wilson. Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, 22(158):209–212, 1927.
16. Agent Skills. Specification. [agentskills.io](https://agentskills.io/specification), read December 2026.
17. Anthropic. Claude Code documentation: How Claude remembers your project. [code.claude.com](https://code.claude.com/docs/en/memory), read December 2026.
18. OpenAI. Codex documentation: Custom instructions with AGENTS.md. [learn.chatgpt.com](https://learn.chatgpt.com/docs/agent-configuration/agents-md), read December 2026.
19. C. E. Jimenez, J. Yang, A. Wettig, S. Yao, K. Pei, O. Press and K. Narasimhan. SWE-bench: Can language models resolve real-world GitHub issues? [arXiv:2310.06770](https://arxiv.org/abs/2310.06770), 2023.
20. X. Xu and W. Wu. Stale instruction files override the code in coding agents: A one-sentence fix. [arXiv:2610.30571](https://arxiv.org/abs/2610.30571), 2026.
21. B. Kapner, C. Soceanu, A. Petrunin and H. Gartner. Scanning the harness: Configuration exposures in AI coding-agent supply chains. [arXiv:2609.07360](https://arxiv.org/abs/2609.07360), 2026.
22. F. de Sant'Anna Paixão, D. Tavares, E. Almeida and I. Ahmed. Hidden in plain sight: An empirical study about the instruction stacks of coding agents. [arXiv:2610.37332](https://arxiv.org/abs/2610.37332), 2026.
23. Z. Yin, X. Ma, J. Zheng, Y. Zhou, L. N. Bairavasundaram and S. Pasupathy. An empirical study on configuration errors in commercial and open source systems. In *SOSP*, pages 159–172, 2011. [doi:10.1145/2043556.2043572](https://doi.org/10.1145/2043556.2043572).
24. T. Xu, J. Zhang, P. Huang, J. Zheng, T. Sheng, D. Yuan, Y. Zhou and S. Pasupathy. Do not blame users for misconfigurations. In *SOSP*, pages 244–259, 2013. [doi:10.1145/2517349.2522727](https://doi.org/10.1145/2517349.2522727).
25. T. Xu, L. Jin, X. Fan, Y. Zhou, S. Pasupathy and R. Talwadker. Hey, you have given me too many knobs! Understanding and dealing with over-designed configuration in system software. In *ESEC/FSE*, pages 307–319, 2015. [doi:10.1145/2786805.2786852](https://doi.org/10.1145/2786805.2786852).
26. Y. Zhang, H. He, O. Legunsen, S. Li, W. Dong and T. Xu. An evolutionary study of configuration design and implementation in cloud systems. [arXiv:2102.07052](https://arxiv.org/abs/2102.07052), 2021.
27. C. Tang, T. Kooburat, P. Venkatachalam, A. Chander, Z. Wen, A. Narayanan, P. Dowell and R. Karl. Holistic configuration management at Facebook. In *SOSP*, pages 328–343, 2015. [doi:10.1145/2815400.2815401](https://doi.org/10.1145/2815400.2815401).
28. A. Quessada-Vial. Agentic configuration management (ACM): A reference configuration model for governed agentic systems. [arXiv:2608.11166](https://arxiv.org/abs/2608.11166), 2026.

## Appendix A. The propositions in Lean

A project is a value of a type $P$, and an agent is a function from $P$ to what it receives, of type $R$. Propositions 1 to 4 follow from one elementary law. Let $k$ be what is kept and $w$ what is wanted, both functions of the same thing $x$. Then

$$\begin{array}{c}\exists f.\;\forall x.\; f(k(x)) = w(x)\\[2pt] \iff\; \forall x\,y.\; k(x)=k(y) \Rightarrow w(x)=w(y).\end{array}$$

What is wanted can be recovered from what was kept exactly when what was kept tells its cases apart. Proposition 2 takes the project and what is known about the agent as $k$, and the received text as $w$. Proposition 3 takes the received text as both. Proposition 4 is the mirror image: a function $m$ with $b(m(p)) = a(p)$ for all $p$ exists exactly when every value of $a$ is also a value of $b$. Proposition 1 is substitution in the equation of Section 2.

The same law answers other questions about configuration. One project can serve all agents exactly when no two of them read the same place and should get different text. An edit can be undone from its result exactly when it never makes two projects equal, and always if the old state is kept. The [file with the proofs](../019-what-is-possible/formal/Possible.lean) has 21 theorems. The [limit](../020-what-is-a-configuration-worth/formal/Limit.lean) has six more: for a finite set of decisions, an agent is right about at most as many of them as there are different things that it can receive. Propositions 6 and 7 are among the 13 theorems on [the forces](../021-which-forces-act/formal/Forces.lean). No file has placeholders or added axioms.

## Appendix B. What configuration is, and what is possible

This paper asks whether configuration arrives. The studies before it asked what it is, and one beside it asked which wishes can come true. Table 4 gives their answers. Each question links to its study.

**Table 4.** What agent configuration is, and which wishes about it are possible.

| Question | Answer |
|---|---|
| **What it is** | |
| [What should it be called?](../001-what-is-it-called/) | *Agent configuration*. Of nine names, it covers both halves, belongs to no maker and is the one that research uses. More makers say *customization*: 11 of 27, against 5. |
| [What are its parts?](../002-what-are-the-parts/) | Nine effects on the agent and five triggers. What makers call a rule, a skill or a hook is a combination of these. |
| [What happens when several parts apply?](../003-how-do-the-parts-compose/) | Either the strictest wins, or the highest in rank. In the first case an added item can only make a rule stricter. In the second it can weaken it. Texts are joined, and the model settles their conflicts. |
| [What moves to another agent?](../004-what-is-portable/) | What has a standard: instruction files, skills and tool servers. Hooks and permission rules don't move. |
| [Who sets the standards?](../005-who-standardizes-what/) | The Agentic AI Foundation keeps `AGENTS.md`, Agent Skills and MCP, and 26 of 27 agents support each. For hooks and permission rules there are only proposals. None of the 27 supports one. |
| [Is one standard for everything needed?](../006-what-must-a-standard-guarantee/) | Not inside one agent. For a rule that is written once and holds in every agent, yes. It has to name effects, such as reading a file, and not tools. |
| [Is there such a standard?](../007-the-foundation/) | Not yet. We wrote a draft, with code that turns one configuration into rules for Claude Code and for Codex. |
| [How do the files change?](../011-configuration-evolution/) | They grow: 62 of 77 histories ended with a longer file. At the median, 79% of the first version's lines were still there. |
| [When can a file go?](../012-minimal-configuration/) | When no agent tells the difference, now or after a change that one is prepared for. A file that nobody reads today can be the one that is needed tomorrow. |
| [Which forces act on the result?](../021-which-forces-act/) | Three: what the agent knows, what it can do and what it may do. What it knows is told, found or enforced, and the bits add up. |
| [How much does one instruction hold?](../022-how-many-bits-does-an-instruction-hold/) | About 0.1 to 0.2 bits if it has a closed choice, for two of today's models. The most valuable lines are those that a model gets wrong without them. |
| **What people wish for** ([proofs](../019-what-is-possible/)) | |
| To write once and share it with every agent | Possible exactly when no two agents read the same place and should get different text. Always, when all should get the same. |
| To see clearly what an agent received | Never from the files alone. Always with a receipt from the agent itself. |
| To change it, and to go back | Possible when the old state is kept. |
| To move to another agent and lose nothing | Only when the new agent can receive everything that the old one did. No tool can repair this. It can say what is lost. |
| To be certain that a change helped | Not before every task was tried. One can make it likely. |
| To leave out what isn't needed | Possible, for the changes that one names first. |
| To keep a tool simple | It has to keep three things: what was meant, what arrived and what was there before. With them it can say whether the text arrived, what to send again and what to go back to. |
| To know what stays true for agents that don't exist yet | The law of Appendix A and the limit $P$: their proofs assume nothing about the agent. What agents read can change with every version. |

## Appendix C. Practical questions

While this work was under way we collected 25 practical questions, registered them before measuring and answered them in [study 014](../014-how-does-it-reach-everyone/). The last part of Table 5 says why our program is built as it is. Several answers concern whether a rule holds, which this paper leaves to later work. Questions about our own business aren't included.

**Table 5.** Practical questions about agent configuration and what we found. *J* marks a judgement.

| Question | Answer |
|---|---|
| **Who needs it, and how it reaches them** | |
| Does configuration need its own Git hosting? | No. The same commit gave the same report from a clone, a plain folder and without a network. |
| Do a company's managed settings conflict with files in the project? | They can. One setting switches the project's rules off. They can also carry the same rule. |
| Is distribution needed with one provider? | Hardly. Its own settings and plugins do it. |
| With several providers? | Yes. One maker's managed settings did nothing for another's agent. |
| Should a tool have managed settings of its own? | No. It should write into those of each maker. |
| Is there more to it than one company's need? | *J.* Copying files is easy to imitate. Tested answers per agent and version take continued work. |
| What problem do people have? | Not loaded, then not enforced (Figure 6). |
| Who has it most? | Teams with several agents. In 24.3% of projects, two agents together lose something. |
| Do people prefer to run it themselves? | Both sell. At five listed companies the hosted version earns 31 to 72% of revenue. |
| What do compliance rules ask? | A written baseline, approved changes, a check of what is set, and records. None that we read names coding agents. |
| Which features are missing? | A check that files, hooks and skills load. |
| Should guidance and controls be studied further? | In use, yes. 279 of 779 projects write a ban as text, and 20 of those have a control in a shared settings file. |
| Would makers gain from this split? | *J.* Fewer people would mistake advice for a lock. |
| Is an easy way to connect needed? | *J.* One command that needs no account. |
| Does it help with a single agent? | Yes. With Claude Code alone, 10.5% of projects with an `AGENTS.md` lose text. |
| Should it come as skills? | One short skill. 24 of 27 agents read the format as written. |
| As a plugin in the makers' marketplaces? | For the skill and the command. Rules have to be in a settings file. |
| Is memory configuration? | Yes, as guidance. The model often writes it, so nobody approved it. |
| Are policies configuration? | A policy is a decision. The rule that carries it out is configuration. |
| How does a sandbox such as OpenShell relate? | It lists what an agent may open. A rule names what it may not. They fit together. |
| Does a rule hold everywhere the agent runs? | It did in a subagent. Files on a computer don't reach a maker's cloud. |
| Who may change it? | Usually nobody in particular. Of 243 projects with an owners file, 28 name an owner for an agent file. |
| How is a change tested first? | By comparing two scans. Its effect on work takes many tasks, 86 pairs in Table 3. |
| What does it cost? | The largest instruction file takes about 1,800 tokens at the median and 6,000 at the 90th percentile. |
| Does it age when the model changes? | In part. Over five versions of a model, what it could guess by itself rose from 80.0% to 92.2%. What only you know didn't get easier to guess ([our second paper](harness.md)). |
| What if the service that delivers it is down, or a customer leaves? | A file in the project stays. A hosted service must also hand over the history. |
| **Why our program is built as it is** | |
| [Which commands does it need?](../015-how-should-a-person-meet-it/) | Two. `gal scan` shows what arrives and how to fix the rest. `gal send` shows it to a team. No result asks for a third. |
| [Why these names?](../017-which-words-and-colours/) | The 27 agents share no word for either. No single typing slip turns one command into another, which is proved. |
| [Why a command?](../016-what-should-it-be-built-with/) | *J.* It reads the files where they are, runs in a pipeline and serves every agent. A web page can't read them, and an extension serves one editor. |
| [Why Rust?](../016-what-should-it-be-built-with/) | One file of 0.6 MB reads 5,000 files in 9.4 ms. Go takes 12.3 ms, and JavaScript 37.8 ms with a file of 126 MB. Both would do. |
| [Does the service need a database?](../016-what-should-it-be-built-with/) | Not for a team. With files, the list of 1,000 projects takes 41 ms while 16 people ask at once, and 200 hard stops lost no report. |
| [Why Next.js for the web app?](../016-what-should-it-be-built-with/) | It meets the needs. A Go template shows the same page with a twentieth of the memory, so this part would be the first to rebuild. |
| [Why these colours?](../017-which-words-and-colours/) | Coloured words were hard to read in 8 of 8 terminals, so only a dot is coloured. In the web app, *yes*, *partly* and *no* were too alike for people with a colour blindness, and two of them changed. |
| [Is it better than the makers' programs?](../018-better-than-the-labs/) | At finding text that never arrives (Section 8). We looked at eight other jobs. None passed our test for building it. |
