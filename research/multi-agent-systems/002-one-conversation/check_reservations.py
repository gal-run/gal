"""Compare the slot formula with schedules and with independent finite search."""
from collections import Counter
from pathlib import Path
import csv
import sys
import json

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder))
import study


def prediction(a, b, w, d, t, u, v):
    total = w*t - a - b
    tail = w*(t-d) - b
    excess = max(0, u + v - total, v - tail)
    return (excess + w-1)//w


def can_finish(a, b, w, d, t, u, v, more):
    # Try every possible number of early checks. No slack calculation here.
    return any(x + u <= w*d and a - x + b + v <= w*(t+more-d)
               for x in range(a+1))


def compare(fields, guess):
    a,b,w,d,t,u,v = fields
    assert can_finish(*fields, guess), ('infeasible prediction', fields, guess)
    if guess:
        assert not can_finish(*fields, guess - 1), ('missed earlier finish',fields,guess)


def main():
    count = Counter()
    for text in sys.stdin:
        if text.startswith('case '):
            *fields,more = map(int,text.split()[1:])
            assert prediction(*fields) == more
            compare(fields,more)
            count['lean_cases'] += 1
    assert count['lean_cases'] > 0
    delays = Counter()
    by_width = {}
    with (folder.parent/'001-who-decides/data/2027-01-01.csv').open() as f:
        baseline = list(csv.DictReader(f))
    assert len(baseline)==2200
    for row, record in zip(study.rows(),baseline,strict=True):
        a,b,w,d,t,separate,reserve = row
        assert (a,b,w,d,t)==tuple(int(record[key]) for key in ('independent','dependent','workers','reply','finish'))
        assert t == separate
        assert reserve == t + prediction(a,b,w,d,t,d,0)
        assert int(record['hold']) == t + prediction(a,b,w,d,t,d*w,0)
        delays[reserve-t] += 1
        count['hold_ties'] += int(record['hold'])==t
        group = by_width.setdefault(w,[0,0,0,0])
        group[0]+=1
        group[1]+=separate==t
        group[2]+=reserve==t
        group[3]+=int(record['hold'])==t
        for u in range(w*d+1):
            for v in range(w*(t-d)+1):
                extra = prediction(a,b,w,d,t,u,v)
                compare((a,b,w,d,t,u,v), extra)
                count['pairs']+=1
                count['on_time']+=extra==0
                count['late']+=extra>0
                count['missed_by_total_alone']+=extra>0 and u+v<=w*t-a-b
                count['exact_total_only']+=u+v==w*t-a-b and extra==0
                count['exact_tail_only']+=v==w*(t-d)-b and extra==0
    assert prediction(3,4,2,2,4,1,0)==0
    assert prediction(3,4,2,2,4,0,1)==1
    assert prediction(5,5,2,4,7,4,0)==0
    assert prediction(6,5,2,4,7,4,0)==1
    print(json.dumps(dict(counts=count,delays=delays,by_width=by_width),sort_keys=True,indent=2))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    main()
