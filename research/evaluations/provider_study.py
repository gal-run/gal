"""Study 003. Reproduce with python3 -I provider_study.py /path/to/released/gal."""
import collections
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from transport import GROUPS, run


def measure_views(binary):
    assert subprocess.check_output([binary, '--version'], text=True).strip() == 'gal 0.10.0'
    rows = json.loads((HERE / 'data/placement-20261230.json').read_text())['cases']
    report = {}
    for view, files in GROUPS.items():
        groups = collections.defaultdict(list)
        for row in rows:
            question, _ = run(binary, row['files'], files)
            groups[question].append(row['truth']['joint'])
        report[view] = sum(min(labels.count('flag'), labels.count('clear')) for labels in groups.values())
    return report


def observe(root):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root).decode().strip()
    def commit():
        git('-c', 'user.name=Study', '-c', 'user.email=study@example.invalid', 'commit', '-qm', 'snapshot')
        return git('rev-parse', 'HEAD')
    git('init', '-q', '-b', 'main')
    path = root / 'binding'
    (root / 'model').write_text('apply(callback)')
    path.write_text('old')
    git('add', '.')
    base = commit()
    path.write_text('write')
    git('add', 'binding')
    path.write_text('calculate')
    saved = path.read_text()
    staged = git('write-tree')
    head = commit()
    git('add', 'binding')
    tip = commit()
    path.unlink()
    assert not path.exists() and git('show', head + ':model') == git('show', base + ':model')
    assert git('diff', '--name-only', base, head) == 'binding'
    assert git('show', base + ':binding') == 'old'
    assert git('show', tip + ':binding') == 'calculate'
    assert staged == git('rev-parse', head + '^{tree}')
    by_stage = {'manual': saved, 'agent-finish': saved,
                'pre-commit': git('show', staged + ':binding')}
    for stage in ['pre-push', 'ci', 'pull-request', 'scheduled']:
        by_stage[stage] = git('show', head + ':binding')
    assert set(list(by_stage.values())[2:]) == {'write'}
    return by_stage


def compare(stages):
    # These are design counts. Neither provider is contacted.
    pairs = [(provider, stage) for provider in ('own', 'hosted') for stage in stages]
    return dict(choices=len(pairs), submitting_per_reader=len(pairs)*2, reusing_record=len(pairs))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as directory:
        stages = observe(Path(directory))
    print(json.dumps(dict(minimum_errors=measure_views(str(Path(sys.argv[1]).resolve())),
                          selection=stages, design=compare(stages),
                          protocol=hashlib.sha256((HERE / 'PROVIDERS.md').read_bytes()).hexdigest()),
                     indent=2, sort_keys=True))
