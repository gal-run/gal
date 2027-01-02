# Governed Coding Swarm: Unifying the centralized and decentralized properties of multi agent systems

Shay Panuilov · GAL Runtime · shay@gal.run · 2 January 2027 · Draft 0.6.0

*Summary.* A developer gives one answer for four tests. Must the agent who asks also assign each test? Governance sets the limits, configuration carries them to the workers and enforcement checks each act. One lead can speak for the team while workers choose their checks. They must agree about the scope of a reply and about the last unit they may spend. We derive the earliest finish while an answer is pending and the cost of dividing a budget in advance. In 7,776 constructed conversations, workers who agreed who would ask needed exactly as many answers as a lead who combined requests. A lead who passed every request on saved none. Three runs of up to forty-eight agents on a rented machine then showed what the calculation leaves out. Forty-four agents who began together fell silent together, and the machine was given back before a single piece was finished. We derive how long such a silence lasts and prove a rule at a door that prevents it after every look. In a real run that was not enough. What a right answer costs is still unknown, for no person has read the answers.

Two teams ask the same developer the same question.

*“Which system shall we test this release on?”*

*“Linux.”*

In the first team a lead assigns every check. In the second, each worker takes the next check it can make. The developer cannot tell the two arrangements apart from this exchange.

Suppose we see the workers too. By the time the answer comes, one team has made three checks. The other has made none. Can we tell which team had the lead assign the work?

## § 1. What has to wait

In *A Query Is All You Need* we showed how one agent can reproduce the steps of a team if it knows whose turn it is.[^composition] Suppose we also record when each step begins and ends. In the time one agent takes to make one check, two agents may make two. What prevents them?

The manual is the same for either system. Its spelling, its links and its references to figures can be checked at once.

On the chosen system we can test installation, launch, upgrade and removal in any order. Each test starts from its own prepared copy.

Suppose the answer had been “Windows.” We should keep all three reports on the manual. A successful launch on Linux would still leave us to try it on Windows. This gives us a way to draw the line.

*A check can go ahead if every possible answer permits the work and leaves its result useful.*

We suppose throughout that we know which checks have this property. If the person has asked us to wait before doing anything, even a check of the spelling must wait.[^guard]

## § 2. One question and four checks

The person gives one answer. It settles four checks. How do we know that one answer will do?

Change one instruction. An upgrade must now be tried on the system used by an existing customer. The other three tests are to be made on the system the person chooses. The question “Which system?” can be written over all four tests just as before. The answer “Linux” now leaves the upgrade undecided. We must find out what the customer uses.[^scope]

We can count three things separately. In the original case four tests are waiting, one question is open and both workers are free. If the customer’s system is also unknown, the number of open questions rises to two.

A lead agent keeps the conversation. For each question it records which work the answer will cover, the facts offered in support and the alternatives. Two workers may recommend different systems for the same trial. The lead can show both recommendations and ask once. Where the facts differ, the lead must preserve the difference.

Now let either worker take a check from a common list. Taking the check and marking it taken are one act. A worker that needs a fact leaves the question with the lead and takes any ready check. The lead checks the results and reports back. The person need never decide which worker is to read the manual.

*The person can deal with one agent while the workers divide the work among themselves.*

The same agent can keep a record of the decision when the workers change. If the person withdraws the answer, the record must say which tests depended on it. A report from a worker who has yet to hear of the change may describe an earlier system quite accurately and still be useless for this release.

We can now set two limits separately. How many workers may work at once? How many questions may the lead leave open? Let us begin with one open question.

## § 3. What a team centralizes

After the developer has answered, ask three people to reconstruct the work. Give the first the conversation, the second the record of assignments and the third the evidence on which the release was accepted. Each can answer a question the other two cannot.

The first can tell us which system the developer chose. The second can tell us whether one agent assigned the tests or the workers took them. The third can tell us whether the new program was actually tested. The answer “Linux” proves none of the tests passed.

Call assignment *centralized* if one agent decides which worker is to take each check. Call it *decentralized* if a worker can make that choice on its own initiative. Let the act of taking a check also mark it as taken. With such a list either worker can make the choice. The list still has to give the workers one account of who took it.[^terms]

A lead may plan, give out the work and revise the plan as results arrive. At the other extreme workers may pass a task directly to a better placed neighbour. Both arrangements have been built.[^systems] The difference is important even when no human being takes part.

Now let the developer appoint one agent to collect questions, put the answers on record and account for the result. Leave each worker free to take a permitted check. When the worker finds a fault, let another worker try to reproduce it. The developer still deals with one agent. Neither worker needs to ask that agent who should try the next test.

*Centralizing the conversation leaves the assignment of work undecided.*

There is also a difference between choosing work and judging it. A worker can supply a report, a second can reproduce the fault and a program can check the two copies. The lead must explain a disagreement. Counting two votes for a result cannot replace a missing observation.

## § 4. When two readers may ask once

Two readers turn five pages in succession. For each page each reader needs permission to inspect a copy. Sometimes they have the same copy under the same conditions. Sometimes one has a customer’s copy. The wording of the question is always the same. Permission for one page carries no further.

On how many pages may the two use one answer? Let the number be $s$. A lead who checks which copy is meant asks $10-s$ times. A lead who merely passes the questions on asks ten times.

Let the readers exchange the particulars before either asks. If they agree that one answer suffices, the first reader asks for both. Otherwise each asks. The count is unchanged.[^ask]

Each page gives two possible answers if the readers may share one decision and four possible pairs otherwise. Taking all $6^5$ sequences gave 7,776 conversations. A lead who combined requests, readers who agreed who should ask, and a single lead with workers taking their own checks each required 64,800 answers in all. Passing every question on gave 77,760. Each arrangement permitted the same 38,880 checks.

If the readers are still waiting for one another’s particulars, a lead may know sooner that the questions coincide. If the lead is busy the readers may know sooner. We supplied the particulars before either asked. A count of answers cannot decide which method saves time.[^attention]

## § 5. The earliest finish

Return to the original instruction. Suppose a check takes one round, any worker can make it, and the answer arrives at the end of the second round. In the first round the two workers check the spelling and the links. In the second, one checks the references. Both workers can now spend two rounds on the four tests. They finish in four rounds.

Keep one worker with the question until the reply. Only two checks are done when it comes. The five that remain take three more rounds. Stop both workers instead and all seven checks remain. They take four more rounds. With the same conversation the team can finish in four, five or six rounds.

For now we suppose that asking, passing on the reply and giving out work take no time. Either worker can act as lead. There is no third worker. We assume that the answer comes at the same time however the work is divided.

Let $a$ checks be ready and $b$ require the reply. Let $w$ be the number of workers and $d$ the number of rounds before the reply. All four numbers are whole numbers. We need at least one worker and one check that requires the reply. One worker free for one round supplies one place for a check. To finish by the end of round $t$, where $t\geq d$, we need

$$a+b\leq wt,\qquad b\leq w(t-d).$$

All the checks must fit. Those which require the reply must fit in the rounds left when it comes.

These two conditions suffice.[^hall] Put as many ready checks as possible before the answer. If they all fit, the second condition provides for the rest. If any are left, every earlier place has been used. The first condition then provides for the rest. Hence the earliest finish is

$$T=\max\left\{\left\lceil\frac{a+b}{w}\right\rceil,\ d+\left\lceil\frac{b}{w}\right\rceil\right\}.$$

Count once as though the reply were already here. Count again as though we had to wait for it and then do only the work that depends on it. Round each division up to a whole number of rounds.

*The later of the two finishes is the earliest the team can finish.*

Do we need a lead to calculate this time and assign the checks? Either worker can simply take a ready check when free. This fills just as many early places as a lead could fill. The workers need never know in advance when the answer will come. A lead assigning the same work without delay would finish just as soon. The two teams with which we began could have been named in either order.

## § 6. What an idle round costs

Take one worker away for the second round. The other finishes the manual. The two still finish the release in four rounds. Now take the same worker away for the fourth round instead. We still have seven places for seven checks. Yet we finish in five rounds. Only three places remain after the reply, and we need four. Figure 1 shows the two runs.

We can use this example to put a price on carrying a reply from one worker to another. Suppose it costs one worker a round. The idle round before the reply would have paid for asking the question. It cannot pay for delivering the answer.

At the earliest finish $T$, let

$$s=wT-a-b,\qquad p=w(T-d)-b.$$

The first number tells how many places we can spare in all. The second tells how many places after the answer are left over from the work that depends on it. Some of them may still be needed for earlier work. In our example $s=1$ and $p=0$.

Take away $u$ of the places before the answer and $v$ of those after it. By the argument of § 5 we keep the finish exactly when

$$u+v\leq s,\qquad v\leq p.$$

If we miss it, each further round supplies $w$ places, all after the reply. Assuming no further losses, the number of extra rounds is

$$\left\lceil\frac{\max\{0,\ u+v-s,\ v-p\}}{w}\right\rceil.$$

We take the greater shortage because a place supplied after the reply makes good both shortages at once.[^loss]

## § 7. When holding a worker makes no difference

Keeping one worker with an unanswered question costs $d$ early places. It leaves the finish unchanged precisely when $d\leq s$.[^early] This explains a difficulty in testing the arrangement.

Give two workers five ready checks and five that need a reply. Let it come after four rounds. The earliest finish is seven. Keep one worker idle for the first four rounds. When the reply comes, one ready check is left over. It fits beside the five others in the six remaining places. We have lost four rounds of one worker's time and have observed no delay.

Add one ready check. With both workers free the finish is still seven. With one held back there are now seven checks for the last six places. The finish moves to eight. A single additional check has made the cost of waiting visible.

We varied the sizes of both sets of checks, the time of the reply and the size of the team.[^cases] Taking ready work attained the earliest finish in all 2,200 cases. Reserving one worker attained it in 1,573. Waiting with the whole team attained it in 852. With one worker the last two rules coincide. With eight workers, holding one delayed only three of the 550 finishes. There were never more than ten checks ready at the outset.

After seeing the ties we tried every possible pair of early and late losses for each case. Of 254,866 pairs counted across the cases, 171,799 made the original finish impossible. Counting only the total time available would have accepted 82,088 of those missed deadlines. The two conditions together agreed with a separate search for an assignment in every case.

## § 8. How many questions the person must answer

Suppose four tests require four independent choices. The lead puts them in one message. The person has been interrupted once and still has four decisions to make.

Let $q$ distinct questions be open at the start of a round. Let $r$ new ones arise and $h$ be settled. If none are withdrawn, $q+r-h$ remain. More workers can bring more questions in a round without helping the person settle a single one.[^congestion]

One may therefore stop admitting new work when a certain number of questions is reached. Work already admitted may bring further questions. The number of open questions can therefore exceed the limit at which new work stops.

Suppose each of four workers brings two new decisions an hour and the person settles five. The list grows by three an hour while these rates persist. If the eight requests concern only four decisions the person can keep up. Count them after matching the facts. As the list grows, admit fewer tasks likely to need a reply. A free worker can still finish a check that needs none, unless the person has asked for a pause.

We tested a queue in which a worker and a question are counted separately. A worker left a question and took another task. When twelve workers tried to take the last task, just one obtained it.[^queue] The program kept two recommendations on one question and separated questions whose facts differed. The tests supplied the facts and the source of the reply. We did not test whether agents would supply the right facts.

## § 9. What a second agent can add

There is another reason to employ two agents. We might give them the same fault to find. In *What Agents Pass On* we asked what further attempts add to the first.[^attempts] If each attempt succeeds independently with probability $\pi$ and we can recognise a success, the chance of at least one success in $N$ attempts is $1-(1-\pi)^N$. If both agents make the very same mistake for the very same reason, the second attempt may add nothing.

Here we gave the workers different checks. A second report on the spelling would leave the links unchecked. Even an unlimited number of reports on Linux would leave the developer free to choose Windows.

Kim and others measured performance across 260 configurations. Compared with one agent, a centralized team gained 80.8 per cent on a financial task. A team of independent agents lost 70 per cent on sequential planning. On the latter task all four team arrangements lost ground.[^benchmarks] We assume each check gives a correct result.

## § 10. How much of a plan to make in advance

Suppose we are to issue a manual in a second language. An editor can mark doubtful passages while a second agent checks the figures. The typesetter needs the translation. The proofreader needs the typeset pages. If we are told only that the team has four tasks, we can tell neither how many workers to engage nor when we shall need the editor.

Draw an arrow from each piece of work to every piece that requires its result. If three checks can begin together and a fourth inspects their combined result, the fourth must wait even when a fourth worker is free. If the three write to the same page, we must first settle who may change it. The drawing of arrows is already a claim about the work.[^plan]

For a procedure we have performed often we may write down the order beforehand. For a new problem the workers may discover the next step only by finishing the last. Suppose inspection reveals that the original picture contains English lettering. A new question has arisen. Who will supply a translation of the picture? We must revise the plan and examine again which answers still apply.

A lead can do this with the editor. The agent checking the figures can continue with a different page. The same team can thus work in a prescribed order, work side by side or stop to consult a person. The circumstances can change in the middle of the job.[^person]

## § 11. The question that disappears

Let the lead have two questions ready. Shall we translate the manual? Which typeface shall we use for the translation? Suppose the editor declines the translation. We have an answer to the first question. We shall never need an answer to the second.

Insert another operation between the two. The translator is to prepare a draft. Only after the draft has been accepted will a typesetter need to choose a face. Striking the translator from the list and keeping the question for the typesetter gives the editor work which no answer can advance.

Here is a rule for a plan in which every prerequisite is indispensable. Mark each task that has been refused. In the order of the plan mark any task with a marked prerequisite. A mark reaches a task precisely when we can trace a chain of requirements from a refusal to that task. Every new mark extends such a chain by one step. Conversely, following any such chain marks its successive tasks.

*Keep a question if at least one of the tasks that needs its answer survives.*

The last qualification matters. If the original manual and its translation must use the same face, the typesetter may still need an answer for the original. The lead should now explain the choice in terms of the original alone. If that changes the facts on which the choice rests, it is a new question.

With every arrangement of up to four tasks in a given order and four possible states of each decision we obtained 16,932 cases. Listing all the unanswered questions gave 16,785 occurrences. Following the refusals removed 3,207. In 1,044 cases the last question disappeared and an independent check was ready. A rule which stops taking work at one open question would now let a worker take that check.[^follow]

This is one way in which the person can say less and the team can do more. Nobody has guessed what the editor would have answered. An answer has ceased to be necessary.

## § 12. When to add a worker

Consider two teams with ten unfinished checks apiece. In one team the ten checks concern different pages. In the other, nine of the ten require a correction to the first. Give each a second worker. The second team can make no use of that worker until it obtains the correction.

Before engaging another worker we must know which work can be done now, what the worker needs to do it, what the work will cost and who will check the result. A worker may have to be given a separate copy of the manual. Bringing the two copies together and deciding between incompatible corrections cost time too.

If a thousand agents each send one finding to one reader, that reader must check a thousand findings. What can ten reviewers pass on? Count the extra *checked work* at equal cost and time.[^scale]

## § 13. The last unit

Give two workers enough credit for one more check. Each has a check ready. They cannot communicate. If each may spend the last unit when its own check is the only one ready, what prevents them both from spending it?

Each sees exactly what it would see if the other had no work. To guarantee the limit, one must already have the right to spend the unit, or they must find out who may have it. We need only settle that claim. We need not bring the developer back.

Suppose the workers have different apparatus. A check that needs one cannot be made on the other. There are $x$ checks for the first and $y$ for the second. Each check costs one unit. Give them $p$ and $q$ units respectively. Let $B=p+q$. Until they communicate the number of checks they can take is

$$L=\min(x,p)+\min(y,q).$$

A lead with the whole account can grant $C=\min(x+y,B)$ checks. Workers taking units from one account, one indivisible claim at a time, obtain exactly $C$ too. Either all the requests have been met or all the units have been taken. These alternatives exhaust the possibilities.[^escrow]

Let the two allowances be three and three. If each has three checks they lose nothing by working separately. Give the first worker all six checks. Three now go undone, though the same apparatus and the same total allowance are available to the team.

If both workers exhaust their allowances or neither needs more, there is no loss. Otherwise, at most the other worker’s unused allowance can be missed. We can lose all of that allowance by putting all $B$ checks on the other side. The greatest possible loss is therefore $\max(p,q)$. Moving a unit from the larger share to the smaller improves this worst case until the shares differ by at most one.

*Independent claims require separate rights or agreement about a common right.*

We tried 8,280 divisions of demand and credit. With fixed allowances 4,732 fell short of the common account. Let each return its unused units before either takes another. This one exchange restored the full count every time. How soon the exchange can be made is a further question.

## § 14. The same number of checks

A final difficulty appears if the first worker has the manual and the second has a test that can settle whether the release should go ahead. With one unit left, either worker can use it. Each order of arrival gives one check. The checks may be worth very different amounts.

In the preceding calculation we let the first worker claim as many units as possible and then let the second claim what remained. We reversed the order. In 3,731 cases the number agreed and the checks differed. Each case includes the initial division even when the common account makes it immaterial.

If a test must be made before the developer can decide, reserve its cost first. If it would be wrong for one worker to take the last unit, it was wrong to offer that unit to both. The number of workers alone tells us nothing about the importance of the check displaced.

## § 15. One team through a change of plan

At first the developer wants to inspect each proposed change. The lead shows one proposal and waits. The developer then permits all the checks of the manual. The lead records that decision once. The workers can take different pages. The tests of the program still wait for a choice of system.

A worker now finds that two corrections affect the same figure. Withdraw those pages from the common list. Compare the two corrections on the same original. If one contradicts the other and neither can be ruled out by a check, the lead has a question to settle. Work on an unrelated page can continue. The two workers have gone from working separately to working together without changing whom the developer addresses.

Suppose instead the developer says “Stop.” No further check may start. Work in progress must be accounted for. A worker that can no longer hear the instruction cannot also promise to obey it immediately. Separate allowances limit what it can spend. They cannot tell it that the person has changed their mind.

We can now describe one way of organizing the team. The person fixes the purpose, the limits and the decisions that must come back. One lead keeps the conversation, preserves refusals and returns the checked result. Workers choose among the tasks that remain admissible. A written workflow fixes the order where it is known. A swarm describes how workers share the ready steps. Conversation settles what cannot yet be written down. All three can be in use at once. A change of plan alters the set of ready steps. The person still has one team to manage.

*Leave a choice to a worker when every choice offered to it respects the agreement with the person.*

The rule contains a test for the lead too. It must be possible to name the check, charge, conflict or human decision that would make an offered choice wrong. If the lead cannot establish that the choice is admissible, it must withhold it or obtain the missing fact. An unknown cost is one such fact.

## § 16. What governs the swarm

Suppose the developer asks for one change in the program. An install on Linux must now leave a customer’s settings intact. The developer allows tests on copies. No worker may change the customer’s installation.

One worker writes a test, a second alters the installer and a third tries the change on a fresh copy. Let the second and third exchange places. The agreement with the developer still holds. Now let the third exchange the copy for the original. The program, the test and the worker can all be the same. The agreement has been broken.

We shall call a team a *governed coding swarm* when its members can choose work for themselves within a decision that the team can enforce and for which it can give an account.

Who may decide which installation to touch, for what purpose and until when? This is a question of *governance*. What must reach each worker, in which order and with which exceptions? This is a question of *configuration*. Where can the proposed change be held until we know that the target is a copy? This is a question of *enforcement*.[^three]

The questions occur together. A worker may receive an old instruction. A current instruction may be ignored. A check may read the name of a file called “copy” without knowing which installation will be altered. In all three cases the lead might repeat the developer’s instruction correctly.

Suppose a worker cannot tell the two installations apart. We can still let it choose the next test to prepare. We must withhold the act for which the distinction matters. If the only available check takes place after installation, it can help us discover the mistake. It cannot prevent it.

Suppose the worker checking the copy objects that the original was used. A second objects that the preference was lost. We need no ruling about which worker spoke first. Either objection suffices to hold the result. Even if both withdraw their objections, the two workers together cannot give themselves leave to alter the original. The supplement gives the rule and tests a late reply.[^objection]

Thus a single decision can govern many acts without anyone having to direct each of them. The worker needs enough knowledge to choose among permitted alternatives. The point that can prevent the change needs enough knowledge to distinguish the permitted act from the forbidden one. These may be different places.

## § 17. Four readers and a missing fact

The developer now asks what became of the settings. Four agents read the same report and agree that the installation succeeded. What have we learnt?

In an earlier experiment a model made 54 mistakes in 694 choices about the tools and conventions of software projects. Four readers were shown its mistaken answers and 108 right answers. On 46 of the mistakes at least two readers accepted the answer. On 23 all four accepted it.[^line]

We gave one reader the relevant line about the project. It rejected 53 mistakes and none of the 108 right answers. We knew the answers when we selected the lines. The experiment tells us what the reader could do with a missing fact supplied. It leaves open the difficulty of finding that fact in a new project.

There is a similar difficulty with a test. Suppose we undo the requested change. If the old installer passed every old test, the new submission can pass them all. In another experiment a check of compatibility accepted all 48 such reversions. A receiver that also required the new behaviour refused all 48. Both admitted all 48 prepared solutions.[^change]

Return to the copy of the installation. First set a preference to a value the installer would never choose by default. Record it. Run the old installer on one copy and the proposed installer on another. Have the reader compare the value left in each with the one recorded. If the two keep the value, we have yet to reproduce the fault. If only the second keeps it, we have evidence for this case.

A second reader may choose another preference, an older installation or a case in which the settings are incomplete. Before counting the readers, ask which mistake each could discover that the others would miss.

The lead can now tell the developer which installation was touched, which fault was seen, what changed and what remains to be tried. A single report can preserve the disagreement between two experiments.

## § 18. Forty-four workers and no answer

We have supposed that a free worker with a ready check makes that check. Here is an occasion on which it did not.

We keep a list of work that was never finished. It holds old changes to programs, functions without a test and pages nobody has read. Almost every piece can be settled without the others. None has to wait for a person. Three times on 2 January we let agents work through such a list.[^runs]

The second time twelve agents began, on a machine they shared with others. In four minutes they brought back forty-one answers. Then forty-four agents got a machine of their own for the remaining 347 pieces. Some seventy seconds later the machine was gone. Of the 347 pieces 303 had not been begun. There was not one answer to the others.

By § 5 this could not happen. At every moment there was a ready piece for every free worker.

What had we left out? An agent does not answer its own questions. All of them ask one machine, on which the model runs. We rent it, and it is given back when nobody has asked it anything for a short while. A machine that stands idle costs as much as one that works.

Now follow the forty-four. Each had its first question ready. All had asked within 3.3 seconds. A machine of this kind reads the questions that are waiting before it goes on writing answers.[^engine] It read for almost a minute. Then it wrote forty-four answers side by side. They were short, for an agent begins by asking to see a file. All of them ended within three seconds.

The turn was now with our own server, on which the agents run. It had to open the files, run the commands and check that each was allowed. It did this for all forty-four at once, and for twelve and a half seconds not one of them had a further question. The machine had been given back long before.

Each agent had asked as soon as it could. We should want no more of a worker.

*Workers who never get in each other’s way can still fail together through what they share.*

## § 19. How long the silence lasts

Let $N$ answers arrive at the same moment. Let an agent need $c$ seconds of a processor before it can ask again. Let the server have $k$ processors and share them equally.

After $t$ seconds the processors have done at most $kt$ seconds of work, and each agent has had an equal part of it. Nobody can ask before that part comes to $c$. So the silence lasts at least

$$t=\frac{Nc}{k}.$$

In the run just described a question cost the server some 3.4 seconds of a processor on average. Had each of the forty-four needed just that, the 16 processors would have been silent for at least 9.3 seconds. We saw 12.5.[^silence]

*The more workers are in step, the longer nobody asks.*

If the machine waits for $g$ seconds, we lose it whenever $kg<Nc$. The formula leaves four things to change. We can employ fewer agents, give the server more processors, give it less to do for each question, or let the machine wait longer. A fifth is hidden in the first sentence. We can see to it that the answers do not arrive together.

## § 20. A door

Let an agent that begins a piece stand at a door with its first question ready. While fewer than eight questions are under way, whoever waits may ask. Otherwise a newcomer may ask as long as fewer than two newcomers are without an answer.

Nobody is told which piece to take. The door knows only how many questions are under way, how many of them are a newcomer’s first and how many agents wait. It keeps one account of one thing that all of them use. So did the account from which the last unit was taken in § 13.

Two things follow from the rule. After every look at least eight questions are under way, or nobody is left at the door. And once there are eight, no newcomer is let in while two of them are without an answer.[^door]

We tried both beginnings in made-up runs, with round numbers that belong to no machine. Fifty times forty-four agents began together. The machine was lost every time, before a single piece was finished. We made up four others. Two that write quickly were lost every time as well. Two that write slowly were lost in seventeen and in thirteen of the fifty runs, for there the answers end further apart. With the door none of the five was lost once. Nor did the work take longer.[^made]

Now let the door look only every two seconds. Three of the five were lost after all, one of them in half of its runs. We had proved what holds after a look. Between two looks we had proved nothing.

We had the door when the agents went to work for the third time. The machine, too, had meanwhile been told to wait much longer. It stayed for forty-five minutes, until the time we had set for it. Of the pieces begun on it 225 were answered. But it was the longer patience that kept it. Twice in the first ninety seconds it had no question at all, once for 3.6 seconds and once for 1.7. By the rule of the second run it would have been given back again.[^quiet]

The first time twelve agents stood at the door. The door was a program on the same server as the agents. As a rule it looked five times a second. Now the others had commands to run, and it looked almost a second after the machine had fallen silent. The first question that it let in needed almost three seconds more to reach the machine. We do not know why. A door that had looked in time would probably have come too late as well. Our proof counts a question from the moment it leaves the agent, and the machine counts it when it arrives.

The second time nobody stood at the door any more. All forty-four were in, and each was at work on an answer. About that case the rule says nothing.

*A question on its way does not yet keep the machine.*

In § 16 we asked where a change can be held until we know enough about it. The point that prevents a loss must also be able to act at the moment the loss threatens.

## § 21. In step

They had begun one after another. They fell into step all the same.[^routers] Ninety-two seconds after the machine was ready all forty-four questions were under way. Ten seconds later two were. At 118 seconds there were forty-one, at 130 five and at 144 forty-three.

Suppose the whole team goes to and fro between the machine and the server. Let a question take the machine $s$ seconds. The machine works for $Ns$ seconds while the server has nothing to do. Then the server works for $Nc/k$ seconds and the machine has nothing to do. So the machine is busy for at most the share

$$\frac{Ns}{Ns+Nc/k}=\frac{s}{s+c/k}.$$

The number of agents has dropped out. Twice as many agents in step make every pause twice as long and every burst of work too.[^step]

*A team in step cannot fill the machine by growing.*

During the third run, before we had counted any of its work, we wrote down that the machine would be full to this share, within ten points, for as long as the waves lasted. They lasted until 220 seconds after the start. For these seconds the formula gives 58 per cent, and the machine was 66 per cent full. The test was passed. But the formula gives the most that a team in step can reach. So not all of our agents were in step, or a question cost the server less in those minutes than on average.

## § 22. Which of the two should wait

Go back to the first run. Up to forty-eight agents had a machine for almost twenty-eight minutes. How full was it?

We can add up the time the machine would need for each part of its work if it did nothing else. It reads new text, it reads text it has read before, and it writes. Divide the sum by the time that passed. We tried this ruler on a machine that was certainly busy, with sixty-four agents asking at once. It showed 106 in 100. One of the three speeds had been measured with other settings than the run had. With the right one it showed 101. By this ruler the machine had been 87 per cent full. We had first reported 92.[^ruler]

Why was it not full? In that run an agent worked on average for four seconds between an answer and its next question. A question kept the machine for less than half a second. So fewer than nine agents could not have filled it, however quickly it answered.[^few] We had five times as many. In the two minutes with the fewest questions under way, some twenty-nine, the machine was 79 per cent full. In the two with the most, some forty-five, it was 91 per cent full.

For the third run we had written down beforehand that the machine would be at least 90 per cent full in the middle of the run. It was 81.5. A question now cost our server less work than in the first run, and yet an agent needed six seconds before it asked again. The server’s processors were busy for nine tenths of the time, and more than two fifths of that was other work. Some twenty-five questions were under way on average, and in the first run more than thirty-six. In the two minutes with the fewest, some fifteen, the machine was 67 per cent full. In the two with the most, some thirty-two, it was 92.

In the first run an agent waited nineteen seconds for an answer. It was idle for more than four fifths of its time.

In § 6 we put a price on the idle round of a worker. Here the price is on the other side. An agent that waits costs next to nothing. The machine costs the same whether it works or stands idle.

*A machine is full only while somebody waits for it.*

Before we add a worker we must know which of the two is scarce. While a person considers an answer we may lose the workers’ time. While many agents share a machine we may lose the machine’s.

## § 23. What an answer cost

The first run brought back answers to 358 of 373 pieces. The agents had asked 4,209 questions. For each answer a machine had worked 5.5 seconds. For each answer begun on the rented machine we had paid for 7.3, since a quarter of the time had passed before it could take its first question. Our own server had given 47 seconds of a processor for each answer. In a rehearsal nine tenths of that work had been our own checks of what an agent may do.[^cost]

Seven eighths of the text that passed through the machines had been read before. Reading it again costs them least. Whoever had counted the text would have counted the wrong thing.[^pitfalls]

The machine of the second run was paid for more than ten minutes and gave no answer. Charge it to the answers of the first and each of them has cost 9.3 seconds and not 7.3. A price for an answer must include the runs that gave none.

On the same kind of machine and with the same model an answer of the third run cost twice as much. We had paid for 14.4 seconds for each of the 225 answers begun there. The pieces took more work, the machine was less full, and its end cut off twenty-one pieces.

*The price of an answer belongs to the work as much as to the machine.*

## § 24. What came back

An answer that has come back may be wrong. No person has read a sample of ours.

An agent that had helped to build the list drew twelve at random from those that said an old change was no longer needed. It agreed with all twelve. If it judged rightly, some 78 in 100 such answers or more are right.[^twelve] In the third run each of fifty-two answers of this kind went to a second agent. It was told to look only for what we should lose. In four cases it objected. If it was right each time, one in thirteen was wrong.

The first of these judges also read ten answers that named the study on which a file rests. The words quoted were in the study every time. In only five was it the study on which the file rests.

*A quotation can be exact and prove nothing.*

We know what an answer cost. What a right answer cost we shall not know until somebody has read them.

Of 134 old changes two were taken over and 73 were judged to be no longer needed. Fifty-nine were left for somebody to decide. The same agent put them under nine headings. Under one of these, eleven of fifteen changes contained the same earlier work. One answer will settle all eleven. This is the exchange of § 2, met in our own files. We have yet to measure what time it saves.

## § 25. Where the argument ends

We supplied the list of checks that could start straight away. An agent that guessed this list could do unauthorised work, however fast it finished.

A check may take longer than another. An early finding may bring the answer sooner. The person may change the work in answering. A program may accept a wrong result.[^checks] In each case we must examine a premise of the calculation before applying it.

We put the time for distributing work equal to zero. If both arrangements leave the same places free and fill them with ready work, § 5 predicts a tie.

Sections 18 to 24 rest on three runs on one day, with one model, one kind of machine and one server. The agents in them worked alone. They tell us nothing about whether a lead or a common list is better. The third run differed from the second in two things at once, the door and the patience of the machine. The door spread the beginning. With the door alone we should have lost the machine within a minute.

We publish the program that measures a run and one that makes up runs to try it on. Our own records and the speeds of the machine stay with us. A reader can check our method and cannot check our numbers.

## § 26. How the distinction could be tested

Repeat the two absences of § 6. Keep a record of when each check became permissible, when it started and when it passed. If all four tests were begun after the reply and finished in the three places left by the later absence, our description of a check would be false. If the first team took five rounds, look for a ready check left waiting while a worker was free.

Test the typesetter’s question twice. In one trial only the translation uses the typeface. In the other the original uses it too. A team that keeps the question in both trials wastes a decision in the first. One that drops it in both loses a decision in the second.

For the person another record is needed. Mark each question with the decision that required it. If five different decisions were indispensable and the workers asked exactly once for each, no rearrangement of the conversation could halve that number. A proposed comparison with models would count decisions, repeated questions and interruptions separately.[^interaction]

Give both teams the same checks, replies, priorities and limits. Let the lead assign work in one and let workers take it in the other. A lost refusal or an excess charge refutes the claim that both kept the agreement. A delay in taking a ready check measures a cost our calculation neglects.[^future]

Give the door a processor of its own and bring every question to the machine at once. If the machine still falls silent while somebody stands at the door, we gave the wrong reason in § 20. Double the processors of the server while the agents are in step. The share of § 21 must then rise from $s/(s+c/k)$ to $s/(s+c/2k)$. If it stays where it was, the machine was not waiting for the server. Draw twenty answers at random and let a person read them before anybody counts answers again.

Return to the person who answered “Linux.” To claim we saved the developer a question, we must show which question an earlier answer settled. To claim we saved the team a round, we must show which check would otherwise have delayed the finish. To claim that an answer was cheap, we must first show that it was right.

[^composition]: S. Panuilov, *A Query Is All You Need*, version 1.1.0, § 8. Knowing the order in which the steps were taken tells us nothing of how long each one took.
[^guard]: S. Panuilov, *When Words Become Injectable Infrastructure*, version 1.0.0-rc.3, § 5. A guard must be able to see the distinction it is asked to enforce.
[^scope]: S. Panuilov, *When Decisions Become Spacetime*, version 1.0.0-rc.2, §§ 5–6, on the acts and conditions a decision covers. Silence gives no permission.
[^hall]: The two sets of available places are nested. See P. Hall, [On Representatives of Subsets](https://doi.org/10.1112/jlms/s1-10.37.26), *Journal of the London Mathematical Society* 10 (1935), 26–30. The elementary argument here is sufficient. It is checked in *001-who-decides/Capacity.lean*, theorems deadline and ticks.
[^cases]: Multi-Agent Systems, studies 001 and 002, 1 January 2027. Table 1 reports the same inputs under each rule. The counts depend on the chosen inputs.
[^congestion]: On scarce human review see Z. Wang and S. T. Rachev, [Operating Imperfect AI](https://arxiv.org/abs/2601.22295v1).
[^attempts]: S. Panuilov, *What Agents Pass On*, study 033, draft 0.1.0, §§ 4–6. At $\pi=1/10$, the chance of at least one success in thirty independent attempts is 95.76 per cent.
[^benchmarks]: Y. Kim and others, [Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296v3), version 3, pp. 12–13. The percentages are relative changes in performance on separate benchmarks.
[^plan]: G. Yu, [AdaptOrch](https://arxiv.org/abs/2602.16873), Algorithm 1, chooses how agents work together from properties of the graph. A graph alone leaves the person’s outstanding decisions unspecified.
[^person]: H. Mozannar and others, [Magentic-UI](https://arxiv.org/abs/2507.22358), examine ways for a person to plan and work with agents.
[^follow]: Study 003, Table 2. The plan is fixed while the marks are made. An optional dependency or an alternative route invalidates the argument. Silence leaves a question open. The rule is checked in *003-questions-after-refusal/Questions.lean*, theorems correct, question and shared.
[^scale]: S. Panuilov, *What Agents Pass On*, §§ 8–14, on total starts and simultaneous work.
[^checks]: M. Cemri and others discuss failures of verification in [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657v3), 2025.
[^future]: The supplement gives the proposed comparison and its rejection criteria. The proposed trial of team arrangements has yet to run. Claude (Anthropic) assisted with the December manuscript. Codex (OpenAI) assisted with the revisions, calculations and checks up to draft 0.5.0. Claude assisted with §§ 18 to 24 and study 005. The agents of its three runs used an open model.
[^terms]: Y. Kim and others, [Towards a Science of Scaling Agent Systems](https://arxiv.org/pdf/2512.08296v3), pp. 7 and 10, classify communication between agents. Their hybrid allows a lead and exchanges between peers. Our distinction concerns who may make a claim. The same pattern of messages can serve different rules.
[^systems]: A. Fourney and others, [Magentic-One](https://arxiv.org/abs/2411.04468), describe a lead directing specialists. Y. Yang and others, [AgentNet](https://arxiv.org/abs/2504.00587), describe routing by the agents themselves.
[^ask]: H. Wang, S. Liu and Z. Wang, [When Should AI Agents Ask?](https://arxiv.org/abs/2610.41129), study when to consult a person. That workers who agree who asks need one answer where others need two is checked in *004-one-decision-many-workers/Division.lean*, theorem repeated.
[^escrow]: Dividing rights to maintain a numerical limit has a history in databases. See V. Balegas and others, [Extending Eventually Consistent Cloud Databases for Enforcing Numeric Invariants](https://arxiv.org/abs/1503.09052). Our calculation treats only one interval and two workers. The common account, the greatest loss, the even split and the exchange are checked in *004-one-decision-many-workers/Division.lean*, theorems exact, reverse, shortfall, sharp, balance and reconcile. That two full copies of one unit overspend it is theorem lastUnit.
[^interaction]: Y. Wu and others, [HAS-Bench](https://arxiv.org/abs/2607.04329), vary the extent of human participation and examine how the work proceeds as well as its outcome.

[^attention]: X. Zhang and others, [Ask Less, Ask Better](https://arxiv.org/abs/2610.24411), compare conversations with equal numbers of questions. Their estimate of attention also takes account of the effort a question demands.

[^three]: GAL Research, Governance G001, Agent Configuration 003, 009 and 014, Enforcement E002, E004 and E007. The supplement traces one change through all three inquiries.
[^line]: GAL Research, Agent Configuration 028, 23 December 2026, using the choices of 022 and 023. The supplement reports the cost of requiring unanimity.
[^change]: GAL Research, Enforcement E008, 14 December 2026. The reversions and solutions were constructed. The proposals by agents are considered separately in the supplement.
[^loss]: Checked in *002-one-conversation/Reservation.lean*, theorems onTime, slots, ceiling and delay. The two absences of our example are theorem sameCount.
[^early]: *002-one-conversation/Reservation.lean*, theorem early.
[^queue]: The model of the queue is in *formal/Team.lean*. Theorem independent frees the worker that asks. Theorems unique and exclusive give a task to one worker. They assume that taking and marking are one act.
[^objection]: *decision/Agreement.lean*, theorems objection, noUpgrade, stale and incomplete.
[^runs]: Study 005, 2 January 2027. Some pieces came onto the list only during a run. They were second looks at another agent’s answer, new tries and steps that followed from an earlier piece. The supplement gives the counts of all three runs, the programs and what each number leaves out.
[^engine]: Many engines prefer reading to writing. A. Agrawal and others, [Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve](https://arxiv.org/abs/2403.02310), describe how answers wait meanwhile, and a remedy. We infer the order from our record. By the speeds of this machine all the reading takes 49.6 seconds and all the writing 2.5. The answers ended 57 to 60 seconds after the first question.
[^silence]: *005-many-agents-one-gpu/Silence.lean*, theorems silence, givenBack and moreAgents. The 3.4 seconds are the processor time that the system counted for the whole run, divided by its questions. The silence ends with the agent that needs least, so an average gives no strict bound. Y. Sehgal and others, [Diluted, Not Removed](https://arxiv.org/abs/2612.33685), find that the processor time of an agent doubles when its server is full.
[^door]: *005-many-agents-one-gpu/Silence.lean*, theorems underWay, neverSilent and notTogether. The program of the made-up runs agrees with them in 1,596 cases. The door of the third run also kept the last newcomers back and let in whoever had waited for two minutes. The protocol gives its whole rule.
[^quiet]: By the machine’s own log, with exact times. Our record of the questions keeps their ends only to the whole second. The times of the door and of the machine come from the clocks of two servers.
[^made]: Table 7 and *results.csv* in study 005. All the work together took between 7 per cent less and 1 per cent more time with the door than with a joint beginning on a machine that waits for ever.
[^routers]: S. Floyd and V. Jacobson, [The Synchronization of Periodic Routing Messages](https://ee.lbl.gov/papers/sync_94.pdf), *IEEE/ACM Transactions on Networking* 2 (1994), 122–136, describe routers that come to speak together although nobody asked them to.
[^step]: *005-many-agents-one-gpu/Silence.lean*, theorem inStep.
[^ruler]: The program is *measure.py* in study 005. The three speeds are not published.
[^few]: *005-many-agents-one-gpu/Silence.lean*, theorem tooFew, even with an answer that takes no time. Such relations are old. See P. J. Denning and J. P. Buzen, [The Operational Analysis of Queueing Network Models](https://doi.org/10.1145/356733.356735), *ACM Computing Surveys* 10 (1978), 225–261.
[^cost]: Table 5. The machine’s seconds count all questions of the run, those of the pieces without an answer as well.
[^pitfalls]: M. Reischl and A. Feurer, [Six Pitfalls in Measuring the Cost of Coding Agents](https://arxiv.org/abs/2612.15434), December 2026. They also warn that a cost without quality misleads.
[^twelve]: With certainty of 95 per cent, for answers of this kind. The exact bound is the function at_least in *measure.py*. The agent is Claude, and it had built the program that made the list.
