# SPDX-License-Identifier: Apache-2.0
"""Replay the release example, §§ 1–4. Only labels move. No model, installs or network."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from team import Policy, Question, Queue, decisions


def load(name, folder):
    spec = spec_from_file_location(name, root / folder / 'study.py')
    study = module_from_spec(spec)
    spec.loader.exec_module(study)
    return study


manual = ('Spelling', 'Links', 'Figures')
tests = ('Install', 'Launch', 'Upgrade', 'Remove')
scope = 'example release'


def requests(exception=False):
    # Collect the requests for information before the clock starts.
    # These are questions about tests. No dependent test has yet been admitted.
    inbox = Queue(scope, Policy(2, 3))
    inbox.register(tests)
    for index, title in enumerate(tests):
        agent = ('A', 'B')[index % 2]
        assert inbox.take(agent) == title
        facts = 'Customer system' if exception and title == 'Upgrade' else 'Release system'
        options = ('Linux', 'Windows')
        q = Question('Which system?', facts, options[index % 2], options)
        assert inbox.finish(agent, title, question=q) == 'needs_input'
    state = inbox.inspect()
    assert not state['claims']
    assert len(state['questions']) == 1 + int(exception)
    return state['questions']


def permitted(groups, *, silence=False, refused=False):
    group = next(g for g in groups if g['facts'] == 'Release system')
    answer = dict(scope=scope, id=group['id'], refused=refused,
                  answer=None if refused else 'Linux')
    # This flag is an assumption for the example. There is no human interaction.
    return decisions(scope, groups, [] if silence else [answer], from_lead=True)


def replay(*, reserve=0, away=None, delay=2):
    groups = requests()
    assert set(permitted(groups, silence=True).values()) == {'waiting'}
    tasks = Queue(scope, Policy(2, 2))
    tasks.register(manual)
    trace = []
    for r in range(1, 10):
        if r == delay + 1:
            status = permitted(groups)
            tasks.register(t for t in tests if status[t] == 'ready')
        claimed = {}
        # Give B first choice in rounds 2 and 5 to match the drawing.
        for agent in ('BA' if r in (2, 5) else 'AB'):
            if (r == away and agent == 'A') or (r <= delay and agent in 'AB'[:reserve]):
                claimed[agent] = 'Away' if r == away else 'Held'
            else:
                claimed[agent] = tasks.take(agent) or 'Idle'
        trace.append((claimed['A'], claimed['B']))
        for agent, job in claimed.items():
            if job in manual + tests:
                assert job in manual or r > delay
                assert tasks.finish(agent, job) == 'done'
        if all(tasks.inspect()['tasks'].get(job) == 'done' for job in manual + tests):
            break
    assert sorted(job for pair in trace for job in pair if job in manual + tests) == sorted(manual + tests)
    return trace


def main():
    early = load('early', '001-who-decides')
    separate = load('separate', '002-one-conversation')
    inputs = (3, 4, 2, 2)
    assert set(permitted(requests(), refused=True).values()) == {'refused'}
    assert permitted(requests(True)) == {name: ('waiting' if name == 'Upgrade' else 'ready')
                                         for name in tests}
    print('Four common requests, one answer. Changed facts leave Upgrade waiting.')
    for title, options, expected in [
        ('Keep working', {}, 4), ('Hold one', dict(reserve=1), 5),
        ('Hold all', dict(reserve=2), 6), ('Figure 1 above', dict(away=2), 4),
        ('Figure 1 below', dict(away=4), 5), ('Earlier reply', dict(away=4, delay=1), 4)
    ]:
        trace = replay(**options)
        assert len(trace) == expected
        if 'away' not in options:
            reserve = options.get('reserve', 0)
            if reserve != 1:
                raw = early.schedule(*inputs, hold=reserve == 2)
                assert early.check(raw, *inputs, hold=reserve == 2) == expected
            if reserve != 2:
                assert separate.finish(*inputs, separate=reserve == 0) == expected
        if title.startswith('Figure 1'):
            assert trace == ([('Spelling','Links'), ('Away','Figures'), ('Install','Launch'),
                              ('Upgrade','Remove')] if options['away'] == 2 else
                             [('Spelling','Links'), ('Idle','Figures'), ('Install','Launch'),
                              ('Away','Upgrade'), ('Idle','Remove')])
        print(f'{title:15} {len(trace)} rounds   ' + '   '.join(f'{a}/{b}' for a,b in trace))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    main()
