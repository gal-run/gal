"""Reference implementation of the model in formal/Forge.lean (study 004, hypothesis H7).

A forge that keeps a list as an append-only archive of messages, applies a series of patches to a tree only after an
independent review and an acceptance in every area the series touches, accepts sign-offs only from registered humans, merges
subsystem trees only while a window is open, and names a responsible maintainer for every entry of the tree.

Each function is the Lean definition of the same name, written in Python; reference/tests.py asserts each theorem against
it and requires a mutation of each rule to fail a test. Standard library only. Parties are ("human", n) or ("agent", n).
Messages are (id, parent, author); an entry of a tree is (series, author, accepted_by).
"""
from __future__ import annotations

HUMAN, AGENT = "human", "agent"


def ids(archive):
    return [m[0] for m in archive]


def post(archive, msg):
    """Add a message in front of the record, or refuse (None): its id is taken, or it replies to a message that is not
    archived or not older."""
    mid, parent, _author = msg
    if mid in ids(archive):
        return None
    if parent is None:
        return [msg] + list(archive)
    if parent in ids(archive) and parent < mid:
        return [msg] + list(archive)
    return None


def good(archive):
    """Identifiers are unique and every reply is to an older, archived message."""
    if len(set(ids(archive))) != len(archive):
        return False
    return all(m[1] is None or (m[1] in ids(archive) and m[1] < m[0]) for m in archive)


def reviewed_by_other(record, series):
    """Some party other than the series' author has recorded a review of it. series is (id, author, areas)."""
    sid, author, _areas = series
    return any(s == sid and reviewer != author for s, reviewer in record["reviews"])


def accepted_in_area(maintainers, record, series, area):
    """The first maintainer of the area who has accepted the series, or None."""
    sid = series[0]
    for m in maintainers.get(area, []):
        if any(s == sid and a == area and who == m for s, a, who in record["accepts"]):
            return m
    return None


def acceptors(maintainers, record, series, areas):
    """An accepting maintainer for every area, in order; None if any area has none."""
    out = []
    for area in areas:
        m = accepted_in_area(maintainers, record, series, area)
        if m is None:
            return None
        out.append(m)
    return out


def apply_series(maintainers, record, tree, series):
    """The series joins the tree under the first accepting maintainer, or is refused (None). A series that touches no area is
    refused."""
    sid, author, areas = series
    if not reviewed_by_other(record, series):
        return None
    ms = acceptors(maintainers, record, series, areas)
    if not ms:
        return None
    return [(sid, author, ms[0])] + list(tree)


def registered_human(registered, party):
    kind, n = party
    return kind == HUMAN and n in registered


def signoffs_ok(registered, signers):
    return all(registered_human(registered, p) for p in signers)


def merge_into(window_open, integration, subtree):
    """A subsystem tree merges into the integration tree only while the window is open."""
    return list(subtree) + list(integration) if window_open else None


def responsible(maintainers, tree):
    """Every entry names a maintainer of some area."""
    return all(any(e[2] in ms for ms in maintainers.values()) for e in tree)
