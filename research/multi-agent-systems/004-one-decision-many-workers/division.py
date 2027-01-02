"""Small connected team and fixed allowances. No I/O or execution of work."""
from dataclasses import dataclass, field
from threading import Lock

@dataclass(frozen=True)
class Request:
    page: int
    facts: str
    revision: int
    question: str = "May we check this copy?"
    options: tuple = ("yes", "no")


def reporters(requests, *, lead, group):
    """The requests are in worker order, known before anyone asks."""
    groups = []
    if lead and group:
        entries = {}
        for w, request in enumerate(requests):
            entries.setdefault(request, []).append(w)
        return [('lead', key, tuple(group)) for key, group in entries.items()]
    for w, request in enumerate(requests):
        if group:  # Peers exchange the scopes and choose the lowest worker ID.
            members = tuple(i for i, other in enumerate(requests) if request == other)
            if w != min(members):
                continue
        else:
            members = (w,)
        groups.append(('lead' if lead else w, request, members))
    return groups


def allowed(current, ready, open_for_work, limit, busy, balance):
    return (current is True and ready is True and open_for_work is True
            and type(balance) is int and balance > 0 and busy < limit)


def whole(n):
    if type(n) is not int or n < 0:
        raise ValueError('expected non-negative whole units')
    return n


@dataclass
class Book:
    """A single process. Only the host controls policy, answers and evidence."""
    units: int
    limit: int
    revision: int = 0
    _open: bool = field(default=True, init=False)
    _owners: dict = field(default_factory=dict, init=False)
    _active: set = field(default_factory=set, init=False)
    _lock: object = field(default_factory=Lock, init=False, repr=False)

    def __post_init__(self):
        whole(self.units)
        whole(self.limit)
        whole(self.revision)

    def update(self, *, limit=None, stop=False, revise=False):
        with self._lock:
            if limit is not None:
                self.limit = whole(limit)
            if stop:
                self._open = False
            if revise:
                self.revision += 1

    def claim(self, task, worker, revision, *, ready):
        if task is None or worker is None:
            return False
        with self._lock:
            if (task in self._owners or worker in self._active or
                not allowed(type(revision) is int and revision == self.revision,
                            ready, self._open, self.limit, len(self._active), self.units)):
                return False
            self.units -= 1
            self._owners[task] = worker
            self._active.add(worker)
            return True

    def end(self, task, worker):
        """A finished attempt frees a place. Only the original pair can end it once."""
        if task is None or worker is None:
            return False
        with self._lock:
            if self._owners.get(task) != worker or worker not in self._active:
                return False
            self._active.remove(worker)
            self._owners[task] = None
            return True


def assigned(demand, budget, *, by_lead=False, reverse=False):
    """Compare alternating central dispatch with both serializations of worker claims."""
    book = Book(budget, 2)
    def tasks():
        if by_lead:
            for n in range(max(demand)):
                for w in (0, 1):
                    if n < demand[w]:
                        yield w, n
        else:
            for w in ((1, 0) if reverse else (0, 1)):
                for n in range(demand[w]):
                    yield w, n
    result = set()
    for w, n in tasks():
        task = (w, n)
        if book.claim(task, w, 0, ready=True):
            assert task not in result and book.end(task, w)
            result.add(task)
    assert len(result) == budget - book.units
    return result


def local(demand, grants, *, return_unused):
    """Unique unit numbers distinguish an actual transfer from spending twice."""
    original = sum(grants)
    wallets = [list(range(grants[0])), list(range(grants[0], original))]
    work = [list(range(x)) for x in demand]
    used = {}
    def consume(w):
        while work[w] and wallets[w]:
            token = wallets[w].pop()
            assert token not in used
            used[token] = (w, work[w].pop())
    for w in (0, 1):
        consume(w)
    if return_unused:
        # Surrender all old grants before either worker receives another.
        returned = wallets[0] + wallets[1]
        wallets = [[], []]
        for w in (0, 1):
            while work[w] and returned:
                wallets[w].append(returned.pop())
                consume(w)
        assert len(returned) + len(used) == original
    assert len(set(used.values())) == len(used) <= original
    return set(used.values())
