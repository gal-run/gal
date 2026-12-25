# A Query Is All You Need: The Physical Properties and Primitives of Agentic Configurations

Shay Panuilov · GAL Runtime · shay@gal.run · 23 December 2026 · Version 1.0.0

*Summary.* Rules, skills, hooks, memories and plugins configure a coding agent, and its makers describe them as different things. We begin with one assumption, that a program learns nothing of its model but its answers, and ask what a configuration can then be. It turns out to be two functions. The guidance decides what the model is asked, and the controls decide what follows from its answer. From this we derive what a missing line costs at least, when one file can reverse the order of two models and how long it must be, and what can be promised of an agent. The single results are elementary, and most of them have older relatives, which we name. A machine has checked the proofs. We then compare the theory with two agents in use. Of the 1,016 files and fields that their makers document, 549 change what the agent does, and one form with five words holds them all. In 179 of 738 public projects, a part of the instructions doesn't reach one of the two agents. Of 694 real decisions, the best model that we asked got 640 right, and a small model that was told the right answer for each of its mistakes got 666. One file that both of them read cut the lead of the better one from 73 decisions to 4. That a file can also reverse the order follows from the theory. We had expected to see it, and couldn't show it beyond doubt.

The configuration of coding agents, as their makers describe it today, draws distinctions that don't seem to lie in the thing itself. Take one sentence: *We use pnpm here.* A person can write it into an instruction file, a rule, a skill, a memory or a plugin. In the documentation these are five different things, each with its own place, its own format and its own page. What one can observe is the same each time: sooner or later, the model receives the sentence. Now take a prohibition: *Never read the folder secrets.* A person can write it as a sentence into an instruction file, or as a permission into a settings file. Here the usual view sees hardly any difference, and calls both of them rules. Yet what one can observe isn't the same at all. The sentence is something that the model may follow or not. With the permission, it doesn't matter what the model wants.

Something similar holds for the models. People say that one model is better than another, as they say that one stone is heavier than another. But nobody has ever observed a model alone. Whoever compares two models gives both of them some text, and some program decides what comes of their answers.

Examples of this kind, and our failure to find a single exception among the 1,016 files and fields that two makers document,[^fields] suggest that neither the kind of a file nor the lead of a model belongs to the thing itself. They suggest that only what passes between an agent and its model counts. We raise this conjecture to an assumption:

> *An agent learns nothing of its model but its answers.*

This one assumption is enough for a simple theory of configuration. The many kinds of files will prove to be superfluous in it, because two things suffice, and both of them follow from the assumption. The theory also says when one model is better than another, and its answer isn't the usual one.

Three kinds of things are easily confused here, and we shall keep them apart: what a configuration *has*, what is *done*, and what is there *at one moment*. We call them properties, primitives and states.

Like every theory of this sort, ours speaks of what can be observed. Where we say that something is proved, a machine has checked the proof.[^lean] The figures, the tables, all measurements and all proofs are in the supplement, which follows this paper.

# I. Theoretical Part

## § 1. Definition of Equal Configurations

If we want to say what a configuration is, we first have to be clear about what such a statement means. The files of two projects can look very different and still have the same effect. So it isn't enough to look at files.

We have to bear in mind that all our statements about a configuration are statements about what somebody could observe. If I say, for instance, "This project has a rule against reading secrets", I mean something like this: "There is a moment at which the agent asks to read that folder and doesn't get it." If no such moment could ever come, with any model, the statement would mean nothing.

By a *model* we understand whatever answers. It can be better than any that we know, and it needn't answer the same way twice. We assume only that it keeps nothing from one question to the next, as the models in use don't. If it does remember, as a person does, all earlier questions count as a part of the question. What one can observe of an agent is its *run*, the list of everything that it did and of what came back, in order. We now define:

> *Two configurations are equal if they give the same run with every model, whatever their files look like.*

With this we can say what a *property* is. It is whatever all equal configurations have in common. That an agent never gets to read a certain folder is a property. That this stands in a file with a certain name is none, because another file can give the same runs. We call such properties *physical*, because they show in what happens and not in how something is written.

A *state*, on the other hand, is what one run has at one moment. The configuration can stay the same, and the state is a different one as soon as the model answers differently. A property belongs to all runs of a configuration together, and a state only to one of them.

## § 2. On the Query

How can an agent come to know anything of its model? By our assumption it learns nothing but answers. So it has to put something to the model and wait for what comes back.

This operation is old. In 1939 Turing supposed that a machine is supplied with "a kind of oracle", which it can ask at certain moments, and of which nothing more is said than that it can't be a machine itself.[^turing] Computer science calls such a question a *query*. For the program around it, a model is an oracle of this kind, and agents have been described in this way before.[^oracles] We write

$$\mathit{query}(x,\ k) \;=\; k(\mathit{model}(x)).$$

The query has two places. In the first stands a question $x$. In the second stands $k$, which says what follows from each answer.

In mathematics, a statement that one doesn't derive from others is an axiom. In computer science, an operation that one doesn't build from others is a *primitive*. So a primitive isn't something that a thing has, as a property is. It is something that is done. We maintain that the query is the primitive of everything that can be done with a model. This needs three proofs.

First, the query is enough. Let somebody do with a model whatever they like, by any method, as long as the number of its answers that they look at has a limit. If they look at none, the result is fixed, and no query is needed. If they look at one or more, we ask for the first of them. Once this answer is known, what remains to be done looks at one answer less. So if everything that looks at $n$ answers can be done with queries, then everything that looks at $n + 1$ can be done with them, too.

Second, it can't be left out. Without a query the result is the same with every model.

Third, it can't be built from anything else. If a question has two possible answers, then no program that doesn't ask gives the right one with every model.

> *Whatever is done with a model is made of queries, one after the other, and nothing else about the model counts.*

That a program which asks is a tree of questions is well known.[^effects] We need it only for what follows from it.

## § 3. Guidance and Controls

Since the query has two places, whoever wants to change what an agent does with its model has two places in which to do it.

Let $h$ be what happened so far. The question that the agent asks next can depend on nothing else, so we write it as $g(h)$. What the agent does with an answer $o$ can depend on $h$ and on $o$, so we write it as $c(h, o)$. Then what the agent does next is

$$F(\mathit{model})(h) \;=\; c\bigl(h,\ \mathit{model}(g(h))\bigr).$$

We call $g$ the *guidance* and $c$ the *controls*. We didn't put them into the theory beside each other. They are the two places of the query.

What comes of an answer is nearly always an act. The agent opens a file, runs a command or writes to a person. Then something answers once more, and it isn't the model. We call it the *world*. Files, the web, a clock, chance, people and other agents all belong to it, for of each of them the agent learns only what comes back. Let $d$ be the act, and $w(d)$ what comes back, which may depend on everything that was done before. What happened grows by both:

$$d \;=\; F(\mathit{model})(h), \qquad h' \;=\; h + (d,\ w(d)).$$

In $d$ the program also notes the answer, as far as it keeps it. An act can be nothing more than such a note: a program that asks the model twice before it does anything outside takes two steps. Then the same step begins again with $h'$, until the work is done. Three such steps look like this. Each dark square is what the last step has added.

![Three steps of an agent. From the list of what happened, each step goes through the guidance to the model, through the controls to the world, and back to the list, which has grown by one.](figures/wave.svg)

> *An agent asks two things, the model and the world. The guidance decides what the model is asked, and the controls decide what the world is asked.*

So the two halves are alike. Controls are to the world what guidance is to the model. The world adds no third half: if two configurations do the same in one world after every possible past, with every model, they do the same in all. Four things decide a run, two that somebody writes and two that are given, and none of the four can be left out.

One might object that a real program around a model, a *harness*, has more than this: files, a memory, tools, helpers, a state that no list shows. But a state is only a summary of the past. If every answer and what came of it are written down, the state can be worked out from them. So for every such program there are two functions $g$ and $c$ with which our loop gives the same run, with every model. This can be proved, and also the reverse: if no model can tell two configurations apart, then their controls are the same at every point that a run can reach, and so is their guidance wherever the answer matters.

> *A configuration is two functions: what is asked, and what comes of the answer. Wherever our assumption holds, in the agents of today and in later ones, there is no third.*

We have to say how far this reaches. It follows from the assumption, so it holds only where the assumption does. What somebody sets for one question, such as the effort, belongs to the question. If the model also returns the probabilities of its words, they belong to the answer. But whoever changes the weights of a model has another model, and whoever reads its inner state doesn't use it in the way that we speak of. Nor is the sentence a discovery about nature. It is a normal form. Machines whose output depends on a state and an input have been written in this way since Mealy.[^mealy] It doesn't say that the two functions are short, or easy to find. It says where everything that configures an agent has to act.

The two examples with which we began are now easy to understand. The five ways to write *We use pnpm here* all lie in $g$, and differ only in the moment at which the sentence goes in. The two ways to write the prohibition lie on different sides of the model. The names *rule*, *skill*, *hook* and *plugin* say nothing about this. Whoever invents a new kind of file tomorrow will have found a new place to write down $g$ or $c$.

We can now say which properties there are, and which primitives.

Two configurations with the same $g$ and the same $c$ are equal, so they have every property in common. Every property of a configuration therefore follows from these two. Neither of them follows from the other. One restriction has to be made: where every answer has the same consequence, the question leaves no trace in any run, and there it isn't a property.

The agent has one primitive, the query. It puts it to the model and to the world in turn. Whoever configures the agent has two. The first is to write *one question*: what is asked at one moment. The second is to write *one consequence*: what follows from one answer at one moment. For work that ends after some number of steps, and as long as the model and the world can answer in finitely many ways only, finitely many such steps are enough to make one configuration do what any other does. With the first alone no consequence ever changes, and with the second alone no question does. So neither can be built from the other.

> *A configuration has two independent properties, its guidance and its controls. An agent has one primitive, the query, and whoever configures it has two, one for each place of the query.*

## § 4. On Transcript, Context, Session and Memory

Four more words are in use wherever one speaks of agents. All four name states.

The *transcript* is what we called $h$: everything that happened so far, in order, each act with what came back. It is all that the agent needs to go on. Whoever stops at any moment, keeps only the transcript and begins again with it, gets the same run as if nobody had stopped, provided that the model and the world answer as they would have answered.

The *context* is what the model receives at one step, $x = g(h)$. It isn't a third thing beside guidance and controls. It is the value of the first, and it is new at every step, while the configuration stays the same.

A *session* is a piece of the transcript, from a start to an end that somebody sets. If the next session begins with the whole transcript of the one before, the two are a single run, and nothing in it shows that there was a break.

As a rule the next session begins with less. A *memory* is what is kept of the transcript for it. We write it $s(h)$, and the session begins with $s(h)$ in the place of $h$. What the memory drops is lost: if two pasts leave the same memory, everything that comes after is the same for both, with every model. The memory is enough if guidance and controls do the same with it, whatever comes after, as with the whole transcript. Then the work goes on as if there had been no break.

Of the four, only the transcript stands by itself. The other three are worked out from it. The rule $s$ isn't a third function beside $g$ and $c$, either. A program that keeps something and drops the rest is a program with a state, and by § 3 its two functions already contain the rule.

> *Everything that we need stands in the equations of § 3: the model and the world, which answer, the query, with which they are asked, two properties, $g$ and $c$, and one state, $h$.*

From these definitions there results a clear division of work. To look for the guidance that makes one model's runs best is *context engineering*. It depends on the model and can only be measured. To ask what holds with every model is *enforcement*. A rule holds with every model exactly when no sequence of answers leads out of it, and in this condition $g$ doesn't appear. So a sentence can never guarantee anything, and a control never has to persuade.

## § 5. On the Worth of a Line

What is it worth to have something written down? Imagine a person who chooses left or right by tossing a coin, and tells nobody. The cleverest agent that there can be is right half of the time. With two coins, it is right a quarter of the time. Its ability doesn't matter, because the answer isn't there. Many decisions in a project are of this kind: a naming convention, the choice of a library, a folder that must stay untouched.

Let such a decision have $2^k$ options that are equally likely, given the task and everything that the model knows. Let what the agent receives sort them into $2^r$ groups that it can tell apart. Inside a group it receives the same for every option. By our assumption it then acts in the same way for all of them, and this can be right for one of them at most. So of the $2^k$ cases at most $2^r$ come out right. If we write $m = k - r$ for the bits that are missing, the chance of a right result is at most

$$P \;=\; 2^{-m}.$$

What kind of model it is made no difference in this derivation. The mathematics is known as the guessing probability of information theory.[^renner] What we maintain is that it measures the worth of a configuration, and that it can be put to the test.

It makes no difference either from where the bits come. They can be told, or found by the agent while it works, or enforced by a control, as with a formatter that sets the quotes. The law counts them all in the same way.

And what is one line worth? If it states a decision that the model would have got wrong, it is worth one decision. If the model knew it anyway, it is worth nothing. Hence the worth of a line isn't a property of the line. The same sentence can be worth everything to one model and nothing to another.

## § 6. On the Equivalence of Model and Configuration

Let an agent work in a closed room. We see everything that it does, and nothing of how it is made. It uses `pnpm` in a project where this is the rule. Does its model know the rule, or is the rule written in its configuration?

We may watch as long as we like. For every agent, and for every other model, there is a configuration with which the other model does exactly the same at every moment. One only has to write into the controls what the first model would have answered. If the other model repeats what it is told, one can write it into the guidance instead. The proof takes one line. It says that such a configuration exists, and not that somebody could write it down, for it may have to hold everything that the first model knows. And if the first model throws dice, the controls must be able to throw them, too.

> *No observation of what an agent does can decide whether something is known by its model or written in its configuration.*

In 1907 Einstein assumed that one can't tell a system at rest in a uniform field of gravity from one that is accelerated.[^jahrbuch] The likeness is one of form only, but it helps in the same way. Two things that seemed to be different in kind can be counted in the same unit. Here the unit is the bit. "The model is better" and "more is written down" are two descriptions of the same gain.

They still differ in what they cost, and in one more respect. What is written down can be read, changed and handed to another model. What a model knows can't.

## § 7. On the Relativity of the Order of Two Models

When do we say that one model is better than another? We have to say it in terms of what one would observe. We give both of them the same decisions and the same configuration, and count. The one that gets more of them right is the better one.

One is inclined to believe that this order belongs to the two models, and that a configuration can't change it if both of them receive the same.

Let $A$ be the decisions that the first model gets right by itself, and $B$ those of the second. Let a file state the decisions $S$, and let both models receive this file. If a model gets right what it is told, and if the lines disturb nothing else, the first model gets $A \cup S$ right and the second $B \cup S$. Let the first be the better one without a file. We have to distinguish two cases.

*Everything that the second model gets right, the first gets right, too.* Then $B \cup S$ lies in $A \cup S$, whatever the file states. No file for both can put the second model ahead. We call this order *absolute*.

*There is a decision that the second model gets right and the first gets wrong.* Then there is a file, the same for both, with which the second model is the better one. One can write down, for instance, everything that the second model gets wrong. We call this order *relative*.

How long must such a file be? Each line states one decision, so it moves the lead by one at most. The file therefore needs at least as many lines as the lead has decisions, and one more. That many are also enough, if one states only decisions that the first model got right and the second got wrong, for there are always enough of these. So the shortest file that reverses the order has exactly

$$n \;=\; |A| - |B| + 1$$

lines. For example, let there be four decisions. The first model gets 1, 2 and 3 right, and the second gets 3 and 4. The first is better. Now let both of them read the same two lines, which state 1 and 2. The first model still gets three right, and the second gets all four.

> *To say that one model is better than another has a meaning only if one says with which configuration. Only if the first gets everything right that the other does is there no file of stated decisions that puts the other one ahead.*

The same can be proved for any number of models. Each one that isn't contained in another is the best of them with some file that all of them receive.

In 1905 it was shown that the order of two events is of this kind. If light can get from one of them to the other, everybody agrees on which came first. If it can't, the answer depends on who observes.[^einstein] We don't claim that it is the same law. But the habit of thought that misleads us is the same: we take for a property of two things what is a property of these two and of a third. That sources of information have only a partial order has been known since Blackwell.[^blackwell] That a ranking of models changes with the prompt has been measured several times, in one case after a change of a single character, and another program around the models can reverse it, too.[^rankings] What we add is the condition under which a file can reverse the order, its shortest length, and the test.

Which of the two cases holds for real models can't be derived. Only experience can tell (§ 13).

## § 8. Theory of the Composition of Agents

How small can a configuration be? Two configurations differ exactly when they differ at one place: another question at one moment, or another consequence of one answer at one moment. For a rule that permits or refuses, this is one bit. Nothing smaller exists. Below it there are transistors and electrons, and they change what a decision costs, but not what it is.

And how large? Let any number of agents work side by side, each with its own guidance, controls and model, and let there be any rule for whose turn it is. Then there is one agent whose run is the same, step by step. Its context also says whose turn it is, and its model answers as the model of that one does. So everything in this paper that holds for one agent holds for a team of them, for a company, and for everything that runs in it.

More agents give more hands and more tries. With $q$ tries, the chance that a right one is among them is at most $q \cdot 2^{-m}$, and it helps only if somebody can tell which one it is. What more agents never give is a bit that none of them has.

## § 9. What Can Be Promised

If at every moment there is an act that keeps a run good, whatever comes back from the world, there are controls that keep every run good, with every model and every guidance. A refusal is nearly always such an outcome. So one can promise that an agent will *never* do a thing.

One can't promise in the same way that it will do a thing. Take any configuration. If at every moment there is an answer with which the task stays unfinished, there is a model with which it is never finished. Only what the controls do by themselves, whatever the model says, can be promised. For the rest, a configuration can make success likely, and no more.

This is the old division into safety and liveness.[^safety] Schneider showed that a program which only watches and refuses can hold nothing but rules of the first kind, and Ray has shown it for agents with tools.[^gate] We repeat it here because it gives the rule for what to write where. What must never happen belongs into the controls. What only you know belongs into the guidance. What a good engineer would do anyway needn't be written down.

# II. Experimental Part

## § 10. Whether Anything Lies Outside the Two Functions

By § 3, every way to configure an agent lies in $g$ or in $c$. One exception would refute this. We therefore listed everything that two makers document for their agents, 1,016 files and fields. Of these, 549 change what the agent does. The others concern the program itself, for instance how a person signs in and what the screen shows.

If a configuration is nothing but two functions, one form should be able to hold it. We wrote such a form. An item belongs to the guidance or to the controls, says when it applies, and says what happens then with one of five words: *say*, *set*, *replace*, *perform* and *decide*. Its first version failed. Of the 221 fields of Claude Code that change the agent, 43 couldn't be said in it. After the repair we left the form as it was and turned to Codex, which another firm makes. All 328 of its fields could be said, and no word had to be added.[^form] Whether a field can be said was decided from its documentation, and not by running each one. For 123 of the 549 the word is *perform*, which starts a program. There the form says when the program starts, and not what it does.

But are these all the words? The makers of agents use many more. We took every field name from ten published schemas, 1,021 different names, and let two models of different firms sort them, the second without knowing what the first had said.[^words] By the first, 304 are rules, which somebody writes before the run. 269 names say what happened. 100 belong to the model or to the world, and 116 can be worked out from the others. The remaining 232 are labels, such as a number or a title. If all of them were exchanged, the agent would do the same. The second gave only 65% of the names the same kind, so these numbers are one opinion. But neither of them found a name that lies outside the five kinds. So three words are enough for a form: one for guidance, one for controls, and one for a query that was made.

We call this form *GAL*, for *governing agentic layer*. It needs no new kind of file, since it is written in TOML:

```
[[guidance]]
say = "Use pnpm."

[[control]]
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[[query]]
by = "model"
effect = "read"
target = "docs/start.md"
allowed = true

[end]
```

The first two hold what somebody wrote, and the third holds what happened. A rule is a query of which some parts were left open.

The three have one form, and they shouldn't lie in one place. We put four ways to keep them through 19 cases of daily use. In some of them several programs write at once, the computer stops in the middle of a word, or a command holds a password. With everything in one file, an agent that may keep notes can rewrite its own rules, and the password goes to everybody who shares the project. So the rules belong to the project, and what happened belongs to the person. Then a step costs the agent about 2 milliseconds, up to the 100,000 steps that we tried.

The choice of the form for what happened was a close one. ATIF, a format in which runs are kept for evaluation and training,[^atif] held up as well as ours in these cases. But its words aren't the words of a rule. Whoever wants other tools to read what happened will prefer it.

## § 11. Whether What Is Written Arrives

The theory speaks of what a model receives, and not of what somebody has written. So the first question about a configuration isn't whether the agent obeys it. It is whether it arrives.

We started two agents, Claude Code and Codex, on the instruction files of 782 public projects. In 179 of the 738 projects that have one of the usual files (24.3%), a team that uses both agents loses some of its instructions. Another file hides them, or the agent cuts off the end, or it never looks for the file. In 151 of these 179 cases neither agent says so.[^arrival] A line that doesn't arrive is worth as much as one that was never written.

## § 12. The Limit of a Decision

The equation of § 5 is a theorem, and no model can beat it where its conditions hold. What has to be tested is whether they hold for real agents, and whether real models reach the limit. For this one needs decisions whose bits can be counted. We made them up. An instruction file stated which of 16 names is right, and left 1, 2, 4, 8 or all 16 of them open. We asked three models of two firms, each 384 times for every number of missing bits. With one bit missing, 52.2% of the answers were right, with two 24.7%, with three 11.5%, and with four 7.4%. The equation gives 50, 25, 12.5 and 6.25% as limits. All the limits lie within the 95% intervals. When nothing was missing, no answer was wrong. Claude Opus 5.6 was never better than Claude Haiku 5.5, a much smaller model, by more than chance explains.[^limit] These numbers come from a repetition with new names. In the first run, two of twelve measurements had missed the limit, one above it and one below, where we had allowed for one. We then fixed, before we asked again, that only the new answers would decide.

Real decisions are different, because a good model can guess much of what people write down. We took 694 of them from the instruction files of 423 public projects, for instance which package manager is used. The models received the name of the project, its main language and the names of the files in its top folder. Five versions of one model, Claude Opus 4.5 to 5.6, got from 80.0% to 92.2% of them right, and each was better than the one before. On made-up decisions with two missing bits all five stayed at 25%.[^ages] All these projects are public, and a newer model may have seen more of them. We can't tell this from better judgement. In projects that few people know, the two best models were right 5 to 7 points less often than in the popular ones.

So a configuration has two kinds of content. What a good engineer would guess gets old, because models learn it. What only you know doesn't. When it is missing, it costs the same as on the first day.

## § 13. One File for Two Models

What are a better model, more agents and a written line worth, if one measures them on the same 694 decisions? Haiku 5.5 is the smallest current model of its maker, and Opus 5.6 is the best of the models that we asked. By itself Haiku got 563 right, and Opus 640. Then Haiku received one short line for each decision that it had got wrong, 131 in all, and got 666 right. We showed the 54 mistakes of Opus to four reviewing agents, mixed with right answers. At least half of the four accepted 46 of the mistakes. With the written line, Haiku alone found 53. On these decisions a line did more than a better model, and more than four reviewers.[^line] Of these three kinds of help only the line contains the answer, so it is no surprise that it helps most. What the comparison shows is the size: what separates the smallest model from the best one here is less than 131 short lines.

These are decisions between a few options, such as which package manager is used. For whole programming tasks others found much less. In one study, files that the developers had written raised the share of solved tasks by 2.4%, within what chance explains, and files that a model had written didn't help at all. A second, smaller study found no difference.[^files] By § 5 this is what one should see if such tasks seldom depend on something that only the project knows. We haven't tested whether they do.

Then we gave one file to both models. In a new round without a file, Opus was 73 decisions ahead. When both of them read a file that had been written for Haiku, Opus was 4 ahead. When both read a file that had been written for Opus, it was 82 ahead.[^order]

> *How far one model is ahead of another isn't a property of the two models. It depends on what both of them have read.*

By § 7 the order itself can turn round. We had predicted that we would see this, and we didn't see it clearly. Haiku came within 4 decisions of Opus 5.6, and the older Opus 4.5 came within 6 with its own file. Neither passed it. The proof assumes that a line disturbs nothing else, and in reality the lines cost these two models 11 and 16 decisions that they had always got right before. Against this, there was little that they knew and Opus 5.6 didn't, 8 and 10 decisions, although this is more than chance explains. In a third pair, Haiku and Opus 4.5, each knows more that the other doesn't. The file for Haiku put Haiku ahead. The file for Opus 4.5 put that model ahead, but not beyond doubt ($p = 0.11$). So the reversal is proved for models that lines don't disturb, and for real models it hasn't been shown. The shortest length of § 7 hasn't been tested either, for our files were longer.

We also looked at the public records of 500 programming tasks, whose texts say what is wanted. There we found no sign that a lower model knows something of its own. As far as our test can see, the order of models is absolute there.

One practical consequence should be mentioned. Whoever tries a new model with the file that was written for the old one sees little of the progress. Here, Opus 5.6 was 6 decisions ahead of Opus 4.5 instead of 93.

## § 14. How the Theory Can Be Refuted

There are two ways in which anybody can put the theory to the test. Draw a decision by chance, tell an agent some of its bits, keep the others secret, and ask. If agents are right more often than $2^{-m}$ allows, beyond what chance explains, then either something reached them that nobody had counted, or our assumption is wrong. Or take any agent, and look for a documented field that changes what it does and that none of the five words can say. One such field is enough to show that our form is too small.

A theory should also say what will be seen before anybody has seen it. On 23 December 2026 we write down four things.

1. The next version of Claude Opus after 5.6 will get 93.4% of our 694 real decisions right, or at least a share between 90.8% and 95.3%.
2. On made-up decisions with two missing bits, the same model will stay at 25%.
3. Every field that Claude Code and Codex add to their documentation in 2027, and that changes the agent, can be said with the same five words.
4. When the same model and Opus 4.5 both read the file that was written for Opus 4.5, the new model will keep less than a quarter of the lead that it has without a file.

The first and the last don't follow from the theory. They carry on what we have measured. If the first is wrong, our account of what gets old is wrong. If the model gets clearly more than 25% in the second, the theory is wrong, and if it gets clearly less, it doesn't use all that it is told. If the third is wrong, the form is too small. If the fourth is wrong, the lead of a model belongs to it more than we say.

## § 15. What Was Known Before

The mathematics that we used is elementary, and its parts were known: the oracle, the tree of questions, the machine with a state, the guessing probability, the partial order of sources, safety and liveness. Others have described the program around a model as the controller of a closed loop.[^loop] What people write for their agents has been counted in 2,853 public projects.[^counted] We found nobody who derives guidance and controls from one assumption, who says how long the file must be that reverses the order of two models, who has one form for every documented field of two agents, or who starts the agents to see what arrives. A search can miss things, and nobody outside has checked our work yet.

## § 16. The Limits of This Work

The theory says nothing about how good a guidance is. It says what no guidance can do.

The experiments cover two agents, five versions of one model and two others, all as they were in December 2026. Agents change every week. The 694 decisions are choices between a few options, from public projects, and the patterns that found them make some mistakes. Several come from the same project, and our tests count each one by itself. How a program should be built, or whom to ask, is no such choice, and it may well be where a good line is worth the most.

Language models sorted the fields and the names, and no person has checked each of them. The answers name projects whose instructions get lost. We don't publish these names, so others can repeat our counts only on a sample of their own. The programs for it are published.

That one file reverses the order of two models is proved for models that a line doesn't disturb. For real models we haven't shown it.

## § 17. How This Work Was Made

The author asked the questions, chose the direction and is responsible for the paper. AI agents wrote the programs and the proofs, collected and counted the data, searched for the work of others and drafted the text: Claude by Anthropic, mostly Opus 5.6, and Codex by OpenAI. Lean checked the proofs. Before publication, Claude reviewed the paper against the rules of journals, GPT-6.3 Astra of OpenAI read it as a second referee, and the author decided on each change. Both firms make agents that are studied here, and neither had a part in this work.

The author founded GAL Runtime, which makes GAL, the form of § 10, and the program that carries it to the agents. The company gains if people use it.

We thank the authors of Lean and Mathlib, and the maintainers of the public projects whose files we read.

[^fields]: Study 024. Claude Code of Anthropic has 407 of them, and Codex of OpenAI 609, as documented on 23 December 2026.
[^lean]: The proof assistant is Lean 4: L. de Moura and S. Ullrich, CADE 28, p. 625, 2021.
[^turing]: A. M. Turing, Proc. London Math. Soc. (2) 45, p. 161, 1939, there p. 172. [doi:10.1112/plms/s2-45.1.161](https://doi.org/10.1112/plms/s2-45.1.161).
[^oracles]: K. Liu, F. Ou, Y. Luo and J. Lei, [arXiv:2610.09243](https://arxiv.org/abs/2610.09243), 2026; J. Wang, [arXiv:2608.01464](https://arxiv.org/abs/2608.01464), 2026.
[^mealy]: G. H. Mealy, Bell Syst. Tech. J. 34, p. 1045, 1955.
[^rankings]: J. Su, J. Zhang, K. Ullrich, L. Bottou and M. Ibrahim, [arXiv:2510.05152](https://arxiv.org/abs/2510.05152), 2025; A. R. Avelar Menendez, Y. Liu and X. Dai, [arXiv:2603.03336](https://arxiv.org/abs/2603.03336), 2026; Y. Zhang and others, [arXiv:2605.23950](https://arxiv.org/abs/2605.23950), 2026.
[^safety]: B. Alpern and F. B. Schneider, Inf. Process. Lett. 21, p. 181, 1985.
[^gate]: F. B. Schneider, ACM Trans. Inf. Syst. Secur. 3, p. 30, 2000; S. Ray, [arXiv:2607.22868](https://arxiv.org/abs/2607.22868), 2026.
[^files]: T. Gloaguen and others, [arXiv:2602.11988](https://arxiv.org/abs/2602.11988), third version, 2026; P. Khatri, [arXiv:2607.27250](https://arxiv.org/abs/2607.27250), 2026.
[^loop]: Y. Zhang and others, as in the note on rankings.
[^counted]: M. Galster and others, [arXiv:2602.14690](https://arxiv.org/abs/2602.14690), 2026.
[^effects]: G. Plotkin and J. Power, Appl. Categ. Struct. 11, p. 69, 2003; P. Hancock and A. Setzer, CSL 2000, p. 317.
[^renner]: R. König, R. Renner and C. Schaffner, IEEE Trans. Inf. Theory 55, p. 4337, 2009.
[^jahrbuch]: A. Einstein, Jahrb. d. Radioaktivität u. Elektronik 4, p. 411, 1907.
[^einstein]: A. Einstein, Ann. d. Phys. 17, p. 891, 1905. The two cases were made explicit later: H. Minkowski, Phys. Zeitschr. 10, p. 104, 1909.
[^blackwell]: D. Blackwell, Ann. Math. Statist. 24, p. 265, 1953.
[^form]: Study 024. A second model sorted the fields again and agreed in 91% and 88% of the cases on whether a field changes the agent. That texts and enforced limits should stand apart in one file is also proposed by S. Agarwal, *Agent Context Interchange Protocol*, Internet-Draft, October 2026.
[^words]: Study 030. The first was Claude Opus 5.6, by patterns that are published with every name and its kind. The second was GPT-6.3 Astra. It could answer "none of these", and never did. Cohen's kappa is 0.55.
[^atif]: M. Bleigh, *Agent Trajectory Interchange Format v2.0*, RFC 0004 of the project Harbor, a draft of November 2026. Study 030 says how we counted. In our first count ATIF was ahead, because other tools can read it.
[^arrival]: Study 014. The 95% interval is 21.3% to 27.5%.
[^limit]: Study 020. With one to four missing bits, Haiku 5.5 was right in 52.6, 22.7, 11.5 and 6.0% of the cases, Opus 5.6 in 50.8, 25.8, 13.8 and 7.6%, and GPT-6.3 Astra of OpenAI in 53.1, 25.5, 9.4 and 8.6%.
[^ages]: Study 023. In study 022 GPT-6.3 Astra got 87.3%. Opus 5.6 was right in 93.7% of the cases from popular projects and in 88.2% of those from projects with 100 to 999 stars, and Astra in 89.2% and 82.4%. This comparison wasn't planned.
[^line]: Study 028.
[^order]: Study 029. The two files have 163 and 59 lines, and hold what each model got wrong in earlier rounds.
