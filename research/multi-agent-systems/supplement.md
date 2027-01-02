# How to read the evidence

**The paper, pp. 1–19.** Sections 1–4 separate a person’s decision from control of the work. Sections 5–8 ask when the wait delays the finish. Sections 9–15 ask when another worker helps, when a question disappears and who may spend the last unit. Sections 16 and 17 apply governance, configuration and enforcement to one change in a program. Sections 18–24 follow three real runs of many agents on one machine. Sections 25 and 26 say where the argument ends and how it could be tested.

**Five studies of coordination, pp. 21–33.** Multi-Agent Systems 001 and 002 compare schedules for the same work. The follow-up varies the time at which capacity is lost. Study 003 follows a refusal through a fixed graph. Study 004 compares ways of asking and assigning work. These are constructions with known answers, fixed costs and declared dependencies. Study 005 is of another kind. It measures three runs of real agents on real work and compares them with made-up ones.

**One team in use, pp. 34–42.** The changing reply is a scripted example. The settings, prompts for scientific work, proposed stages of a larger experiment and comparisons with other systems explain what could be tried. The proposed trials remain open. Page 41 names newer work by others and page 42 the program that came out of this paper.

**Earlier GAL research, pp. 43–51.** Page 43 follows the decision in Governance G001. Page 44 follows the instructions in Agent Configuration. Page 45 follows the act in Enforcement E001–E008. Pages 46–48 examine another reviewer, another attempt and another worker. Page 49 considers a machine able to do the work. Page 50 follows a combined change to review. Page 51 shows how workers can object independently under one decision. A number belongs to its own series. Company 004 concerns collaboration, Agent Configuration 004 portability and Multi-Agent Systems 004 the division of decisions and work.

**Testing the claim, pp. 52–54.** The next experiment and the three earlier predictions are distinct. The final page gives the checks for the five studies. The accompanying source register identifies the dated studies behind this synthesis.

**How this record changes.** Give a new observation its own date, inputs, check and result. Name the earlier claim it tests and record any change in the definition. Keep the failed prediction and the new test side by side. A change in what the team should do requires a decision of its own.

# What fits before the answer arrives?

*Governed Coding Swarm*\
Multi-Agent Systems Research · Studies 001 to 005 · 2 January 2027 · Draft 0.6.0

Two agents check a release. Each can make one check per round. The three checks of the manual can start at once. The four tests of the program must wait for the developer to choose a system. The reply comes at the end of round two. Agent A is away for one round.

[[clock]]

**Figure 1.** Above, A is away before the reply. B finishes the manual and the team finishes in four rounds. Below, A is away after the reply. Both agents are present in round two but only one can do useful work. The removal test must wait until round five.

**Why the difference?** By the end of round four each team has had seven opportunities to make a check. The first team has had four since the reply and the second only three. In § 6 the spare amounts are one over the whole schedule and zero after the reply.

**Move the reply instead.** Keep A away in round four. Let the answer come after round one. In round two, A can test installation while B checks the references to figures. They test launch and upgrade in round three. B can now test removal in round four. An earlier reply restores the finish without another worker.

This is an illustration in equal rounds. A round has no fixed duration in seconds. The program moves the names of the checks through a queue. It performs no installations or tests on a release.

# When a worker waits with the question

**Study 001.** We fixed the following finite set before generating the first table. The number of ready checks runs from zero through ten and the number waiting for one answer from one through ten. Teams have one, two, four or eight workers. The reply comes at time zero, one, two, four or eight. The product of the four counts is $11\cdot10\cdot4\cdot5=2{,}200$.

**Study 002.** We kept the inputs and compared two ways of recording the same unanswered question. One reserves a worker until the reply. The other counts questions separately and stops taking work at two open questions. There is only one question in these schedules. For a third comparison we let all work wait, then use all $w$ workers. The finish is $d+\lceil(a+b)/w\rceil$.

**Table 1.** Number of schedules finishing at the earliest time permitted by § 5. Each row contains the same 550 inputs for all three arrangements. Every task has unit duration and all permitted claims succeed.

[[losses]]

With one worker, holding that worker is a full pause. With eight workers, at most ten checks are initially ready. Seven workers can finish all ten in two rounds. With eight workers, the two rules for continuing work differ in only three cases.

Of the 627 delays when one worker was held, 322 lasted one round and 145 lasted two. The counts for three through eight additional rounds were 20, 80, 10, 10, 10 and 30. The longest delay occurred with one worker. Holding everyone delayed 1,348 finishes.

**What the counts tell us.** We counted every case in a fixed set. Its composition determines the counts. They yield no estimate or confidence interval for how often delays occur in practice. We measured no human response times, model outputs, token costs or production workloads.

We calculated the earliest finish separately from the simulation. At that finish both inequalities had to hold. One round earlier, at least one had to fail or the reply had yet to arrive. We also tested traces containing an early start, a duplicated check and excess work in a round. Each was rejected.

# Which lost places change the finish?

**Follow-up to study 002.** The ties in Table 1 led to the question in § 6. We wrote down the proposed test after seeing those ties and before enumerating the removals. This distinction matters. The removal test is a follow-up on the same inputs.

[[grid]]

**Figure 2.** The three outlined cases have the same total loss. Start at the lower right of the three and move up and left. The first two cases finish on time. The third loses two places after the reply, leaving only two for three tests. The entries are the required extra rounds, with both workers available again.

**Independent calculation.** Fix the original finish and take away $u$ early and $v$ late places. Try each integer $x$ from zero through the number of ready checks. Accept an extension of $n$ rounds if some $x$ satisfies

$$x+u\leq wd,\qquad a-x+b+v\leq w(T-d+n).$$

The first inequality puts $x$ checks before the answer. The second places the remainder. We tested the predicted extension and, whenever it was positive, the extension one round shorter. Feasibility increases with the extension.

We varied $u$ and $v$ from zero through the entire supply on their respective sides of the reply in each of the 2,200 rows. Of 254,866 combinations, 83,067 kept the deadline and 171,799 missed it. The formula agreed with this independent calculation in all cases.

Using total capacity alone would have accepted 82,088 of the missed deadlines. A schedule with more places has more possible removals and so contributes more often to this count.

# Which checks does one answer settle?

**A record we can inspect.** Two workers ask which system to use for the same release. One recommends Linux, the other Windows. The lead keeps both recommendations. A single choice can settle both requests. Change the facts of the second request so it concerns the system used by a customer. The two records must now remain separate. The change of facts can matter even if both agents recommend Linux.

**How the program groups requests.** The lead supplies the scope of the decision. Within it the question, the recorded facts and the ordered choices must agree exactly. Each task retains its recommendation. With grouping off, each task has its own question. Equivalent requests worded differently can be missed. Two requests which omit the same exception can be combined in error. The program cannot detect a fact that nobody supplied.

**What a reply does.** The host establishes the source of the reply. The program cannot authenticate a person. Silence leaves a task waiting. Refusal ends the request. The program rejects unknown and duplicate replies and choices outside the offered list before returning any result for the batch. It tells the host which tasks may resume. The host must apply that result to the right tasks and recheck the facts.

**What a worker can do.** A worker takes a ready check and becomes its owner in one indivisible operation. It does the work outside that operation. Only its owner can return the check. Leaving a question frees the worker. The host supplies eligible work. A stop signal or a full question list closes admission. The strict pause setting admits at most one task at a time and closes admission at the first question. In the “Hold all” column of Table 1 every worker can resume once the answer arrives.

**What we tried.** In the release example the four requests led to one question. Changing only the facts of the upgrade left it waiting after the other three had an answer. In a separate test twelve simultaneous requests for the last check produced one owner. A different worker could not return the result. Separate tests covered a worker taking other work, changes of facts, different recommendations, refusal and invalid replies. All workers shared one process. The trials do not establish what happens across machines, after losing a coordinator or after a crash while recording a real reply.

# The effect of a refusal on later questions

**Study 003.** A translation needs an editor’s agreement. Setting the translated pages needs the translation. Choosing a typeface for these pages requires a decision. Checking the figures in the original can proceed separately. The editor declines the translation.

**Trace.** With every question left on the list, the lead still asks about the typeface. A rule that stops new work at one question will hold the figures too. With the rule of § 11 the typesetting question disappears. The figures can be proposed for checking. No work on the translation is proposed. If a second task needs the same choice for the original, its question remains.

**How we counted.** Write the tasks in a fixed order. Any earlier task may be a mandatory prerequisite of any later one. Each task has no question, an outstanding question, an answer or a refusal. Each question belongs to one task in this count. For $n$ tasks there are $2^{n(n-1)/2}$ graphs and $4^n$ assignments of states per graph. We used $n=1,2,3,4$.

**Table 2.** Questions and retained questions count occurrences. The last column counts states in which an independent task first becomes eligible for consideration when the open-question limit is one. We assume enough budget, no work yet completed and no general stop.

[[branches]]

The lists differed in 2,807 states. Each answer was supplied to the program. The program could neither find a dependency nor infer a refusal. Most states have four tasks. These totals give no distribution for real projects. Some states may never arise in a particular order of work.

**Independent check.** We traced each task backwards to every prerequisite and compared the result with marking tasks forwards. A formal path test in Lean (*Questions.lean*, theorem correct) supplied 1,024 further comparisons covering the four-task graphs and refusal masks. A deliberately altered rule looking only at the immediate parent missed the typesetter in a chain of three tasks. A separate test kept a shared question and only the surviving recommendation.

# Three ways to divide the same work

[[division]]

**Figure 3.** A and B are workers. The arrows show who can ask or assign a check. In the middle either worker may speak, but they first agree which will ask about a shared decision. On the right the workers request their own checks from a common list. The person deals with the lead throughout.

**What the person can observe.** On the left and right a single lead may present exactly the same question. The records that distinguish these arrangements are the assignments. A lead can select B for the upgrade check. If the lead only specifies that the check needs a copy of the customer’s system, either suitably equipped worker can take it.

**What the workers must know.** A and B may work in isolation on different originals. If both need the same last copy, they must agree who takes it or have that settled before they separate. A common list is one way to reach agreement. A lead approving each claim is another. Two private lists with the same entry marked free do not suffice.

**A result still needs a check.** A records the exact edition and the fault. B reproduces the fault against that edition. The lead gives the developer the evidence or explains the disagreement. The diagram leaves out these return paths so that the question and the claim can be compared separately.

This is a comparison of three arrangements of one team. Physical distribution is a further choice. A single process can let workers claim work. Many computers can still wait for one dispatcher.

# When does one conversation save a question?

**Study 004, first calculation.** There are five successive pages. On each page two workers ask whether they may inspect a copy. The same copy under the same conditions requires one yes or no. Two different cases need two independent answers. Thus there are two possibilities of the first kind and four of the second. We take every sequence of five, including five successive refusals.

**Table 3.** Totals over the same 7,776 sequences in every row. A request calls for one answer. Two requests in a single message still count twice. The count of checks allowed includes both workers when both have permission. Each has its own check.

[[counts]]

**A count by hand.** The ten places for an answer in each sequence give 77,760 places in all. At any one page, $2\cdot6^4$ sequences need only one answer. Subtract $5\cdot2\cdot6^4=12{,}960$ repetitions. The remaining 64,800 decisions include refusals. There are 32 sequences needing five decisions, 320 needing six, 1,280 needing seven, 2,560 needing eight, 2,560 needing nine and 1,024 needing ten.

**How to read the tie.** We supplied the scopes, gave both readers the same information before they spoke and made repeated answers agree. The two grouped lead rows use the same question rule. A different claim order affects no permission. Peers must first communicate to choose their reporter. The advantage of a single human contact in this example is that the same agent can account for all the answers. We put no price on that advantage.

Counting each sequence equally gives greater weight to pages with separate decisions. There is no evidence here about how frequently a real reader sees two copies, how quickly the lead recognizes a difference or how much effort the person expends.

# How much work separate allowances leave out

**Study 004, second calculation.** For a budget $B$ the first worker has $B+1$ possible shares. The second has the remainder. On each side the demand runs from zero through the whole budget. Hence $(B+1)^3$ cases. Each check has a distinct name, needs the apparatus on its own side, and costs one unit.

**Table 4.** *Tie* and *shortfall* compare separate allowances with a common account. A shortfall is a case with at least one missed check. The last column counts cases where reversing the order of workers on a common account changes the set of checks. It overlaps the preceding columns.

[[budget]]

The lead alternates between sides that still have work. For the common account we also let each side go first and take as much as it can. All three attain the same total. Returning unused units and then allocating them to unmet demand also attains it. No new units are created.

For a budget of six, a split of three and three can miss three checks. A split of one and five can miss five. These are worst cases. A fixed unequal split can be the better choice when one knows which apparatus will be needed. The table does not measure how long a worker waits to obtain a unit.

# Three runs, one machine in each

**Study 005.** On 2 January 2027 agents worked through lists of our own unfinished work three times. A program gave every free agent the next piece. An agent asked one open model until it had an answer. In each run we rented one GPU for a part of the time. Before and after that the questions went to a machine that others use as well. All agents ran on one server with 16 processors. No agent spoke to another, and none could change our files.

**Table 5.** Three runs. The second block concerns only the rented machine, and so do the minutes and seconds paid for. A question of the second run took the machine so long because each was an agent’s first, with much to read.

[[three-runs]]

**How full.** Our record holds the new, the repeated and the written tokens of each question. Divide each number by the speed that the machine reaches when it does only that. Add up the questions that began and ended while the machine was there and divide by that time. Sixty-four agents who asked at once gave 101 per cent by this ruler, and 106 with the wrong speed for repeated text. An error of a few points must be expected. In the first run our count of the tokens and the machine’s own agree within one per cent.

**What a reader can check.** *measure.py* computes the second block from three small files. *simulate.py* writes the same files for a run that never happened, and the tests compare what the one program finds with what the other put in. The program *figures.py* makes the tables and the figure from *runs.json*, which holds only these sums. Our own record names our work, and the speeds of the machine belong to a service. Both stay with us. A reader can therefore check the method and cannot check our numbers.

**What the table leaves out.** An answer counts when it has the form that was asked for. Nobody has checked that it is right. The price of an answer leaves out the people and the building of the programs.

# What we expected of the third run

Before the third run began we wrote down five expectations. A sixth was added during the run, before any token had been counted. The protocol gives their words and the time of each change.

**Table 6.** What we expected and what happened.

[[expected]]

**Three held.** The first answers came apart as planned (E2). The pieces came back as often as in the first run (E5). While the agents were in step the machine was about as full as § 21 says (E6). It was fuller than the formula allows a team that moves as one, if a question costs the server the same at every time.

**Two failed.** We had expected the numbers of the first run to hold for other work, and they did not. With the speeds we had written down the machine was 89.9 per cent full in the middle of the run, just short of ninety. One of them was wrong, as we have said, and with the right one it was 81.5 (E3). An answered piece took 6.4 seconds of the machine by the first count and 6.03 by the second, and we had allowed 6.0 (E4).

**One was not met in substance.** E1 spoke of a rule that had been changed four minutes before we wrote it. The machine now waited much longer and ended when its time was up, with 114 pieces that nobody had begun. Its own log has two moments without a question while such pieces waited, 3.6 seconds from the 53rd second on and 1.7 from the 81st. By the rule of the second run we should have lost it at the first. Before we saw this log we had written that we should then count E1 as not met in substance.

**Why the machine was not fuller.** An agent needed 6.0 seconds on average between an answer and its next question, against 4.0 in the first run. In the first four minutes and in the last eight it needed ten to thirteen. By the record of the system our server’s processors were busy for 89 per cent of the time between 15:00 and 15:40. At 3.58 seconds for each question the agents and the program around them needed half of the server. The rest of the 89 went to other work on it, in which our own analysis had a small part. In the twenty minutes of the first run for which we have this record the processors were busy for 70 per cent.

# How agents fall into step

[[waves]]

**Figure 4.** Questions under way in the first five minutes. Above, all agents asked together, got their answers together and then had nothing to ask. Below, they began one after another. The record is exact to one second.

**What the lower curve shows.** The door let the agents in over 73 seconds. The last of them had its first answer after 79 seconds. From then until the 220th second the number of questions under way went up and down between none and forty-four. A question took the machine 0.31 seconds in this time, and in the whole run it cost the server 3.58 seconds of a processor. A team in step could so have kept the machine busy for 58 per cent of the time. It was busy for 66. From the fifth to the 36th minute the waves were flatter and the machine was 86 per cent full. We have not found out why the waves lasted so long, or why they became flatter.

**The machine sees a question later.** From the 90th second on we also have the machine’s own count of its questions, once a second. It held 20.3 on average where our record holds 25.9. So a question was on its way for some 2.5 seconds before the machine had it. We do not know where that time went. At the first silence the door looked some 0.8 seconds after the last answer, and some 2.8 seconds more went by until the first new question arrived. So the way was the larger part of that silence, and the door’s delay the smaller. The made-up runs leave the way out, and so does the proof. Both count a question from the moment it leaves the agent.

**Table 7.** Made-up runs with 100 pieces each, fifty for each entry. Lost means that the machine was given back, after one second without a question, while there were pieces that nobody had begun. The silence is the longest on a machine that waits for ever, the median of the fifty runs. The slow door looks every two seconds.

[[beginnings]]

**What the made-up runs add.** With a joint beginning every team of 24 agents and more lost the plain machine in all fifty runs. With the door none did. Eight agents lost it even so, for the door lets the first eight in together. With sixteen it was lost once, after everybody was in. The door works only while somebody stands at it.

**What depends on the machine.** Machines that write slowly were lost less often. On them the first answers of 44 agents end over 3.1 seconds, on the plain machine over 1.5 and on the two that write quickly over 0.8. How often a slow door fails changes as well, from never to every second run. With 44 agents only the door that looks at every moment gave the same result on all five. The whole work took between 7 per cent less and 1 per cent more time with it than with a joint beginning.

These runs contain nothing but what our explanation needs. They show that it suffices. They cannot show that nothing else was at work.

# What went wrong, and where it lay

**In what the agents shared.** The joint beginning cost us the machine of the second run. The door of the third ran on the server it was meant to relieve, and its questions took seconds to reach the machine. Most of what a question costs that server are our own checks of what an agent may do. In a rehearsal they took nine tenths of 3.35 seconds.

**In what each agent was given.** The limit on the length of an answer also counted the agent’s thinking. Seven pieces of the first run came back without an answer for that reason, and seven more had used up their allowance for reading. Long changes were cut before the agent saw them, so that twelve of 134 answers rested on a part. A rule about file names hid files that 65 of 330 pieces needed. We found that before the large part of the second run.

**In what became of the answers.** A check before publication refused one good piece because of a word in the name of a folder. Two answers broke off in the middle, and we have not found out why.

**What did not go wrong.** No piece had two agents at the same time, and nobody could write where another was working. So these runs cannot tell us how agents fare when their work overlaps.

We had looked for trouble between the agents. Most of it lay in what all of them used and in what we had given each of them.

# One team through five changes

**1. What does the person permit?** A developer asks for a report on a proposed change. The lead records the outcome, the checks, the deadline, the cost ceiling and the prohibition on changing the published copy. Readiness requires the right revision, the original material and permission to inspect it. A proposal that silently adds publication fails this first comparison.

**2. Which work is independent?** Two workers can inspect different copies. One verifies references while the other checks examples. They may consult one another about a discrepancy. They need the same edition and a way to identify the evidence. There is no reason to send every intermediate message to every worker.

**3. What has to wait?** The examples require a choice of system. The worker gives the lead the alternatives, evidence, recommendation, deadline and affected checks. It returns to other ready work. The lead can collect questions without moving keyboard focus. A request to wait for an answer is a separate instruction and suspends new work at the agreed boundary.

**4. What changed?** An answer names one system. The customer’s edition changes. The lead keeps the answer for its original scope and reopens the affected checks. A refusal closes only work requiring the refused step. If two workers propose different edits to one line, keep both proposals and reconcile them against the same original before accepting either.

**5. What is finished?** An independent check confirms each result against the right edition. The lead returns a single account of the changes, evidence, expense, unresolved disagreements and omissions. One authorized path applies any accepted changes. Preparing a change gives no right to apply it.

A conversation can continue while a written procedure runs on the settled part of the work and workers take separate checks from a list. The procedure fixes an order. A worker’s freedom extends only to the checks currently offered. A new fact may change the order, the available checks or the question itself.

# A reply changes after seven checks

**Worked example.** Give a team nine units. The seven checks in § 1 each cost one. Drawing up a complete report costs another. Have the lead record which system the developer chooses. Let two workers take checks from the list and stop making new claims when two questions are open. Here is a reconstruction from the ten observations in the accompanying replay.

*Lead.* “Installation, launch, upgrade and removal all need a system. Three checks of the manual can proceed. Which system shall we use?”

*Developer.* “Use one worker for now.”

The lead has a new worker limit and still has no system. The spelling and links have already been checked. One worker takes the figures.

*Developer.* “Use Linux. Both workers can continue.”

One worker takes installation and one takes launch. The next two checks are upgrade and removal. At the end of the seventh check two units remain. The team can prepare the report.

*Developer.* “The upgrade has to work on our customer’s system.”

*Lead.* “Six checks still stand. I can use the remaining two units to repeat the upgrade and prepare the report. Which system does the customer use?”

There are two continuations. A refusal leaves six checks and two units. The lead must say the report is incomplete. If the person answers “Windows”, the team repeats only the upgrade. With the last unit it can prepare the report. The earlier upgrade still costs one unit. Its evidence answers a question we no longer have.

**What was replayed.** The sentences above illustrate the supplied decisions. No program had to interpret them. We supplied the worker limit between rounds, the changed requirement and the records of successful checks. A refusal and an answer start from the same saved state. With a full pause, even the first two checks wait. Without grouping, four opening questions exceed the specified limit.

The example was written after the enumeration. It concerns proposed work and the validity of evidence. It measures no actual expenditure, installation or time spent with a person.

# One mode, several independent choices

Keep one record of the goal, decisions, limits, evidence and outstanding work. Change the rule for the next assignment as circumstances change. The following is a proposed way of using the results. The studies do not identify the best settings.

**Direction.** Let the lead retain the next step when one finding will determine what to try next. Use a written procedure when the stages and checks are known. Within any stage, let available workers take the independent steps. If a worker discovers a missing premise, return that question to the lead. The rest of the stage may still be open. These choices concern parts of the same job.

**Limits.** Set the number working at once, the number of open decisions at which to hold new assignments, and a ceiling on total starts separately. Count failed attempts and outstanding commitments. Limit time and expense for the team as a whole. At the next claim use the smallest applicable limit, including any limit imposed by the person, the host or the work itself.

**Interruption.** Choose whether to group equivalent questions, whether a question moves the person’s attention to the reply box, and whether to stop all new work until an answer arrives. Choose separately whether the person must review each task. Showing a question, asking for a decision and waiting for that decision are different acts.

**Work distribution.** A worker can claim from a shared list or use a separate allowance for a disjoint part of the work. Give priority to checks on which many others depend. Set aside the cost of indispensable checks. A disconnected worker may need to wait if a decision is revocable. One can allow exchanges of evidence between workers without giving them permission to act on behalf of the person.

**Where to work.** A person may allow a check on this computer or on a machine supplied by a service. Choose the place separately from the way tasks are assigned. A worker can repeat the choice. If the host forbids it or the chosen machine is unavailable, stop. Permission to read a project here need not cover copying it elsewhere.

**Reconsider the choice.** At a completed check, a new question, a refusal or a change of limits, count again which tasks are ready. If there is only one, leave the others idle. If there are many, compare the expected gain from another worker with the time to prepare, check and combine its work. A worker that repeatedly fails the same check needs a changed method or a decision from the lead.

The person can always narrow the agreement. No adjustment by the team can widen it.

# Changing the limits during work

**Parallel work.** First ask whether the next task is independent, within budget and equipped with its inputs, permissions, tools and check. Count a worker before its start can wait. If the person lowers the limit from three to one while two are busy, give out no more work until both have left. Do not lose track of either. Raising the limit does not make a blocked task ready.

**Frequent decisions.** The lead can take one proposal at a time, or let workers leave several questions. Count distinct decisions after matching the scope, facts and alternatives. When the queue grows, hold back work likely to add questions. Compare that choice with stopping all new claims at a fixed limit. Work already accepted may add questions. Revise the estimate from observed arrivals and replies. The better rule for a real person is open.

**Background work.** A task that must run unattended needs a named owner and a way to inspect it, stop it and recover its outcome. A search needs an allowed source and a record of what was read. A monitor needs a time limit and a condition for waking the lead. Repeated work needs an identity for each scheduled occurrence. A missed occurrence and a completed one whose report was lost require different treatment.

**When contact is lost.** Stop new commitments if authority or remaining funds cannot be established. A missing bill cannot release a reservation. A worker’s silence leaves the result unknown. Recover the recorded owner, claim, answer and effect before retrying. A second attempt must never spend the same reservation. A local lock in one process does not provide this guarantee across machines.

**One stop.** A stop closes new assignments, including retries and subsequent stages. Workers report what they have already done, what can be interrupted and which effects remain uncertain. A request to stop, confirmation of cancellation and proof that no further charge can occur are three observations. A detached worker may make the last two hard to obtain.

# Which evidence should workers pass on?

Consider a research group asking whether two descriptions of a physical system make the same prediction. Giving the problem to a thousand agents could mean a thousand guesses at the same answer. It could also mean examining a thousand different cases. The two experiments need different records.

**Divide the question.** A scout locates relevant sources and removes duplicate entries. A reader states an assumption and points to the passage. A finder looks for a counterexample. A calculator supplies a reproducible number. A prover gives an argument that can be checked independently. A referee tries to refute the claim without first seeing its author. A judge states which test resolves the disagreement and records the cases it cannot decide.

**A specimen instruction.** *Use only the two supplied models and parameter ranges. Find a pair whose observations agree within the stated tolerance while the parameter of interest differs. Return the inputs, the two predictions and a calculation another reader can repeat. If you find none, report the range you examined. Do not infer impossibility from a failed search.*

**A second instruction.** *Recompute the two predictions independently. Try a boundary case and a change of units. Give the first discrepancy, its inputs and the size of the difference. If a premise is missing, say which one. Return an undecided result when the comparison cannot be made.*

These are proposed instructions for a comparison. Test a task description alone, the same text with a role name and the same task with an explicit evidence requirement. Hold the model, tools, time and data fixed. Measure correct results after independent checking, valid objections, missed errors and cost. A title by itself supplies neither a method nor a check.

A faster research cycle may require fewer agents. Remove a repeated calculation, prepare an independent check once, reuse an unchanged result, search first for an observation that distinguishes the theories, or improve the slowest instrument. Measure time to a checked distinction, including attempts which fail.

# From two workers to a thousand

**First make the check fail.** Give the checker an incorrect result with a known fault. Give it a correct one as well. If either is mistaken, increasing the number of workers only gives us more unexamined claims. Keep test cases apart from material visible to the workers. Check an accepted number against the run that produced it.

**Then vary one thing.** Try two workers with two independent reviewers. Compare work by the same provider with work checked by a second provider. Preserve the permitted data, tools, cost and time for each. Different names alone supply no evidence of independent errors. Vary the number working at once separately from the total started over the experiment.

**A proposed sequence.** If the checks hold, compare ten, fifty, two hundred and a thousand starts in all. At each size record how many were ready, admitted, running, waiting for input, repeated, rejected, verified and left unresolved. Count an unsuccessful start against its limit. Include preparation, checking, waiting, retries and unused reservations in the account. Keep a stop rule for a lost answer, wrong acceptance, absent cost record, duplicate action or failed cancellation.

**How far a service helps.** Configuration can state who may do what. A control must prevent the forbidden action at the point where it can occur. A decision record ties the action to its scope and date. None alone shows that a worker has the required input or that an accepted claim is true. Test delivery of the rule, refusal under the rule, a valid completion, a changed check and the evidence after a restart. A service that cannot run a required test must return an unknown result.

**What justifies another machine?** Count the ready checks that cannot use existing capacity. Compare the value of the time saved with the time and cost of bringing the machine into service, transferring the work and checking the result. Record peak simultaneous work, service capacity actually added and useful results separately. More traffic by itself proves none of these. This is a proposed trial. The calculations in this paper never start a real worker service.

# Other ways of organizing the same team

**Central direction and peer routing.** [Magentic-One](https://arxiv.org/abs/2411.04468) puts planning and revision with a lead. [AgentNet](https://arxiv.org/abs/2504.00587) lets agents route work using their own knowledge of their neighbours. [AdaptOrch](https://arxiv.org/abs/2602.16873) selects an arrangement from the work graph. Ask a separate question of each. Where is a changed human decision recorded, and which workers learn that an earlier answer no longer holds?

**One human contact.** [Magentic-UI](https://arxiv.org/abs/2507.22358) studies joint planning and intervention. [HAS-Bench](https://arxiv.org/abs/2607.04329) varies the human role and evaluates the interaction as well as the outcome. [When Should AI Agents Ask?](https://arxiv.org/abs/2610.41129) considers the choice between asking, looking for information and continuing other work. That choice is separate from our test of whether two requests require one answer.

**Coordination has a cost.** In an [engineering account from Cursor](https://cursor.com/blog/scaling-agents), contention for a common file slowed workers and the team separated planning from execution. In [1,902 coding runs](https://arxiv.org/abs/2608.16801), Destefanis and Aste found that naming a coordinator did not reliably improve success. A shared list can be useful even when asking each worker to edit the same file is expensive. Measure time holding the list separately from time doing the work.

**Several small teams.** Where a reliable test can score each attempt, [Wang and others](https://arxiv.org/abs/2611.09798) compare parallel teams with independent attempts and one larger team. A new design for one program and a correction in each of a hundred programs call for different measurements. The former may need one successful attempt. The latter needs a verified result for every program.

**Scope of this comparison.** These studies use different tasks, budgets, definitions of a team and ways of involving a person. They provide alternatives for a controlled comparison. Their results cannot be pooled to rank the arrangements in Figure 3. This is a selected review. It makes no claim to cover every published system.

# Newer work on many agents and one machine

We have read the summaries of the following papers, and of the first its section on how agents start. We have repeated none of their measurements.

**The agents’ own server.** Y. Sehgal and others, [Diluted, Not Removed](https://arxiv.org/abs/2612.33685) (December 2026), put up to 64 agents on one server. For their task the work done stops growing at about four agents for each processor, whether they start together or not. An agent then needs twice the processor time. Our second and third runs had fewer than three agents for each processor.

**The machine’s memory.** A. Valse and others, [Prefix-Cache Thrashing](https://arxiv.org/abs/2612.29390) (December 2026), ask up to what load a machine still finds the text it has read before. W. Huang and J. Liu, [Bursts That Outlast Themselves](https://arxiv.org/abs/2611.13412) (November 2026), find that a burst of a few minutes can leave a machine slow for more than an hour. Admitting fewer newcomers rescued one of seven such runs. Holding back sessions that were already in rescued all seven. A door like ours can do only the first. S. He, [Serving Agentic Robot Fleets](https://arxiv.org/abs/2611.01404) (November 2026), sees the work done fall to a quarter between 20 and 32 robots. In all these cases the machine has too much to do. In ours it had nothing.

**Between two questions.** T. Xia and others, [Idleness is Relative](https://arxiv.org/abs/2606.00866) (May 2026), Y. Sui and others, [Parallelizing Tool Execution and LLM Generation](https://arxiv.org/abs/2603.18897) (March 2026), and H. Kang and others, [ThunderAgent](https://arxiv.org/abs/2602.13692) (February 2026), deal with the time in which an agent’s commands run. They free the machine’s memory meanwhile, run a command before it is asked for, or prepare the place in which it will run.

**What a team costs.** K. Samway and others, [Scaling Inference-Time Compute with Teams of Coding Agents](https://arxiv.org/abs/2610.17471) (October 2026), find teams better than one agent at three to seven times the cost. Z. Lyu and others, [When Are Parallel Subagents Effective for Coding?](https://arxiv.org/abs/2611.33893) (November 2026), find one to five points at up to 3.8 times the cost. D. Tran and D. Kiela, [Single-Agent LLMs Outperform Multi-Agent Systems](https://arxiv.org/abs/2604.02460) (April 2026), find one agent as good or better on questions of several steps when both may think equally long. Our runs compare nothing of this kind.

**What we looked for and did not find.** On 2 January 2027 we searched for work on agents in step that lose a machine which is given back when nobody asks. We found none. That does not show that there is none.

# From the paper to a program

[GAL Teams](https://github.com/gal-run/gal/tree/main/products/gal-teams) 0.1.0 has been public since 2 January 2027. It is a library for one process with a command that replays a written conversation. It calls no model and no person. Its own check compares it with Lean in 12,428 cases and requires eight broken copies to fail.

**What it takes from this paper.** One lead keeps the conversation, and workers take the next ready task themselves (§§ 2 and 3). Questions with the same words, facts and choices become one, and one reply reaches every task that waits for it (§ 4, *Division.lean*, theorem repeated). A worker that asks is free for another task (§ 8, *Team.lean*, theorem independent). All claims take units from one account (§ 13, *Division.lean*, theorems exact, reverse and noDouble). A group of tasks that cannot all be paid for changes nothing when it is refused (*Wave.lean*, theorem refusal).

**What it leaves to the program around it.** That program registers only tasks whose prerequisites are met, so it must follow a refusal through the plan itself (§ 11). It must check who gave an answer. The objections of § 16 and the door of § 20 are not in version 0.1.0. Whoever lets many workers begin at once on one machine must bring a door along.

# How one decision reaches many workers

**The installation in § 16.** On the morning of the test a developer agrees that either worker may try the installer on a copy. In the afternoon the customer replaces the original. May we still rely on the morning’s result? Five inquiries in GAL Research supply different parts of the answer.

[[rulings]]

**Governance G001.** *When Decisions Become Spacetime* asks where and for how long a decision applies. Record the activity, route, conditions, decision, owner, version, scope and time for reconsideration. Seven requirements in the original inquiry yielded no complete decision from structured fields alone. Some ownership and route information existed elsewhere. A person still had to settle what the words covered.

**A change during the test.** The old evidence still describes the old copy. Test the replacement separately if it is within the decision. If the decision named the old revision, ask whether the new one is covered. The person can settle the scope for both workers in one reply. The lead records the reply and the cases it leaves open.

**The return path.** A worker reports which rule actually governed the act. The decision owner can then compare what was authorized with what was possible. In G001 an observer of the active configuration detected ten of ten deliberate disablements on one host. Looking for a file missed the difference. The model assumes an honest observer. Its test of a worker left on the previous version was a reference calculation. Simultaneous delivery to a fleet remains untested.

An answer, a file and a passing result refer to different things. A reviewer should be able to find all three for the same change.

# When workers receive different instructions

**Agent Configuration 001–009.** A rule has an effect and a condition under which it reaches an agent. The order in which two rules apply matters. In one project a root instruction and a local override were present together. Six client profiles produced four readings. Some received the root instruction, some the local one, some both and some neither. A second worker on the same checkout can therefore need a different remedy.

**What survives a change.** Studies 011–012 followed edits and tested removal. A file hidden by an override can become essential when the override goes away. Restoring only what was visible this morning loses the fallback. Record which sources supplied the effective rule and preserve the state needed to recover after a change.

**What workers report.** Study 014 examined 320 issue reports across 16 agents, 125 runs on two agents, 60 organizations and 779 projects. Of 87 reports about configuration, 30 per cent concerned a failure to load and 20 per cent a failure to enforce. The selection describes reports in trackers. It cannot tell us the frequency of a fault among all users.

**What to put before the person.** Studies 015–018 asked how to find a fault, present it and decide whether an additional facility would help. None of the proposed new features passed the stated test in 018. For our team a useful report would name the missing rule, the affected worker and the work that could proceed after a correction. A receipt should tell us what arrived even if no fault was reported.

**Reading the history.** Studies 019 and 023–026 distinguish a configuration from the context it produces at each step. Equal files can give different observations. Different files can have the same effect. Keep the observation on which a decision about a worker was based. An old transcript alone cannot attest to a new act.

# How much of a rule a guard can keep

**Enforcement E001–E006.** A warning can change a proposal. A record can establish what happened. A control on the path to the effect may be able to prevent it. *When Words Become Injectable Infrastructure* asks which acts a particular observer can distinguish and which it can stop. A rule about reading a file requires control of the read. Omitting it from a list of files is insufficient.

**Which cases occur?** Of the 45 kinds of case in the classification, 26 occurred in 236 directives. E007 relates 19 configuration mechanisms to the point that can act on each and the evidence that point needs. A complete classification still leaves open whether a particular worker reports all the relevant facts and whether every route to the effect passes through the control.

**Holding a proposed act.** In G001 a frozen set of 24 constructed actions included twelve harmful cases. A check of words stopped six of these and two harmless ones. With the correct fields supplied, a rule compiled from the decisions stopped all twelve harmful acts and none of the harmless ones. That second result follows from the construction. The experiment isolates the importance of the fields. It gives no estimate of how reliably a running system will recover them.

**A refusal can teach.** In Agent Configuration 031, explaining the correction sought led to forty correct outcomes in forty cases. With a bare refusal only seven were correct, all at the first attempt. Compare E008. With the same joint check, detailed feedback raised useful admissions from two to 95 out of 96 attempts per condition. After repair, adding the extra feature test changed no admission on the live proposals. Section 17 shows why it still mattered for deliberate reversions.

**The limit.** Study 027 distinguishes keeping an act from occurring from guaranteeing that a task is ever finished. A refusal may always preserve the former while every proposal fails the latter. Keep a separate count of tasks still waiting for a useful solution.

# What another reviewer buys

**Table 8.** Agent Configuration 028. We show the average over subsets of four readers for each size. One objection suffices to refuse an answer. The two denominators are 54 recorded errors and 108 correct answers. They were deliberately mixed for review. The figures describe this sample.

[[readers]]

Unanimity let 23 mistakes through. More readers detected additional errors and also withheld more good answers. The early conjecture that the readers contributed nothing was too strong. A lead that counts only mistakes caught would choose four readers here. The cost of holding correct work can change that choice.

**Adding the missing line.** Studies 022–023 provided 694 closed choices in 423 public projects. In 028 the smaller model answered 563 correctly without the 131 selected lines and 666 with them. The best unassisted result was 640. Of the 563 initially correct, 536 stayed correct. The net gain of 103 hides 27 losses. In the review task the informed reader rejected 53 of 54 recorded mistakes. The supplied lines came from the answers. Extraction can itself be wrong.

**Which model?** Study 029 used later runs on the same choices. The larger model led by 73 answers without a file, 639 against 566. Study 028 used 640 and 563. Giving both the file prepared for the smaller model reduced the lead to four. With the other file the lead was 82. None of three pairs established a clear reversal of rank. A comparison of workers must say which facts and controls went with each.

**What to try.** Studies 020–021 ask how much information a task lacks. Before spending a second call on an opinion, obtain a project rule, a main branch revision or a counterexample the first reader lacked. If independent attempts can find different faults, keep both accounts. Measure missed errors alongside false objections and the effort of settling a disagreement.

# What happens when an agent revises a patch

**Delivery and correctness.** In Agent Configuration 010 one instruction changed delivery under a format convention from 30 to 68 out of 86 paired issues. Once the responses were normalized, the code passed 67 and 68 times respectively. In 24 of the 40 delivery wins the edits were identical. Measure whether the receiver could read the patch and whether the patch worked separately.

**A second attempt.** Harness study H001 gave the agent all the failures and selected successes before asking for one repair. Forty out of forty withheld attempts passed the audit. Five failed additional exploratory probes. A procedure that could revise its own rule beat one fixed search. An uncoupled control with the same choice of edits did better still.

**A second opinion.** In H002 a plotting library had to reverse a default axis. The caller had explicitly supplied its limits. A reviewer changed those too. A check of the other axis passed. A withheld test on the relevant axis failed. A separate reader given both reports kept the original patch. That one choice accounted for the whole primary difference between the two revision policies. Evidence that the harness learnt to improve its own rule is still missing.

**Can a judge know?** In *Evaluations Research* 0.2.0 two booking programs were judged by where responsibility for an action belonged. Among twelve constructed implementations and two proposed conventions, a pair required different answers even when the judge saw identical model and application evidence. The assignment file distinguished them. A stand-in recorded the questions. Accuracy with a live judge and acceptance of the conventions by a project owner remain open.

For the installer, give the reviewer the user’s explicit preference as well as the default and the result. Keep the first patch until the alternative has been checked. An apparent improvement may be a change in what the receiver accepts.

# What the next worker needs to know

**A record of one team.** In Agent Configuration 027 and 030 and in § 8 of *A Query Is All You Need*, a single description can reproduce the turns of many agents. It carries the history and the rule for whose turn it is. This gives an order of events. It says nothing about which events took place simultaneously or how long they took.

**How much to send.** In study 031 a session of forty requests gave forty correct results each way. A procedure selecting what to send at each step read about one ninth as much. A different trial on twelve faults with three attempts apiece gave 31 repairs out of 36 against 35. On 36 new faults a revised procedure tied at 36 each. It read about one sixth as much, cost about half as much and took a little longer. Four of the last five expectations failed. Fewer repeated words need not mean a quicker correct repair.

**Who may read it?** Harness study H003 compared places to keep shared memory. Keeping one store for each scope of readers isolated the scopes in its model and kept the notes out of unrelated code checkouts. A team can share a record of a checked result without giving every worker all of the customer’s material.

**What carries over?** Suppose one attempt in ten finds each of five successive steps. In the example in *What Agents Pass On* (033), starting afresh each time needs 100,000 attempts on average if all five must succeed together and the trials are independent. With a perfect check and reusable steps, each step costs ten attempts on average, hence fifty in all. These are different units of work. The example assumes we can recognize and preserve a valid intermediate step. It supplies no estimate of hours saved.

An unchecked intermediate result can propagate an error to every worker. Record the inputs, check, version and limits of reuse before another worker depends on it.

# Assigning work across teams and machines

**Who assigns?** In the December survey in *What Agents Pass On*, eleven accounts of systems using at least fifty agents at once described how they gave out work. A program or superior did it in six. Treating two accounts from one organization as one gave five of ten. Both fell below the predicted two thirds. Four accounts reported at least a thousand agents at once on one job, against an expectation of at most three. The search ended while further examples were still turning up. These are reported cases in a selected survey.

**A proposed alternative.** Let workers offer the cost and time at which each can do a check. The team may choose the least costly feasible offer, reserve the amount, inspect the result and settle a dispute before paying. Bidding can distribute the search for somebody able to work. It leaves the team responsible for a shared limit and the evidence of completion. This is an alternative to compare with first claim and central assignment. We have no measured advantage for bidding here.

**Can the offer be kept?** In *Cloud Computing Research* 001 a request needs two processors and two GiB together. With both machines eligible, 484 of 625 constructed states had enough in total. Only 369 had a machine that could take the request. Adding the totals gave the wrong answer in 115 states. A machine occupied by existing commitments is unavailable even when the worker has permission.

**What to count.** Measure time to assignment on an available machine, time to replace spare capacity and time to bring a new machine into service separately. Compare a ready pool with separate allowances under the same limits. A schedule that could achieve a bound supports the arithmetic. It cannot tell us how many real workers were ready.

# Who answers for the combined change?

**Company Research 004.** *How agents collaborate* looked for evidence of review in Linux history. Between 58.6 and 59.1 per cent of commits carried a review, acknowledgement or test trailer. A narrower prediction failed. The authors expected half the commits to link to one named archive host. Only 13.4 to 15.1 per cent did. An amended definition admitting any address of the archive gave 62.8 to 66.8 per cent on four later cycles. The two measurements answer different questions.

A review can live in the discussion and be hard to find from the change itself. The proposal was to retain the link, the review and who did what. Keep the person responsible for sign-off distinct from an agent reporting a test. A link establishes that an exchange took place. Its contents determine what was examined.

**Who owns the work?** Company Research 005 found concentrated work in 23 of 24 projects and an ownership file in 46 per cent. It studied a selected set of projects. It supplies no estimate of how well agents would allocate the same work. Write the owner into each claim, including the task of reconciling two proposals.

**The last test.** Let one programmer change the installer while another changes the way preferences are stored. The first test used yesterday’s file format. The second used yesterday’s installer. Both can pass and the combined change can lose the preference. A reviewer needs the exact combination, the conditions of the test and a result that applies to both changes together.

If workers have tested that combination already, the reviewer can inspect the evidence. If either input changed, ask which tests are still valid and repeat the others. Keep an independent decision on admission even when the workers select and run every test. One person can receive one account of the combined change without having assigned a single test.

# Two objections to the same change

**An application of Governance §§ 5–7 and Enforcement § 9.** Let the decision owner authorize the trial on a copy and require two observations before accepting the result. One worker must establish that the test used the right copy. Another must establish that it kept the preference. The workers can report in either order. Each can prevent acceptance. Neither can replace the owner’s permission.

**A rule for combining the reports.** For each observer distinguish three states. The report may be missing, favorable or adverse. Start with both missing. An adverse report prevails over a favorable report on the same revision. A favorable report prevails over a missing one. Keep the stronger of the two observations in this order. Combining in pairs gives the same result in every order, including when a report is repeated.

Accept only if the owner permits the act and both observers report favorably for this act on the current revision. The workers may independently narrow the set of results eligible for acceptance. A reviewer cannot reopen a refusal. To consider a correction, the owner opens a fresh revision. Both observations are due again. A late report about the old copy leaves the new one undecided.

**What we checked.** The example in the decision directory follows the earlier research. It is separate from the four study protocols. Eleven Lean results in *decision/Agreement.lean* specify combination, authority and revision. The implementation agreed in 162 cases in each order, covering both owner decisions, three report states and three revision labels per worker. It also agreed on 27 triples of reports. In one race both objections survived. In another the revision changed while old replies arrived. The tests rejected three alterations that admitted stale evidence, lost an objection or accepted one report alone.

**Where the decision lives.** The observers can work separately. The receiver needs a consistent view of the current decision at the act it controls. The example uses a lock in one process. A remote worker with an unexpired permission may still be acting on yesterday’s decision. Require a current check for an act that must stop immediately. If that check is unavailable, the act waits. Other permitted work can continue.

# What a larger trial must measure

**Choose the work first.** Give a team a set of independent checks, a sequence in which every check needs the last, and a plan whose next step depends on a person. In the last case vary the answer, the reply time and the number of decisions. Include a refusal that removes work, a shared decision, a correction of an earlier fact and a request to stop everything. Compare with one worker under the same limits. Preserve the unsuccessful attempts.

**Keep one conversation.** Let the lead show the goal, what is waiting, who needs the answer and the consequences of each choice. Compare a prescribed order with allowing workers to take ready tasks. Change only one rule at a time. Separately vary when a question is displayed, whether it takes keyboard focus, and whether all new work must stop. Measure the person’s time, the number of times work is interrupted and the number of decisions. A scripted answer measures none of that effort.

**Give workers a checkable assignment.** A reader can be asked to find a passage and give its location. A second reader can verify it against the source. A calculator supplies the inputs and a repeatable calculation. A reviewer tries a case in which the proposed rule should fail. A conflicting report goes back to the lead with both accounts preserved. Compare instructions specifying an output and its check with merely naming a role. No role gives an agent authority to approve its own work.

**Count useful work.** Record the ready tasks, distinct owners, simultaneous workers, waiting time, repeated work and accepted results. Include preparation, returning an answer, review and reconciliation in elapsed time and cost. If a second worker finishes a check earlier but the reviewer cannot take it, the final result may arrive no sooner. Count the cost per accepted result, including failed attempts. An idle place on an existing machine and hiring another machine are different decisions.

**Before scaling up.** Start with two workers and a planted error. Interrupt a worker after its claim and the lead after a reply. Verify that the team can account for the original claim, answer and cost after recovery. A lost refusal, a duplicate charge, an unexplained action or a stop that fails ends the trial. Record the model and tools, the permitted actions, the worker environment and the limits on time and money. Test simultaneous work separately from total agent starts over a run.

This is a proposed extension. The three runs of study 005 had no person in them and no work that depended on other work. They say nothing about it. The next page preserves the earlier, narrower comparison and its original criteria.

# What would count against the proposal?

**Proposed comparison, target 31 January 2027.** The December manuscript made three predictions. None of the simulations and none of the three runs in this paper decides any of them.

We would compare three ways of running one team. In *conversation* a lead asks and waits. In a *swarm* workers leave questions for one lead and take other ready work. A *planner* selects one of these arrangements before a task begins. It uses the task description and the available checks. A missing check, a dependency or an expected decision sends the task to conversation. Separate checks with no expected decision send it to the workers. A staged workflow remains a separate question.

1. On tasks requiring at least five decisions, conversation will ask at most half as many questions as the swarm and pass at least as many tasks.
2. On independent work the swarm will take at most half the elapsed time at no more than twice the cost and pass at least as many tasks.
3. On a mixed workload the planner will ask no more questions on the decision tasks than the better of the two fixed arrangements. On the independent tasks it will take at most 110 per cent of the faster arrangement's time.

Reject a prediction if any of its own conditions fails. Report all three. Counting a message with four separate choices as a single question would make the first comparison meaningless. Count each question, including repetitions. Count interruptions separately.

**Procedure.** Use ten tasks of the first kind, ten of the second and a separate mixed set of five of each. Three repetitions of each task in each arrangement give 270 scheduled runs. A program answers only the written decisions, one at a time, after the same wait. For a run to pass, its result must pass the check and its record must show an answer before every dependent action. Two passing runs out of three pass the task.

For questions, time and cost, take medians within each task and then across tasks in the group. Charge failures their full budgets. Keep every run. Record waiting time, work repeated after a reply and cost per passing task. An invented answer fails even when the final file passes its check.

First record the tasks, checks, answer key, model and tool versions, prompts, planner rules, prices, budgets, delay and question limit in a dated public plan. Those inputs remain open. No trial has run. Even this test would use scripted replies. It cannot measure the effort of a person.

# Proofs and means of repetition

**What the proofs say.** In study 001 the proof of the deadline condition constructs an assignment. It puts the smaller of $a$ and $wd$ checks before the answer. If fewer early places are available, replace $wd$ by $wd-u$. The same construction proves the two inequalities in § 6.

Let $e$ and $l$ denote the original early and late supplies. For an initially feasible deadline and $u\leq e$, $v\leq l$, supply $z$ extra late places. The least $z$ that restores the deadline is the larger of the two shortages, over the whole schedule and after the reply. A surplus counts as zero shortage. A whole number $n$ of further rounds suffices exactly when $nw\geq z$. This proves the rounding rule, including equality at either boundary.

**What was checked.** The file *001-who-decides/Capacity.lean* proves the original construction and its two limiting cases. *002-one-conversation/Reservation.lean* proves the result with withdrawals, its rounding, the criterion for early losses alone and the counterexample in Figure 1. We compared 57 generated observations with the calculation. A deliberately altered program that ignored the late shortage failed on the late absence in Figure 1.

*formal/Admission.lean* concerns exclusive ownership, stopping and the budget of a batch. *formal/Team.lean* separates workers from questions. We compared available places in 1,152 states and reply dispositions in 16 cases. The claim proof assumes an atomic change of owner. The reply proof assumes a reliable report of the source. These assumptions are obligations of an implementation.

**Study 004.** *004-one-decision-many-workers/Division.lean* proves the bound for two separate allowances, gives cases of equality and proves what one exchange restores. The reference program checks 384 admission cases and two races between eight callers. All claims share one process.

**Study 005.** *005-many-agents-one-gpu/Silence.lean* proves nine statements. Theorems silence, givenBack and moreAgents concern the joint beginning. Theorems underWay, neverSilent and notTogether concern the door after a look. Theorem tooFew gives a number of agents that cannot fill a machine. Theorems rounds and inStep concern a team in step. The tests take 1,662 cases from Lean’s own output and compare the programs with them. Six altered programs fail, each for its own reason.

**How to repeat it.** The accompanying source includes the protocols, dated tables, proofs, tests and typesetting files. From the Multi-Agent Systems directory run the following with Python 3.12 and Lean 4.36.0 available.

~~~sh
sh check.sh
sh 002-one-conversation/check.sh
python3 -IB example.py
sh 003-questions-after-refusal/check.sh
sh 004-one-decision-many-workers/check.sh
sh decision/check.sh
sh 005-many-agents-one-gpu/check.sh
~~~

The first command regenerates the two scheduling studies and checks the queue. The second checks the recorded follow-up plan, verifies the proof, repeats the enumeration and tests the altered program. The third replays the examples of §§ 2, 5 and 6, including Figure 1. The fourth repeats the path test and Table 2. The fifth tests Tables 3 and 4, two races and the change of system. The sixth checks the two objections on page 51. The seventh checks study 005, makes the runs of Table 7 again and compares Tables 5 to 7 and Figure 4 with the files that hold their numbers. All use local inputs.

**Provenance.** The protocols and follow-up plan have local records, without an independent timestamp. The example was added for exposition after both studies. The derivation uses an elementary assignment argument. This draft makes no claim to priority for that mathematics. Its subject is the accounting of the human decision and the work that can proceed while it is pending.
