# SPDX-License-Identifier: Apache-2.0
"""Pure decisions about a snapshot of work. No storage, execution or external calls."""
from dataclasses import dataclass


def _count(n, minimum=0):
    if type(n) is not int or n < minimum:
        raise ValueError(f'expected a count of at least {minimum}')
    return n


@dataclass(frozen=True)
class Snapshot:
    width: int
    running: int = 0
    pending: int = 0
    ready: bool = True
    cancelled: bool = False
    failed: bool = False
    pause: bool = False

    def __post_init__(self):
        _count(self.width, 1)
        _count(self.running)
        _count(self.pending)
        if any(type(b) is not bool for b in (self.ready, self.cancelled, self.failed, self.pause)):
            raise ValueError('expected boolean state flags')

    def permits_claim(self):
        """Call under the same lock as the update of ownership."""
        if not self.ready or self.cancelled or self.failed:
            return False
        limit = 1 if self.pause else self.width
        return self.running < limit and self.pending < limit

    def places(self, *, serial=False):
        """A proposed batch reserves one place per distinct outstanding decision."""
        if type(serial) is not bool:
            raise ValueError('expected a boolean policy')
        if not self.permits_claim():
            return 0
        free = max(0, self.width - self.running - self.pending)
        return min(1, free) if serial or self.pause else free


def arrangement(ready, pending, staged, *, threshold):
    """One explicit heuristic. It grants no permissions."""
    _count(ready)
    _count(pending)
    _count(threshold, 1)
    if type(staged) is not bool:
        raise ValueError('expected a boolean stage flag')
    if pending >= threshold or ready <= 1:
        return 'conversation'
    return 'workflow' if staged else 'swarm'


def select(candidates, places, budget):
    """Allocate ready (identifier, cost) pairs in order. Return choices, reasons and balance."""
    _count(places)
    _count(budget)
    selected, deferred, seen = [], {}, set()
    for name, cost in candidates:
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError('expected distinct task identifiers')
        seen.add(name)
        _count(cost, 1)
        if cost > budget:
            deferred[name] = 'budget'
        elif len(selected) >= places:
            deferred[name] = 'deferred'
        else:
            selected.append(name)
            budget -= cost
    return selected, deferred, budget


class IncompatibleWave(ValueError):
    """The proposed tasks cannot run together under the selected rules."""


def propose(candidates, places, budget, *, build):
    """Validate a tentative allocation as one plan before reporting its cost.

    The host supplies a pure builder that checks the same constraints as dispatch.
    On refusal, every task retains its original eligibility for a future preview.
    """
    candidates = tuple(candidates)
    selected, deferred, balance = select(candidates, places, budget)
    if not selected:
        return None, deferred, budget, None
    try:
        proposal = build(tuple(selected))
    except IncompatibleWave as error:
        # An earlier tentative allocation may have made a later task look unaffordable.
        reasons = {name: 'budget' if price > budget else 'arrangement' for name, price in candidates}
        return None, reasons, budget, str(error)
    if proposal is None:
        raise ValueError('a compatible wave needs a proposal')
    return proposal, deferred, balance, None
