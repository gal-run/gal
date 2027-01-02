"""A run that never happened: agents, one GPU and one server, with only what is needed to see the silence.

  simulate.py FOLDER [--begin together|door] [--look 0] [--agents 44] [--pieces 200] [--patience 1] [--clock 0] [--seed 1]      writes what measure.py reads
  simulate.py --table                                                          three beginnings for 8 to 64 agents, and for 44 agents on four other machines

1. The GPU reads before it writes. Questions that wait are read one after the other, and meanwhile no answer grows.
2. All answers share the writing speed equally, and none grows faster than one alone.
3. After an answer the agent's commands need the server. Its processors are shared equally, and an agent uses one at most.
4. The machine is given back when nobody has asked for --patience seconds. Nobody counts before the first question.
5. An agent that begins a piece has its first question ready. Together: it asks at once. Door: opens() says how many may ask now. The door looks at
   every event, or only every --look seconds.
6. The first answers of a piece are short: the agent only asks to see files. Long answers become more frequent later.

All numbers are made up and round. They belong to no machine and no service. How often a machine is lost depends on them, so the table has five.
"""
import argparse
import csv
import json
import math
import random
import statistics
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

PLAIN = 20_000, 500_000, 3_000, 100                                    # tokens a second: read, read again, written by all, written for one
MACHINES = {"plain": PLAIN, "half as fast": (10_000, 250_000, 1_500, 50), "twice as fast": (40_000, 1_000_000, 6_000, 200),
            "reads faster, writes slower": (40_000, 1_000_000, 1_500, 50), "reads slower, writes faster": (10_000, 250_000, 6_000, 200)}
PROCESSORS = 16
FLOOR, NEWCOMERS = 8, 2


def opens(floor, newcomers, running, firsts, waiting):
    """How many of those who wait at the door may ask now. Silence.lean proves what it prevents."""
    if running < floor:
        return min(waiting, floor - running)
    return min(waiting, newcomers - firsts) if firsts < newcomers else 0


def made_up(pieces, seed):
    """Each piece is a list of calls: new, repeated and written tokens, and the seconds of a processor until the next question. An agent reads much at first
    and writes little. Most of its answers are short, a few are long, and the last one is the result."""
    dice, out = random.Random(seed), []
    for _ in range(pieces):
        known, calls, last = 0, [], dice.randint(4, 14)
        for i in range(last + 1):
            new = dice.randint(20_000, 40_000) if i == 0 else dice.randint(2_000, 20_000) if i == 1 else dice.randint(500, 6_000)
            long = i == last or dice.random() < min(i, 10) / 80                 # never the first one, later one in eight
            written = dice.randint(1_000, 3_000) if long else dice.randint(50, 200) if i < 2 else dice.randint(100, 400)
            calls.append((new, known, written, dice.uniform(2, 5)))
            known += new + written
        out.append(calls)
    return out


def run(pieces, agents, begin, patience=1.0, processors=PROCESSORS, look=0.0, speeds=PLAIN):
    """Goes from event to event until the machine is given back or nothing is left. Returns
    calls     (piece, asked, answered, new, repeated, written)
    log       {piece: [begin, end, state]} for every piece that somebody began
    end       when it was over
    work      the seconds of work that the GPU did, each kind of token at its top speed
    silence   the longest time without a question while there was a piece that nobody had begun
    """
    of_new, of_repeated, of_written, alone = speeds
    todo, door = deque(range(len(pieces))), deque()
    reading, writing, working = deque(), {}, {}                        # [piece, seconds left]; {piece: tokens left}; {piece: seconds of a processor left}
    at, asked, calls, log = {}, {}, [], {}                             # at: the call that a piece is in
    t = work = silence = next_look = 0.0
    quiet = None                                                       # since when nobody asks

    def take():
        if todo:
            door.append(todo.popleft())

    def ask(n):
        new, repeated, *_ = pieces[n][at[n]]
        asked[n] = t
        reading.append([n, new / of_new + repeated / of_repeated])

    for _ in range(agents):
        take()
    while True:
        enter = len(door) if begin == "together" else 0
        if begin == "door" and t + 1e-9 >= next_look:
            firsts = sum(at[n] == 0 for n in [n for n, _ in reading] + list(writing))
            enter = opens(FLOOR, NEWCOMERS, len(reading) + len(writing), firsts, len(door))
            next_look = t + look
        for _ in range(enter):
            n = door.popleft()
            at[n], log[n] = 0, [t, t, "stopped"]
            ask(n)
        quiet = None if reading or writing else t if quiet is None else quiet
        if not (reading or writing or working or door):
            return calls, log, t, work, silence
        speed = min(alone, of_written / len(writing)) if writing else 0
        share = min(1, processors / len(working)) if working else 0
        ready = min(working.values()) / share if working else math.inf
        step = min(ready, reading[0][1] if reading else min(writing.values()) / speed if writing else quiet + patience - t,
                   next_look - t if door and next_look > t else math.inf)
        t += step
        if quiet is not None:
            silence = max(silence, t - quiet) if todo or door else silence
            if ready > step and t - quiet > patience - 1e-9:
                return calls, log, t, work, silence                    # the machine is given back
        for n in working:
            working[n] -= share * step
        if reading:
            reading[0][1] -= step
            work += step
            if reading[0][1] < 1e-9:
                n, _ = reading.popleft()
                writing[n] = pieces[n][at[n]][2]
        elif writing:
            work += speed * step * len(writing) / of_written
            for n in list(writing):
                writing[n] -= speed * step
                if writing[n] < 1e-6:
                    del writing[n]
                    *tokens, working[n] = pieces[n][at[n]]
                    calls.append((n, asked[n], t, *tokens))
        for n in [n for n, left in working.items() if left < 1e-9]:
            del working[n]
            at[n] += 1
            if at[n] < len(pieces[n]):
                ask(n)
            else:
                log[n][1:] = [t, "answered"]
                take()


def write(folder, pieces, result, clock=0):
    """The record. With a clock of 1 it keeps the end of a call to the whole second and its length exactly, as many logs do."""
    calls, log, end, *_ = result
    down = (lambda x: math.floor(x / clock) * clock) if clock else lambda x: x
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "run.json").write_text(json.dumps({"window": [0, end], "rented": [-500, end], "speeds": PLAIN[:3], "clock": clock, "first": 44}) + "\n")
    with (folder / "calls.csv").open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["piece", "begin", "end", "new", "repeated", "written", "here"])
        out.writerows([f"p{n:03}", down(e) - (e - b), down(e), *tokens, 1] for n, b, e, *tokens in calls)
    with (folder / "pieces.csv").open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["piece", "kind", "state", "begin", "end"])
        for n in range(len(pieces)):
            begun, ended, state = log.get(n, ["", "", "stopped"])
            out.writerow([f"p{n:03}", "made up", state, begun, ended])


def compare(case, runs=50, pieces=100):
    """One row: the same made-up work for every beginning and every machine. Lost: the machine was given back while there was a piece that nobody had
    begun. The last four columns are about a machine that waits for ever: how long nobody asked while there was such a piece, the time from the first
    to the last of the agents' first answers, and the time until all the work is done."""
    machine, agents, name, begin, look = case
    lost, silences, spreads, ends, speeds = [], [], [], [], MACHINES[machine]
    for seed in range(runs):
        work = made_up(pieces, seed)
        calls, _, end, _, silence = run(work, agents, begin, patience=math.inf, look=look, speeds=speeds)
        silences.append(silence)
        ends.append(end)
        first = {n: answered for n, _, answered, *_ in reversed(calls) if n < agents}
        spreads.append(max(first.values()) - min(first.values()))
        if silence > 0.99:                                             # only then can a machine that waits one second differ from one that waits for ever
            _, log, *_ = run(work, agents, begin, look=look, speeds=speeds)
            if len(log) < pieces:
                lost.append(sum(state == "answered" for *_, state in log.values()))
    return [machine, agents, name, runs, len(lost), max(lost, default=""), round(statistics.median(silences), 1), round(max(silences), 1), round(statistics.median(spreads), 1),
            round(statistics.median(ends))]


def table():
    yield ["machine", "agents", "begin", "runs", "lost", "answers when lost, most", "longest silence, median of the runs", "longest silence, most", "first answers spread over, median",
           "all done after, median"]
    teams = [("plain", n) for n in (8, 16, 24, 32, 44, 64)] + [(machine, 44) for machine in MACHINES if machine != "plain"]
    begins = ("together", "together", 0), ("door", "door", 0), ("door that looks every 2 seconds", "door", 2)
    with ProcessPoolExecutor(3) as pool:
        yield from pool.map(compare, [(*team, *begin) for team in teams for begin in begins])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", type=Path, nargs="?")
    p.add_argument("--table", action="store_true")
    p.add_argument("--begin", choices=("together", "door"), default="together")
    for name, kind, value in (("look", float, 0), ("agents", int, 44), ("pieces", int, 200), ("patience", float, 1.0), ("clock", float, 0), ("seed", int, 1)):
        p.add_argument("--" + name, type=kind, default=value)
    a = p.parse_args()
    if a.table:
        csv.writer(sys.stdout, lineterminator="\n").writerows(table())
    elif a.folder:
        pieces = made_up(a.pieces, a.seed)
        write(a.folder, pieces, run(pieces, a.agents, a.begin, a.patience, look=a.look), a.clock)
    else:
        p.error("a folder, or --table")


if __name__ == "__main__":
    main()
