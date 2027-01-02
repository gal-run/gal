# What do many agents need from one machine?

Local registration · 2 January 2027 · between our second and our third large run

We had seen two runs when we wrote this. Nothing said about them is a prediction. The expectations concern
the third run. They were written at 14:38 UTC and the run began at 14:50. Each later addition stands at the
end with its time. This page is the public form. Our own copy also holds the speeds of the machine, the names
of the programs and the passages we leave out here. Its SHA-256 after the last addition is
`3b13f03c1ac0e775469294775c1dec26c424ef93dc00e0599716900173f48419`. A reader cannot check that copy today.

## The runs

A program made a list of old work in our own company. Every piece could be settled without the others. Each
agent took the next piece, asked one open model until it had an answer, and took another. The model ran on one
GPU that we rented for the run. All agents worked on one server with 16 processors. The GPU was given back when
nobody had asked it anything for a set time.

## Words

- **Under way.** A question is under way from the moment it leaves the agent until its answer has ended. Our record
  keeps the end to the whole second.
- **GPU time of a question.** Its new, repeated and written tokens, each divided by the speed that the GPU reaches
  when it does only that. The three speeds were measured on this GPU.
- **Window.** From the first question after the GPU was ready until the last answer before it was given back.
- **Full.** The GPU time of all questions that begin and end in the window, divided by its length.
- **Middle.** The part of the window from the first answer until the last piece begins.

## What we expected of the third run

In the second run 44 agents had begun together. In the third each new agent waits at a door. As long as fewer than
eight questions are under way, whoever waits may ask. Otherwise a newcomer may ask while fewer than two newcomers are
without an answer and enough others still wait, or when it has waited two minutes.

| | We expect | It fails when |
|---|---|---|
| E1 | The GPU isn't given back by its rule while there are pieces that nobody has begun | it is given back that way |
| E2 | The first answers of the first 44 agents are spread over at least 30 seconds | less |
| E3 | The GPU is at least 90% full in the middle and at least 85% in the whole window | one of them is lower |
| E4 | An answered piece of the most frequent kind takes 2.7 to 6.0 seconds of GPU time on average | the average lies outside |
| E5 | Of the pieces that begin on the GPU and aren't cut off by its end, at least 90 in 100 come back with an answer in the form that was asked for | fewer |

E1 and E2 test our explanation of the second run. E3 to E5 ask whether the numbers of the first run hold for other
work. We expected nothing about how many answers are right, because nobody had read a sample of this kind of work.

## Added later

**14:51, before the GPU was ordered.** The run had begun with 348 pieces and not 347. Four words got an exact meaning. A first answer is
the end of the first question that an agent asks in the window. An answered piece counts for E4 if it began in the window.
Pieces that the end of the GPU cut off count on neither side of E5. Enough others means more than twelve in the first three minutes and more than five later.

**15:00, before the GPU was ready.** The speed for repeated tokens had been measured with other settings of the engine than
the runs had. E3 and E4 still count by the speeds that were registered. We report both by the corrected speed too.

**15:05, during the run, before any token was counted.** The agents had begun one after another and had fallen into step all the same.
We had seen only how many questions were under way in the first 149 seconds.

| | We expect | It fails when |
|---|---|---|
| E6 | From the moment when all 44 agents have had a first answer, and as long as fewer than nine questions are under way at least once in every 40 seconds, the GPU is full to the share s / (s + c / k) | the difference is ten points or more |

Here s is the GPU time of a question in that stretch, c the seconds of a processor that the whole run used for each question, and k = 16.

**15:20, during the run.** E1 speaks of the rule that gave the GPU back after a short silence in the second run. Four minutes
before we wrote E1 that rule had been changed. The GPU of the third run waited much longer. We had not known it.
So E1 cannot be tested in its own words. Twice in the first 80 seconds no question had been under way for something between
zero and two seconds. The first time twelve agents stood at the door, which had not looked for two seconds. The second time all 44 were
in and a door could not help. In no case do we say that the door alone kept the GPU. If the GPU's own log shows a second or more
without a question while pieces waited, we report E1 as not met in substance. If there is no such log, it stays undecided.

The [results](expectations.csv) were written after the run. The GPU's own log did exist. It shows 3.6 and 1.7 seconds.

## The made-up runs

The simulation holds only what the explanation needs. Its numbers are round and belong to no machine. Three beginnings
get the same work. The agents begin together, or at a door that looks at every event, or at a door that looks every two seconds.

We had seen the first two runs when we wrote it, so it predicts nothing about them. We changed it four times.

1. The first version had no silence, because it gave the first answers of a piece the same length as all others.
2. The second had long answers more often than our agents give them early in a piece.
3. The door that looks seldom was added when we saw the third run.
4. Until then there was one made-up machine. With 44 agents the joint beginning lost 50 of 50 runs on it, the door none and the slow
   door 19. We then tried ten other sets of speeds. The joint beginning lost between 13 and 50, the slow door between none and 29, and the
   door none with any of them. The table now has five machines, one plain and four that differ from it by factors of two.

The simulation shows that the explanation suffices. It cannot show that nothing else was at work.

## What this study cannot decide

The agents worked alone. Nothing here compares a team under a lead with a team that shares a list. No person read the
answers. There are three runs on one day, with one model, one kind of GPU and one server.
