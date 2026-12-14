"""M26. Exact idealized search laws conditional on the recorded responses. No client calls."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

spec = importlib.util.spec_from_file_location("evaluate", Path(__file__).with_name("evaluate.py"))
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
S = V.S
RETAIN = "recursive"
REDRAW = "independent"
MIX = "uniform-menu"
LOCAL = ("fixed", "two", "loss", REDRAW, RETAIN)
# Every single operator has 24, 252 or 3*k equiprobable outcomes (k tied cells).
BASE = math.lcm(24, 252, *(3 * k for k in range(1, S.WIDTH + 1)))
DENOM = BASE * len(S.OPS)


class Law:
    def __init__(self):
        fit, test = S.E.groups("fit"), S.E.groups("test")
        self.train, dev = [S.costs([r for r in fit if r["split"] == k]) for k in ("train", "dev")]
        self.active = tuple(i for i in range(S.WIDTH) if self.train[1][i] or dev[1][i])
        assert all(r["cell"] in self.active for r in test)
        choices = range(len(S.ACTIONS))
        self.ids = {a: i for i, a in enumerate(itertools.product(choices, repeat=len(self.active)))}
        self.tables = []
        for a in self.ids:
            full = list(S.START[0])
            for i, x in zip(self.active, a, strict=True):
                full[i] = x
            self.tables.append(tuple(full))
        self.initial = self.index(S.START[0])
        self.training = [S.score(t, self.train[0]) for t in self.tables]
        self.ranks = [(S.score(t, dev[0]), x) for t, x in zip(self.tables, self.training, strict=True)]
        self.n = len(test)
        values = S.costs(test)[0]
        self.transfer = [S.score(t, values) for t in self.tables]
        # Auxiliary post hoc readout of the same law, with M24 counterexamples.
        misses = json.loads((S.E.DATA / "probes-20261214.json").read_text())["counterexamples"]
        failed = {(x["key"], x["action"]) for x in misses}
        for g in test:
            for i, name in enumerate(S.ACTIONS):
                if (g["key"], S.E.proposal(g, name)["action"]) in failed:
                    assert S.E.outcome(g, name)["useful"]
                    values[g["cell"]][i] -= 200
        self.expanded = [S.score(t, values) for t in self.tables]

    def index(self, table):
        return self.ids[tuple(table[i] for i in self.active)]

    @lru_cache(maxsize=None)
    def edits(self, p, op):
        counts = Counter(self.index(t) for t in V.support(self.tables[p], op, self.train))
        unit, remainder = divmod(BASE, counts.total())
        assert not remainder
        return [(q, n * unit) for q, n in counts.items()]

    @lru_cache(maxsize=None)
    def edges(self, p, current, arm):
        # A uniform draw is independent of the outcome of the pending proposal.
        # Delay it until needed. On rejection only the recursive arm keeps the old operator.
        ops = S.OPS if current == MIX else (current,)
        factor = len(S.OPS) // len(ops)
        new = {"fixed": "one", "loss": "loss", "two": "two"}.get(arm, MIX)
        edges = Counter()
        for op in ops:
            for q, weight in self.edits(p, op):
                take = self.training[q] >= self.training[p]
                after = new if take or arm != RETAIN else op
                edges[(q if take else p, after, q)] += factor * weight
        assert edges.total() == DENOM
        return edges

    def step(self, states, arm):
        out = defaultdict(dict)
        ranks = self.ranks
        for (p, op), best in states.items():
            for (t, nxt, q), weight in self.edges(p, op, arm).items():
                target = out[t, nxt]
                r = ranks[q]
                for b, mass in best.items():
                    # The earliest maximum survives an exact rank tie.
                    winner = q if r > ranks[b] else b
                    target[winner] = target.get(winner, 0) + mass * weight
        return out

    def start(self):
        return {(self.initial, "one"): {self.initial: 1}}

    def marginal(self, states, total):
        chosen, incumbent, operators = Counter(), Counter(), Counter()
        for (t, op), best in states.items():
            chosen.update(best)
            mass = sum(best.values())
            incumbent[t] += mass
            ops = S.OPS if op == MIX else (op,)
            for key in ops:
                operators[key] += mass * (len(S.OPS) // len(ops))
        assert chosen.total() == incumbent.total() == total
        assert operators.total() == len(S.OPS) * total
        return chosen, incumbent, operators

    def random_tables(self, ranks, draws, replace_ties):
        # Conditional on the maximum rank of the fresh draws, the first (or last)
        # attainment is uniform over tables of that rank. Treat the fixed start separately.
        if not draws:
            return Counter({self.initial: 1})
        cells = defaultdict(list)
        for i, rank in enumerate(ranks):
            cells[rank].append(i)
        start = ranks[self.initial]
        count = 0
        out = Counter()
        for rank, tables in sorted(cells.items()):
            after = count + len(tables)
            mass = after**draws - count**draws
            if rank < start or (rank == start and not replace_ties):
                out[self.initial] += mass
            else:
                weight, rem = divmod(mass, len(tables))
                assert not rem
                out.update({t: weight for t in tables})
            count = after
        assert out.total() == len(self.tables) ** draws
        return out

    def mean(self, weights, expanded=False):
        scores = self.expanded if expanded else self.transfer
        return Fraction(sum(scores[t] * m for t, m in weights.items()), weights.total() * self.n)

    def rejection(self, states, total):
        # Joint probability of the old operator and rejection, before the next visit.
        joint = Counter()
        for (p, current), best in states.items():
            ops = S.OPS if current == MIX else (current,)
            factor = sum(best.values()) * (len(S.OPS) // len(ops))
            for op in ops:
                joint[op] += factor * sum(w for q, w in self.edits(p, op) if self.training[q] < self.training[p])
        return {op: Fraction(joint[op], total * DENOM) for op in S.OPS}


    def result(self, marginals):
        chosen, incumbent, operators = marginals
        mu = self.mean(chosen)
        second = Fraction(sum(self.transfer[t] ** 2 * m for t, m in chosen.items()), chosen.total() * self.n**2)
        mean_last = self.mean(incumbent)
        digest = hashlib.sha256(S.encode([sorted(v.items()) for v in marginals])).hexdigest()
        return dict(
            selected=str(mu), incumbent=str(mean_last), variance=str(second - mu**2),
            selected_mean=float(mu), incumbent_mean=float(mean_last), distribution_sha256=digest,
            expanded_mean=float(self.mean(chosen, expanded=True)),
            operators={k: str(Fraction(v, operators.total())) for k, v in sorted(operators.items())},
        )

    def run(self, arm, slots=S.SLOTS):
        assert slots >= 1
        if arm == "random":
            return self.result((
                self.random_tables(self.ranks, slots - 1, False),
                self.random_tables(self.training, slots - 1, True),
                Counter(),
            ))
        assert arm in LOCAL
        states = self.start()
        curve = []
        for i in range(slots):
            if i:
                states = self.step(states, arm)
            chosen, incumbent, ops = self.marginal(states, DENOM**i)
            now = {k: Fraction(ops[k], ops.total()) for k in S.OPS}
            record = dict(slots=i + 1, mean=float(self.mean(chosen)))
            if arm == RETAIN:
                if i:
                    assert now == {k: retained[k] + (1 - sum(retained.values())) / len(S.OPS) for k in S.OPS}
                record["next_operator"] = {k: float(now[k]) for k in S.OPS}
                if i + 1 < slots:
                    retained = self.rejection(states, DENOM**i)
                    record["rejection_given_operator"] = {
                        k: float(retained[k] / now[k]) if now[k] else None for k in S.OPS
                    }
            curve.append(record)
        return self.result((chosen, incumbent, ops)) | {"curve": curve}


def summarize():
    law = Law()
    results = {k: law.run(k) for k in (*LOCAL, "random")}
    ref = Fraction(results[RETAIN]["selected"])
    return dict(
        active=law.active, tables=len(law.tables), denominator=DENOM, slots=S.SLOTS,
        laws=results,
        differences={k: float(ref - Fraction(v["selected"])) for k, v in results.items() if k != RETAIN},
    )


if __name__ == "__main__":
    print(json.dumps(summarize(), indent=2, sort_keys=True))
