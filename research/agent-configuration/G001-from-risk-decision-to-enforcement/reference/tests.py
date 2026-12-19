"""Assertions for each theorem of formal/Chain.lean against reference/chain.py, plus negative controls.

Usage: python3 -IB reference/tests.py
Every check prints one line. Each negative control replaces one function with a version that breaks one
guarantee and requires the named check to fail.
"""
import itertools
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain as C  # noqa: E402

KEY = b"g001-test-key"
TIMES = range(0, 12)
FIELDS = {
    "activity": ("read", "evaluate", "generate", "adapt"),
    "origin": ("own", "public", "provider_a", "provider_b"),
    "route": ("route_a", "route_b"),
}
ACTIONS = [dict(zip(FIELDS, v)) for v in itertools.product(*FIELDS.values())]
ACTIONS += [dict(a, conditions=("isolated",)) for a in ACTIONS]

# A synthetic register. Placeholders only; no organization's decisions.
REGISTER = (
    C.Decision("D1", (("activity", "read"),), "allow", "owner-1", 10),
    C.Decision("D2", (("activity", "evaluate"), ("route", "route_a")), "allow", "owner-1", 10, ("isolated",)),
    C.Decision("D3", (("activity", "adapt"), ("origin", "provider_a")), "block", "owner-2", 10),
    C.Decision("D4", (("activity", "adapt"), ("origin", "own")), "allow", "owner-2", 8),
    C.Decision("D5", (("activity", "generate"), ("route", "route_b")), None, "owner-3", 10),   # unknown verdict
    C.Decision("D6", (("activity", "generate"), ("route", "route_a")), "allow", None, 10),    # no owner
    C.Decision("D7", (("origin", "provider_b"),), "conditional", "owner-2", 10),
)

RESULTS = []


def check(name):
    def wrap(fn):
        RESULTS.append((name, fn))
        return fn
    return wrap


@check("P2a admit needs a complete, current, covering decision")
def p2a():
    for t, a in itertools.product(TIMES, ACTIONS):
        if C.register_verdict(list(REGISTER), t, a) == C.ADMIT:
            cover = [d for d in REGISTER if d.covers(a)]
            assert cover, (t, a)
            for d in cover:
                assert d.verdict == "allow" and d.owner is not None and d.review is not None and t < d.review, (t, a, d)
                assert set(d.conditions) <= set(a.get("conditions", ())), (t, a, d)
    # boundaries: the review instant and an uncovered action
    read = {"activity": "read", "origin": "own", "route": "route_a"}
    assert C.register_verdict(list(REGISTER), 9, read) == C.ADMIT
    assert C.register_verdict(list(REGISTER), 10, read) == C.HOLD
    assert C.register_verdict([], 0, read) == C.HOLD
    # unknown verdict and missing owner hold; block refuses; block wins over allow
    assert C.register_verdict(list(REGISTER), 0, {"activity": "generate", "origin": "own", "route": "route_b"}) == C.HOLD
    assert C.register_verdict(list(REGISTER), 0, {"activity": "generate", "origin": "own", "route": "route_a"}) == C.HOLD
    assert C.register_verdict(list(REGISTER), 0, {"activity": "adapt", "origin": "provider_a", "route": "route_a"}) == C.REFUSE
    both = list(REGISTER) + [C.Decision("D8", (("activity", "adapt"),), "allow", "o", 10)]
    assert C.register_verdict(both, 0, {"activity": "adapt", "origin": "provider_a", "route": "route_a"}) == C.REFUSE


def tighten(rng, d):
    """A change that never makes the decision more permissive. Shortening the review of, or dropping the
    owner from, a block decision is excluded: a lapsed or incomplete block relaxes from refuse to hold."""
    choice = rng.randrange(4)
    if choice == 0 and d.verdict == "allow":
        return C.Decision(d.ident, d.match, rng.choice(["conditional", "block"]), d.owner, d.review, d.conditions)
    if choice == 1 and d.review is not None and d.verdict != "block":
        return C.Decision(d.ident, d.match, d.verdict, d.owner, rng.randrange(0, d.review + 1), d.conditions)
    if choice == 2:
        return C.Decision(d.ident, d.match, d.verdict, d.owner, d.review, d.conditions + ("isolated",))
    if choice == 3 and d.verdict != "block":
        return C.Decision(d.ident, d.match, d.verdict, None, d.review, d.conditions)
    return d


@check("P3 monotone tightening (200 random tightenings) and a detected expansion")
def p3():
    rng = random.Random(20261219)
    old = list(REGISTER)
    for _ in range(200):
        new = [tighten(rng, d) if rng.random() < 0.5 else d for d in old]
        new += [C.Decision("X", (("route", "route_b"),), rng.choice(["block", "conditional", None]), "o", 10)]
        assert C.tightens(old, new, TIMES, ACTIONS)
        for t, a in itertools.product(TIMES, ACTIONS):
            if C.register_verdict(new, t, a) == C.ADMIT:
                assert C.register_verdict(old, t, a) == C.ADMIT, (t, a)
    # an appended allow on an uncovered action is an expansion, and tightens() says so
    grow = old + [C.Decision("X", (("activity", "evaluate"), ("route", "route_b")), "allow", "o", 10)]
    assert not C.tightens(old, grow, TIMES, ACTIONS)
    a = {"activity": "evaluate", "origin": "public", "route": "route_b"}   # covered by no decision in `old`
    assert C.register_verdict(old, 0, a) != C.ADMIT and C.register_verdict(grow, 0, a) == C.ADMIT
    # a block whose review lapses relaxes to hold: not a tightening, though still never an admit
    lapsed = [C.Decision(d.ident, d.match, d.verdict, d.owner, 2, d.conditions) if d.ident == "D3" else d for d in old]
    assert not C.tightens(old, lapsed, TIMES, ACTIONS)
    a = {"activity": "adapt", "origin": "provider_a", "route": "route_a"}
    assert C.register_verdict(lapsed, 5, a) == C.HOLD and C.register_verdict(old, 5, a) == C.REFUSE


@check("P1/P2b gate admits only under a signed, unexpired, current release")
def p1():
    rel = C.sign(C.Release(2, 6, REGISTER), KEY)
    read = {"activity": "read", "origin": "own", "route": "route_a"}
    assert C.gate(2, rel, 5, read, KEY) == C.ADMIT
    assert C.gate(2, rel, 6, read, KEY) == C.HOLD                        # expiry instant
    assert C.gate(3, rel, 0, read, KEY) == C.HOLD                        # superseded
    assert C.gate(2, None, 0, read, KEY) == C.HOLD                       # missing
    assert C.gate(2, C.Release(2, 6, REGISTER), 0, read, KEY) == C.HOLD  # unsigned
    tampered = C.Release(2, 6, REGISTER[:2] + (C.Decision("D3", (("activity", "adapt"), ("origin", "provider_a")),
                                                          "allow", "owner-2", 10),) + REGISTER[3:], rel.signature)
    assert C.gate(2, tampered, 0, {"activity": "adapt", "origin": "provider_a", "route": "route_a"}, KEY) == C.HOLD
    for t, a in itertools.product(TIMES, ACTIONS):
        if C.gate(2, rel, t, a, KEY) == C.ADMIT:
            assert t < rel.expires and C.register_verdict(list(rel.decisions), t, a) == C.ADMIT


@check("Host: effect admits only answered admits iff neither default admits")
def host():
    for f, s in itertools.product(C.RANK, C.RANK):
        sound = all(C.effect(f, s, o, v) != C.ADMIT or (o == C.ANSWERED and v == C.ADMIT)
                    for o in (C.ANSWERED, C.FAILED, C.NOT_RUN) for v in C.RANK)
        assert sound == (f != C.ADMIT and s != C.ADMIT), (f, s)


def world_off_after(d, point="p"):
    w = C.World()
    for s in range(0, 30):
        w.eligible[(point, s)] = s < d
        w.version[(point, s)] = 2
    return w


@check("P4/P5/H3 active is sound; disablement is drift from d + T on; boundary d + T - 1 can be active")
def p45():
    T, d = 3, 10
    w = world_off_after(d)
    log = [w.attest("p", s) for s in range(0, 30)]
    for t in range(0, 30):
        st = C.status(log, 2, T, "p", t)
        if st == "active":
            assert any(t <= s + T and s <= t and w.eligible[("p", s)] for s in range(0, 30)), t
        if t >= d + T:
            assert st == "drift", t
    assert C.status(log, 2, T, "p", d + T - 1) == "active"
    assert C.status([], 2, T, "p", 5) == "drift"                       # silence is drift


@check("Presence is not activation: a present, disabled point reads active by presence")
def presence():
    w = world_off_after(0)
    log = [w.attest("p", s, present=True) for s in range(0, 10)]
    assert C.status_by_presence(log, 2, 3, "p", 5) == "active"
    assert C.status(log, 2, 3, "p", 5) == "drift"


@check("Concurrent rollout: a point left on the previous release is drift and holds")
def rollout():
    w = C.World()
    for p, v in (("a", 2), ("b", 2), ("c", 1)):
        for s in range(0, 10):
            w.eligible[(p, s)], w.version[(p, s)] = True, v
    log = [w.attest(p, s) for p in "abc" for s in range(0, 10)]
    assert [C.status(log, 2, 3, p, 5) for p in "abc"] == ["active", "active", "drift"]
    old = C.sign(C.Release(1, 20, REGISTER), KEY)
    read = {"activity": "read", "origin": "own", "route": "route_a"}
    assert C.gate(2, old, 5, read, KEY) == C.HOLD


def run_all(names=None):
    failed = []
    for name, fn in RESULTS:
        if names and name not in names:
            continue
        try:
            fn()
        except AssertionError:
            failed.append(name)
    return failed


NEGATIVE = [
    ("unknown verdict admits", "P2a admit needs a complete, current, covering decision",
     lambda: setattr(C.Decision, "rule", lambda self, t, action=None: C.ADMIT if self.verdict is None else ORIG_RULE(self, t, action))),
    ("uncovered action admitted", "P2a admit needs a complete, current, covering decision",
     lambda: setattr(C, "register_verdict", lambda ds, t, a: C.ADMIT if C.combine(ds, t, a) is None else C.combine(ds, t, a))),
    ("combine joins instead of meets (allow overrides block)", "P2a admit needs a complete, current, covering decision",
     lambda: setattr(C, "meet", lambda u, v: u if C.RANK[u] >= C.RANK[v] else v)),
    ("tightening check ignores appended allows", "P3 monotone tightening (200 random tightenings) and a detected expansion",
     lambda: setattr(C, "tightens", lambda old, new, times, actions: True)),
    ("gate skips the signature", "P1/P2b gate admits only under a signed, unexpired, current release",
     lambda: setattr(C, "signed", lambda r, k: True)),
    ("register reads presence", "P4/P5/H3 active is sound; disablement is drift from d + T on; boundary d + T - 1 can be active",
     lambda: setattr(C, "status", C.status_by_presence)),
    ("window ignored", "P4/P5/H3 active is sound; disablement is drift from d + T on; boundary d + T - 1 can be active",
     lambda: setattr(C, "status", lambda log, cur, T, p, t: SAVED["status"](log, cur, 10 ** 9, p, t))),
]
ORIG_RULE = C.Decision.rule
SAVED = {k: getattr(C, k) for k in ("register_verdict", "meet", "signed", "status", "tightens")}


def restore():
    C.Decision.rule = ORIG_RULE
    for k, v in SAVED.items():
        setattr(C, k, v)


if __name__ == "__main__":
    failed = run_all()
    for name, _ in RESULTS:
        print(("FAIL " if name in failed else "pass ") + name)
    assert not failed, failed
    for label, target, patch in NEGATIVE:
        patch()
        try:
            broke = run_all([target])
        finally:
            restore()
        assert broke == [target], (label, broke)
        print("negative control rejected:", label)
    print("%d checks passed; %d negative controls failed as intended" % (len(RESULTS), len(NEGATIVE)))
