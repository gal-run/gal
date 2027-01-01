"""Timing control for the same count-only algorithm."""
import sys
import time


def menu(m, n):
    a, b, heavy = (1, 0, 1), (0, 1, 1), (0, 2, 1)
    rows = [[(a, b)], [(a,), (b,)], [(a, heavy), ((1, 0, 0),), (b,)]][m]
    return [rows[i % len(rows)] for i in range(n)]


def solve(jobs, limit):
    old = {0: 0}
    best = 0
    for choices in jobs:
        following = {}
        for key, count in old.items():
            if count > following.get(key, -1):
                following[key] = count
            x, y, z = key >> 16, (key >> 8) & 255, key & 255
            for dx, dy, dz in choices:
                a, b, s = x+dx, y+dy, z+dz
                if a > limit[0] or b > limit[1] or s > limit[2]:
                    continue
                k = (a << 16) | (b << 8) | s
                if count+1 > following.get(k, 0):
                    following[k] = count+1
                if count+1 > best:
                    best = count+1
        old = following
    return best


for line in sys.stdin:
    kind, number, *room = map(int, line.split())
    choices = menu(kind, number)
    start = time.perf_counter_ns()
    result = solve(choices, room)
    print(result, time.perf_counter_ns()-start, flush=True)
