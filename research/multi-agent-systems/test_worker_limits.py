# SPDX-License-Identifier: Apache-2.0
"""Compare both names for the default against Lean. An absent choice is not a proposal."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import worker_limits as rules


def verify(lines):
    if not __debug__:
        raise RuntimeError('run with assertions enabled')
    routes, limits = set(), set()
    for line in lines:
        op, *args = line.split()
        if op not in ('route', 'width'):
            continue
        x, y, z, expected = map(int, args)
        if op == 'route':
            for names in [(None, 'here', 'there'), (None, 'there', 'here')]:
                actual = rules.location(names[x], names[y], names[z], default=names[2])
                assert actual == names[expected], f'wrong place {x} {y} {z}'
            routes.add((x,y,z))
        else:
            assert rules.width(x, y, bool(z)) == expected, f'wrong limit {x} {y} {z}'
            limits.add((x,y,z))
    assert len(routes) == 27 and len(limits) == 256
    for bad in (0, -1, True, 1.25, None):
        try:
            rules.width(bad, 3, False)
        except ValueError:
            continue
        raise AssertionError('invalid limit admitted')
    print('Worker settings. Both default names, 27 location cases each, 256 limits and 5 invalid counts.')


if __name__ == '__main__':
    verify(sys.stdin)
