"""Policy and typed, bounded arithmetic program search. Only fitting data may construct a signal."""
from __future__ import annotations

import functools
import importlib.util
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("table", HERE / "table.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
T, F = L.T, L.F
ARMS, WIDTH = L.ORDER, len(L.FEATURES)
SEEDS = tuple(range(32))
SLOTS, STEPS, CHOICES, ANCHORS = 32, 8, 8, 8
PROGRAMS = ("recursive", "independent", "fresh")
METHODS = PROGRAMS + ("direct", "random_walk")
TERMS = ("gain", "cover", "step", "way", "noise", "one")
OPS = ("add", "sub", "mul", "min", "max")
HEIGHT = 4
START = "gain"
BOUND = 1024


def rng(*tags):
    return random.Random(int(F.order(T.canonical(tags)),16))


def observations(rows):
    # Tie order does not depend on any response. No outcome is carried into this pair.
    return (tuple(L.observe(r) for r in rows),
            tuple(F.order("tie/" + r["task"]) for r in rows))


def anchor(arm="probe"):
    return tuple(int(j == 1)*2 + int(j == 0 and choice == arm and arm != "probe")
                 for choice in ARMS for j in range(WIDTH))


def rank(w, obs):
    matrix, tie = obs
    if len(w) != WIDTH*len(ARMS):
        raise ValueError("unrecognized policy")
    values = []
    for i, x in enumerate(matrix):
        active = [j for j,v in enumerate(x) if v]
        scores = [sum(w[k*WIDTH+j] for j in active) for k in range(3)]
        best = max(scores)
        values.append((-best, tie[i], i, ARMS[scores.index(best)]))
    return [(i,a) for _,_,i,a in sorted(values)]


def decisions(w, obs, limit=None):
    size = len(obs[0])
    budget = size//2 if limit is None else limit
    assert 0 <= budget <= size
    result = ["start"] * size
    for i,a in rank(w, obs)[:budget]:
        result[i] = a
    return tuple(result)


class Surface:
    """An empirical payoff table. Evaluation counts refer to policy scores, including repeats."""
    def __init__(self, rows, role):
        assert rows and all(r["phase"] == role and r["origin"] == "live" for r in rows)
        if role not in ("fit", "select"):
            raise ValueError("transfer data cannot form a search surface")
        self.role = role
        self.obs = observations(rows)
        self.y = tuple({a:L.utility(r,a) for a in L.ACTIONS} for r in rows)
        self.evals = 0
        self.cache = {}

    def value(self, w):
        self.evals += 1
        if w not in self.cache:
            self.cache[w] = sum(y[a] for y,a in zip(self.y, decisions(w,self.obs), strict=True))
        return self.cache[w]


def trunc(x, y):
    return (1 if x >= 0 else -1) * (abs(x)//y)


def statistics(train):
    if train.role != "fit":
        raise ValueError("fitting labels required")
    xs = train.obs[0]
    result = []
    for arm in ARMS:
        for j in range(WIDTH):
            total = sum(x[j] for x in xs)
            gain = sum(x[j]*(y[arm]-y["start"]) for x,y in zip(xs,train.y,strict=True))
            # Shrunk empirical advantage and prevalence. The signal is a marginal heuristic.
            result.append((trunc(8*gain,total+1), (16*total)//len(xs)))
    return tuple(result)


def change(w, edit):
    j, d = edit
    return w[:j]+(w[j]+d,)+w[j+1:]


def bank(stats, randomizer):
    steps = []
    for _ in range(STEPS):
        options = []
        for _ in range(CHOICES):
            j = randomizer.randrange(len(stats))
            d = randomizer.choice((-4,-2,-1,1,2,4))
            sign = (1 if d>0 else -1)
            gain, support = stats[j]
            descriptors = (sign*gain*8, support*8, abs(d)*32, sign*128, randomizer.randint(-128,128), 64)
            options.append(((j,d), descriptors))
        steps.append(tuple(options))
    return tuple(steps)


def apply_op(op,x,y):
    if op == "add":
        v = x+y
    elif op == "sub":
        v = x-y
    elif op == "mul":
        v = trunc(x*y,64)
    elif op == "min":
        v = min(x,y)
    elif op == "max":
        v = max(x,y)
    else:
        raise ValueError("operator")
    return max(-BOUND,min(BOUND,v))


def evaluate(expr, x):
    if isinstance(expr,str):
        return x[TERMS.index(expr)]
    op, left, right = expr
    return apply_op(op,evaluate(left,x),evaluate(right,x))


def height(expr):
    return 0 if isinstance(expr,str) else 1+max(height(expr[1]),height(expr[2]))


def nodes(expr):
    return 1 if isinstance(expr,str) else 1+nodes(expr[1])+nodes(expr[2])


def generate(g, depth, root=False):
    if depth == 0 or (not root and g.random() < 0.40):
        return g.choice(TERMS)
    return (g.choice(OPS), generate(g,depth-1), generate(g,depth-1))


def addresses(expr, pos=()):
    yield pos
    if not isinstance(expr,str):
        yield from addresses(expr[1],pos+(1,))
        yield from addresses(expr[2],pos+(2,))


def lookup(expr, path):
    for direction in path:
        expr = expr[direction]
    return expr


def splice(expr, path, subtree):
    if not path:
        return subtree
    side = path[0]
    items = list(expr)
    items[side] = splice(items[side],path[1:],subtree)
    return tuple(items)


def prune(expr, space):
    if isinstance(expr,str):
        return expr
    if not space:
        return prune(expr[1],0)
    return expr[0],prune(expr[1],space-1),prune(expr[2],space-1)


def instructions(g):
    """Draw independently of the parent, so matched seeds have identical rewrite instructions."""
    return (g.randrange(2**24), g.randrange(4), g.randrange(2**24), g.choice(OPS),
            1+g.randrange(2), generate(g,g.choice((0,1,2)),root=True),g.randint(-128,128))


def rewrite(parent, script):
    a, action, b, op, side, sub, _ = script
    ps = tuple(addresses(parent))
    path = ps[(a*len(ps))//(2**24)]
    old = lookup(parent,path)
    if action == 0:
        child = sub
    elif action == 1:
        child = (op,old,sub) if side == 1 else (op,sub,old)
    elif action == 2:
        child = old[side] if not isinstance(old,str) else sub
    else:
        other = lookup(parent,ps[(b*len(ps))//(2**24)])
        child = (op,old,other) if side == 1 else (op,other,old)
    new = splice(parent, path, prune(child, HEIGHT-len(path)))
    assert height(new) <= HEIGHT
    return new


def choose(program, menus):
    return tuple(max(range(len(options)), key=lambda i: evaluate(program, options[i][1])) for options in menus)


def experiment(train, w, menus, choices):
    value = train.value(w)
    success = 0
    path = [value]
    for row,i in zip(menus,choices,strict=True):
        trial = change(w,row[i][0])
        score = train.value(trial)
        if score >= value:
            w, value = trial, score
            success += 1
        path.append(value)
    return w,value,success,path


def descriptors(menus, parent, initial, candidate, profile, noise):
    old, new = nodes(parent), nodes(candidate)
    # The unrounded sum is exact because each menu gain is a multiple of eight.
    g = sum(row[c][1][0] for row,c in zip(menus,profile,strict=True))//STEPS
    swapped = sum(a!=b for a,b in zip(initial,profile,strict=True))
    return (g,swapped*16,min(128,16*abs(new-old)),128*((new>old)-(new<old)),noise,64)


def offer(parent, menus, scripts, draw, mode, evaluate_profile):
    old = evaluate_profile(parent)
    kids = [rewrite(parent,script) for script in scripts]
    profiles = [evaluate_profile(k) for k in kids]
    vectors = [descriptors(menus,parent,old,k,p,s[-1]) for k,p,s in zip(kids,profiles,scripts,strict=True)]
    # Compute both rankings in both arms. Only the chosen program gets a rollout.
    merit = [evaluate(parent,vec) for vec in vectors]
    best = merit.index(max(merit))
    picked = best if mode == "recursive" else draw
    if mode not in ("recursive","independent"):
        raise ValueError("chooser")
    parent_mean = descriptors(menus,parent,old,parent,old,0)[0]
    gaps = [parent_mean-x[0] for x in vectors]
    if parent == "gain":
        assert all(d>=0 for d in gaps) and gaps[best] == min(gaps)
        assert all(d==0 or x[1]>0 for x,d in zip(vectors,gaps,strict=True))
    ties = sum(sum(b[1][0] == max(z[1][0] for z in row) for b in row) > 1 for row in menus)
    if parent == "gain" and not ties and old in profiles:
        assert profiles[best] == old
    details = dict(tied_maxima=ties,best=best,draw=draw,picked=picked,distinct=len(set(kids)),behaviors=len(set(profiles)),
                   same=profiles[picked]==old,changed=kids[picked]!=parent,
                   gap=gaps[picked],choice_gap=gaps[best],draw_gap=gaps[draw],
                   exact_copy=any(p==old for p in profiles),identical_tree=any(k==parent for k in kids),
                   parent_gain=parent=="gain", scripts=T.digest(scripts), menu=T.digest(kids),
                   disagreement=vectors[picked][1]//16,chosen_score=merit[picked])
    return kids[picked],profiles[picked],details


def choose_best(entries):
    return max(range(len(entries)),key=lambda i:(entries[i]["select"],entries[i]["fit"],-i))


def search(seed, mode, train, dev):
    assert mode in METHODS and train.role=="fit" and dev.role=="select"
    stats = statistics(train)
    g = rng("neighbors",seed)
    menus = bank(stats,rng("menus",seed,0))
    profiles = functools.lru_cache(maxsize=None)(lambda x:choose(x,menus))
    parent, value, w = START,None,anchor()
    entries = []
    f0, d0 = train.evals,dev.evals
    for slot in range(SLOTS):
        meta = {}
        if slot == 0 or mode in ("direct","random_walk"):
            if slot:
                menus = bank(stats,rng("menus",seed,slot))
            program = "noise" if mode == "random_walk" and slot else START
            moves = choose(program,menus)
        elif mode == "fresh":
            program = generate(rng("fresh",seed,slot),HEIGHT,root=True)
            moves = profiles(program)
        else:
            scripts = tuple(instructions(g) for _ in range(CHOICES))
            draw = g.randrange(CHOICES)
            program,moves,meta = offer(parent,menus,scripts,draw,mode,profiles)
        base = anchor() if mode in PROGRAMS else w
        w,fit,accepted,curve = experiment(train,base,menus,moves)
        adopt = value is None or fit >= value
        if adopt:
            parent,value = program,fit
        entry = dict(seed=seed,method=mode,slot=slot,rule=program,profile=moves,fit=fit,
                     select=dev.value(w),adopt=adopt,steps=accepted,curve=curve,offer=meta,policy=w)
        entries.append(entry)
    assert train.evals-f0 == SLOTS*(STEPS+1) and dev.evals-d0 == SLOTS
    selected = entries[choose_best(entries)]
    return {k:selected[k] for k in ("slot","rule","policy","fit","select")}, entries


def fresh_tests(seed, train, fitted):
    stats = statistics(train)
    records = []
    for rep in range(ANCHORS):
        g = rng("anchor",seed,rep)
        init = anchor()
        for _ in range(6):
            init = change(init,(g.randrange(len(init)),g.choice((-2,-1,1,2))))
        menus = bank(stats,rng("new",seed,rep))
        path = {"untouched":dict(policy=init,fit=train.value(init))}
        for mode in ("original",)+PROGRAMS:
            rule = START if mode=="original" else fitted[mode]["rule"]
            moves = choose(rule,menus)
            w,score,hits,curve = experiment(train,init,menus,moves)
            path[mode] = dict(policy=w,fit=score,profile=moves,steps=hits,curve=curve)
        records.append(path)
    return records


def fit_seed(seed, fit, select):
    train,dev = Surface(fit,"fit"),Surface(select,"select")
    winners,traces = {},{}
    for mode in METHODS:
        winners[mode],traces[mode] = search(seed,mode,train,dev)
    for a,b in zip(traces["recursive"][1:],traces["independent"][1:],strict=True):
        assert a["offer"]["scripts"] == b["offer"]["scripts"]
        assert a["offer"]["draw"] == b["offer"]["draw"]
    assert traces["recursive"][1]["offer"]["menu"] == traces["independent"][1]["offer"]["menu"]
    assert len({traces[m][0]["policy"] for m in METHODS}) == 1
    return dict(seed=seed,chosen=winners,anchors=fresh_tests(seed,train,winners)),traces


def constants(fit, select):
    tr,dv = Surface(fit,"fit"),Surface(select,"select")
    fixed = [dict(arm=a,policy=anchor(a),fit=tr.value(anchor(a)),select=dv.value(anchor(a))) for a in ARMS]
    return dict(chosen=ARMS[choose_best(fixed)],all=fixed)
