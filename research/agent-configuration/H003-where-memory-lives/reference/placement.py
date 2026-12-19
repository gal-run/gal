"""Reference model for SPEC.md: who can read a memory scope under a placement, and whether a sync loses events.

The definitions follow formal/Placement.lean: git authorizes reads per repository, so a reader of a repository reads
every scope placed in it. `exposure` lists every (reader, scope) pair where readability differs from intent.
"""


def can_read(acc, place, reader, scope):
    return reader in acc.get(place[scope], set())


def exposure(acc, place, allowed, readers):
    """[(reader, scope, 'over' | 'under')]: 'over' reads a scope it is not meant for, 'under' cannot read its own."""
    out = []
    for scope in sorted(place):
        for r in sorted(readers):
            got, want = can_read(acc, place, r, scope), r in allowed.get(scope, set())
            if got != want:
                out.append((r, scope, "over" if got else "under"))
    return out


def isolated(acc, place, allowed, readers):
    return not exposure(acc, place, allowed, readers)


def fast_forward(old, new):
    """True when new extends old: the only update a non-forced push makes to a branch."""
    return list(new[:len(old)]) == list(old)


def push(remote, local):
    """A non-forced push: the remote becomes local only as a fast-forward; otherwise it is refused and kept."""
    return (list(local), True) if fast_forward(remote, local) else (list(remote), False)


def fold(events, step, state):
    for e in events:
        state = step(state, e)
    return state
