# 005 · Many agents, one GPU

[Protocol](PROTOCOL.md) · [Specification](Silence.lean) · [Measure a run](measure.py) · [Make up runs](simulate.py) · [Made-up results](results.csv) · [Counts of our runs](runs.json) · [Expectations](expectations.csv)

Many agents can work without ever getting in each other's way and still ask one GPU, all
at the same moment. Their answers then come together, their commands run together, and for
a while nobody asks anything. A GPU that is given back after a short silence is lost. This
study asks how long the silence lasts, whether a door at the beginning prevents it, and how
full the GPU can be. It compares three real runs of 2 January 2027 with made-up ones.

## Reproduce the comparisons

Run `sh check.sh` here with Lean 4.36.0 and Python 3.12. It uses only the standard
libraries, needs no service and takes about 20 seconds.

| Result in the article | Checked statement | Comparison with the programs |
|---|---|---|
| § 19 | Silence.silence, givenBack, moreAgents | 54 cases of agents, processors and work. The simulated server falls silent for exactly the time that the proof gives. |
| § 20 | Silence.underWay, neverSilent, notTogether | The simulated door lets in the same number as the proved one in 1,596 cases. |
| § 21 | Silence.inStep | 12 cases. A simulated team in step fills the GPU to the share that the proof allows. |
| § 22 | Silence.tooFew, rounds | The relation between agents, pauses and answers. The programs only report the numbers that it takes. |
| Table 7 | none, because these are examples | Fifty made-up runs with fixed seeds for each of 30 rows. The check makes them again and compares every row. |
| Tables 5 to 7, Figure 4 | none, because these are measurements | The check makes them again from `runs.json`, `expectations.csv`, `results.csv` and `under-way.csv`. |

The check also breaks the programs in six ways. Each time a test has to fail, and for the
reason we expect. `silence`, `givenBack` and `moreAgents` use no axiom. The other proofs use
only propext and Quot.sound.

## Measure your own run

`measure.py FOLDER` reads three small files.

| File | What it holds |
|---|---|
| `run.json` | `window`, `rented`, `speeds`, `clock` and `first`. The speeds are tokens per second for new, repeated and written tokens, each measured alone on your GPU |
| `calls.csv` | one line for each answered question: piece, begin, end, tokens of the three kinds, and whether your GPU answered it |
| `pieces.csv` | one line for each piece of work: its kind, its state, begin and end |

To see the form, make up a run and measure it.

~~~sh
python3 -IB simulate.py /tmp/made-up --agents 44 --begin together
python3 -IB measure.py /tmp/made-up
~~~

`--begin door` gives the other beginning, and `--look 2` a door that looks every two seconds.

## Our own runs

[`runs.json`](runs.json) holds the counts and averages of Table 5 for our three runs, and
[`under-way.csv`](under-way.csv) how many questions were under way in each of the first 300 seconds. Our records name
our own work, and the speeds of the GPU belong to a service. Both stay with us. So you can
check the method here and cannot check our numbers.

## How far it goes

- There were three runs on one day, with one model, one kind of GPU and one server. The third
  differed from the second in two things at once: the door and the time for which the GPU waits.
  The door spread the beginning, and the longer wait kept the GPU. Its own log shows 3.6 and
  1.7 seconds without a question while pieces waited. With the door alone it would have been lost.
- The proved door is simpler than the one of the third run. That one also kept the last agents back
  and let in whoever had waited two minutes. The proof speaks of the moment after a look and
  says nothing about the time between two looks. It says nothing about agents that are already in.
- The proof and the simulation count a question from the moment it leaves the agent. The GPU has it
  only when it arrives. In the third run that took some 2.5 seconds, and we don't know why.
- The simulation holds only what our explanation needs, with round numbers that belong to no GPU.
  How often a machine is lost depends on them, which is why the table has five made-up machines.
  The simulation shows that the explanation suffices. It can't show that nothing else was at work.
- An answer counts when it has the form that was asked for. No person has read a sample.
- The agents worked alone. Nothing here compares a lead with a shared list.
