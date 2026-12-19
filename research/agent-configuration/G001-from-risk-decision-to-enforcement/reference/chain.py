"""Reference implementation of the G001 chain (Python standard library only).

Each function mirrors a definition in formal/Chain.lean. tests.py maps the theorems to assertions.
Signing uses HMAC-SHA256 as a stand-in for the signed configuration release; the property under test is
that the gate refuses to use an unsigned, expired or superseded release, not the signature scheme.
"""
from dataclasses import dataclass, field
import hashlib
import hmac
import json

REFUSE, HOLD, ADMIT = "refuse", "hold", "admit"
RANK = {REFUSE: 0, HOLD: 1, ADMIT: 2}
VERDICTS = {"block": REFUSE, "conditional": HOLD, "allow": ADMIT}


def meet(u, v):
    return u if RANK[u] <= RANK[v] else v


def le(u, v):
    return RANK[u] <= RANK[v]


# ---------------------------------------------------------------- decisions

@dataclass(frozen=True)
class Decision:
    """A register decision. `match` maps action fields to required values; `None` fields are empty."""
    ident: str
    match: tuple            # ((field, value), ...); every pair must hold for the decision to cover an action
    verdict: str | None     # "allow" | "conditional" | "block" | None (unknown)
    owner: str | None
    review: int | None      # the decision stands while t < review
    conditions: tuple = ()  # closed list of named conditions; any unmet condition gives hold

    def covers(self, action):
        return all(action.get(k) == v for k, v in self.match)

    def rule(self, t, action=None):
        if self.verdict is None or self.owner is None or self.review is None:
            return HOLD
        if not t < self.review:
            return HOLD
        v = VERDICTS.get(self.verdict, HOLD)
        if v == ADMIT and self.conditions:
            met = set((action or {}).get("conditions", ()))
            if not set(self.conditions) <= met:
                return HOLD
        return v


def combine(decisions, t, action):
    """Fold the verdicts of covering decisions with meet. None when no decision covers the action."""
    result = None
    for d in reversed(decisions):
        if d.covers(action):
            r = d.rule(t, action)
            result = r if result is None else meet(r, result)
    return result


def register_verdict(decisions, t, action):
    v = combine(decisions, t, action)
    return HOLD if v is None else v


def tightens(old, new, times, actions):
    """Formal `tightens`, checked over a finite horizon of times and actions: the decisions of `old` in order
    with the same scope and a verdict at most as permissive at every point, then extras that never admit."""
    if len(new) < len(old):
        return False
    for d, e in zip(old, new):
        if d.match != e.match:
            return False
        if any(not le(e.rule(t, a), d.rule(t, a)) for t in times for a in actions):
            return False
    return all(e.rule(t, a) != ADMIT for e in new[len(old):] for t in times for a in actions)


# ---------------------------------------------------------------- releases

@dataclass(frozen=True)
class Release:
    version: int
    expires: int
    decisions: tuple
    signature: str = ""

    def payload(self):
        body = [{"id": d.ident, "match": list(d.match), "verdict": d.verdict, "owner": d.owner,
                 "review": d.review, "conditions": list(d.conditions)} for d in self.decisions]
        return json.dumps({"version": self.version, "expires": self.expires, "decisions": body},
                          sort_keys=True).encode()


def sign(release, key):
    sig = hmac.new(key, release.payload(), hashlib.sha256).hexdigest()
    return Release(release.version, release.expires, release.decisions, sig)


def signed(release, key):
    return hmac.compare_digest(release.signature, hmac.new(key, release.payload(), hashlib.sha256).hexdigest())


def gate(current, release, t, action, key):
    """The verdict a running enforcement point computes."""
    if release is None:
        return HOLD
    if not (signed(release, key) and t < release.expires and release.version == current):
        return HOLD
    return register_verdict(list(release.decisions), t, action)


# ---------------------------------------------------------------- host

ANSWERED, FAILED, NOT_RUN = "answered", "failed", "not_run"


def effect(fail_default, skip_default, outcome, verdict=None):
    if outcome == ANSWERED:
        return verdict
    return fail_default if outcome == FAILED else skip_default


# ---------------------------------------------------------------- attestation

@dataclass(frozen=True)
class Attestation:
    point: str
    time: float
    version: int
    eligible: bool
    present: bool


def _status(log, current, T, point, t, reading):
    recent = (x for x in log if x.point == point and x.time <= t <= x.time + T and x.version == current)
    return "active" if any(getattr(x, reading) for x in recent) else "drift"


def status(log, current, T, point, t):
    return _status(log, current, T, point, t, "eligible")


def status_by_presence(log, current, T, point, t):
    """The unsound reading: file presence taken as activation (formal `status_by_presence`)."""
    return _status(log, current, T, point, t, "present")


@dataclass
class World:
    """Ground truth for the tests: eligibility and version of each point over time."""
    eligible: dict = field(default_factory=dict)   # (point, time) -> bool
    version: dict = field(default_factory=dict)    # (point, time) -> int

    def attest(self, point, time, present=True):
        return Attestation(point, time, self.version.get((point, time), 0),
                           self.eligible.get((point, time), False), present)
