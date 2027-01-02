"""What one large run shows. Agents take pieces of work from one list, and one GPU answers all of them.

  measure.py FOLDER        prints one JSON object. FOLDER holds run.json, calls.csv and pieces.csv

calls.csv    piece, begin, end, new, repeated, written, here     one row for each question: its tokens, and 1 when this GPU answered it
pieces.csv   piece, kind, state, begin, end                state is answered, failed or stopped. A piece without a begin was never begun
run.json     window     [from, to]: the time in which the GPU took questions
             rented     [from, to]: from the order of the machine until it was given back
             speeds     [new, repeated, written]: tokens a second when the GPU does only that
             clock      how exact the record is, in seconds. Every time in calls.csv may be too early by less than that
             first      how many first questions count for the beginning

Times are seconds since the run began. simulate.py writes the same three files for a run that never happened.
"""
import csv
import json
import statistics
import sys
from math import comb
from pathlib import Path


def read(folder):
    folder = Path(folder)
    run = json.loads((folder / "run.json").read_text())
    tables = []
    for name in ("calls.csv", "pieces.csv"):
        with (folder / name).open(newline="") as f:
            tables.append([{k: v if k in ("piece", "kind", "state") else float(v or "nan") for k, v in row.items()} for row in csv.DictReader(f)])
    return run, *tables


def gpu_seconds(call, speeds):
    """The time that the tokens of a call would take if the GPU did one kind after the other, each at its top speed."""
    return sum(call[kind] / speed for kind, speed in zip(("new", "repeated", "written"), speeds))


def inside(calls, window, clock):
    """Only calls that this GPU answered and that begin and end in the window. A call that is cut off tells us nothing about its tokens."""
    return [c for c in calls if c["here"] and window[0] - clock <= c["begin"] and c["end"] <= window[1]]


def under_way(calls, window):
    """[(from, to, how many calls are under way)] over the whole window."""
    a, b = window
    steps = sorted([(c["begin"], 1) for c in calls] + [(c["end"], -1) for c in calls])
    out, n, t = [], 0, a
    for at, step in steps:
        at = min(max(at, a), b)
        if at > t:
            out.append((t, at, n))
            t = at
        n += step
    return out + [(t, b, n)] if t < b else out


def longest_silence(own, clock):
    """The longest time between the first question and the last answer in which nobody asks. It's right to one clock. One that the record shows shorter than
    two clocks doesn't count, so a real one of less than three can be missing."""
    if not own:
        return None
    span = min(c["begin"] for c in own), max(c["end"] for c in own)
    return round(max((b - a for a, b, n in under_way(own, span) if n == 0 and b - a >= 2 * clock), default=0), 1)


def firsts(calls, count):
    """The first question of each of the first agents that ask."""
    seen, out = set(), []
    for c in sorted(calls, key=lambda c: c["begin"]):
        if c["piece"] not in seen:
            seen.add(c["piece"])
            out.append(c)
    return out[:count]


def pauses(calls):
    """What an agent needs between an answer and its next question."""
    last, out = {}, []
    for c in sorted(calls, key=lambda c: c["begin"]):
        if c["piece"] in last:
            out.append(max(0.0, c["begin"] - last[c["piece"]]))
        last[c["piece"]] = c["end"]
    return out


def at_least(right, looked, sure=0.95):
    """With so many right of so many looked at: the share of right ones that we can be sure of. Exact, for a random sample of a large pile."""
    low, high = 0.0, 1.0
    for _ in range(60):
        p = (low + high) / 2
        chance = sum(comb(looked, k) * p ** k * (1 - p) ** (looked - k) for k in range(right, looked + 1))
        low, high = (p, high) if chance < 1 - sure else (low, p)
    return low


def measure(run, calls, pieces):
    (a, b), speeds, clock = run["window"], run["speeds"], run["clock"]
    own = inside(calls, (a, b), clock)
    begun = [p for p in pieces if p["begin"] == p["begin"]]
    here = [p for p in begun if a <= p["begin"] <= b]
    flow = under_way(own, (a, b))
    first, pause = firsts(own, run["first"]), pauses(own)
    later = [c["begin"] for c in calls if own and c["begin"] > max(o["end"] for o in own)]
    work = {}
    for c in calls:
        work[c["piece"]] = work.get(c["piece"], 0) + gpu_seconds(c, speeds)
    total = lambda cs: sum(gpu_seconds(c, speeds) for c in cs)
    tokens = lambda cs: {k: int(sum(c[k] for c in cs)) for k in ("new", "repeated", "written")}
    states = lambda ps: {s: sum(p["state"] == s for p in ps) for s in ("answered", "failed", "stopped")}
    answered = [p for p in here if p["state"] == "answered"]
    everywhere = sum(p["state"] == "answered" for p in begun)
    middle = min((c["end"] for c in first), default=a), max((p["begin"] for p in here), default=b)
    out = {
        "window_seconds": round(b - a, 1),
        "calls": len(own),
        "tokens": tokens(own),
        "gpu_seconds": round(total(own), 1),
        "full": round(total(own) / (b - a), 3),
        "full_in_the_middle": round(total(inside(calls, middle, clock)) / (middle[1] - middle[0]), 3) if middle[1] > middle[0] else None,
        "under_way": {"mean": round(sum((y - x) * n for x, y, n in flow) / (b - a), 1), "most": max(n for *_, n in flow)},
        "first_questions": {"how_many": len(first), "the_first_after": round(max(0.0, first[0]["begin"] - a), 1),
                            "asked_within": round(max(c["begin"] for c in first) - first[0]["begin"], 1),
                            "answered_within": round(max(c["end"] for c in first) - min(c["end"] for c in first), 1)} if first else None,
        "longest_silence": longest_silence(own, clock),
        "next_question_after_the_last_answer": round(min(later) - max(c["end"] for c in own), 1) if later else None,
        "a_call": {"gpu_seconds": round(total(own) / len(own), 3), "seconds_until_answered": round(statistics.mean(c["end"] - c["begin"] for c in own), 1)} if own else None,
        "pause_of_an_agent": {"mean": round(statistics.mean(pause), 1), "median": round(statistics.median(pause), 1)} if pause else None,
        "pieces": states(begun) | {"never begun": len(pieces) - len(begun)},
        "pieces_begun_in_the_window": states(here),
        "gpu_seconds_of_an_answer": {k: [len(v), round(statistics.mean(v), 1)] for k in sorted({p["kind"] for p in answered})
                                     if (v := [work.get(p["piece"], 0.0) for p in answered if p["kind"] == k])},
        "whole_run": {"calls": len(calls), "tokens": tokens(calls), "gpu_seconds_for_each_answer": round(total(calls) / everywhere, 1) if everywhere else None},
    }
    if run.get("rented"):
        rented = run["rented"][1] - run["rented"][0]
        out["rented"] = {"seconds": round(rented, 1), "gone_before_the_first_question": round((first[0]["begin"] if first else b) - run["rented"][0], 1),
                         "seconds_for_each_answer_begun_here": round(rented / len(answered), 1) if answered else None}
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(measure(*read(sys.argv[1])), indent=1))
