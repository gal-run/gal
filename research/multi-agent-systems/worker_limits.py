# SPDX-License-Identifier: Apache-2.0
"""A host supplies approved names. A worker's proposal may only repeat the chosen one."""


def location(host, choice, proposal, *, default):
    """Return the agreed location or None to refuse. The caller checks availability separately."""
    if not isinstance(default, str) or not default:
        raise ValueError('the host must supply a default location')
    if any(x is not None and (not isinstance(x, str) or not x) for x in (host, choice, proposal)):
        raise ValueError('invalid location')
    selected = host or choice or default
    return selected if choice in (None, selected) and proposal in (None, selected) else None


def width(person, plan, sequential):
    """A requested team may be smaller than the personal limit."""
    if any(type(n) is not int or n < 1 for n in (person, plan)) or type(sequential) is not bool:
        raise ValueError('expected positive worker counts and a boolean sequential flag')
    return 1 if sequential else min(person, plan)
