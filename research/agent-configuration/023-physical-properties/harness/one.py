"""The simplest harness, and one form for everything that can be configured. Python's standard library only.

A configuration is a list of layers, the highest rank first. A layer is a list of items, and an item has three parts:

    when   what has happened before. Left out: always
               after     an allowed event like this: {"effect": NAME, "target": PATH PATTERN, "result": TEXT PATTERN}
               events    at least so many events
               program   a program says yes
    on     the action that it is about: {"effect": NAME, "target": PATH PATTERN}, and {} is every action. Left out: the item acts before the model answers
    then   one of these. Without "on":  say TEXT, set {NAME: VALUE}, stop true
                         With "on":     decide "allow", "ask" or "deny", replace [FIND, WITH], perform NAME

A value can also be {"program": NAME}, and then it is computed. Programs belong to whoever runs the harness: a configuration can name one, and can't bring one.
Only the first layer can allow or perform. Every layer can ask and deny, and the strictest wins. What the first layer doesn't name is refused.
A word that this harness doesn't know never makes anything looser, and `left_out` names it.

The model is any function from a text and settings to an answer, a dict with "do" and, where it needs them, "target" and "text". The world is any function from an answer to a text. It gets every
target as one path below its own root. A world with links in it has to follow them itself.
"""
import fnmatch, json, posixpath, re

STRICT = ("allow", "ask", "deny")
PARTS, WHEN, ON, AFTER = {"when", "on", "then"}, {"after", "events", "program"}, {"effect", "target"}, {"effect", "target", "result"}
BEFORE, ACTION = {"say", "set", "stop"}, {"decide", "replace", "perform"}
nobody = lambda answer: False


def place(target):
    """One name for each place: a, /a, ./a and b/../a are the same."""
    return posixpath.normpath("/" + target.lstrip("/"))[1:]


def value(v, programs, *facts):
    """The value itself, or what its program makes of the facts. None if there is no such program or if it fails."""
    if not (isinstance(v, dict) and v.keys() == {"program"}): return v
    try: return programs[v["program"]](*facts)
    except Exception: return None


def matches(pattern, event):
    """Does the pattern name this event? None if that can't be known."""
    parts = [None] if pattern.keys() - AFTER or "result" in pattern and "result" not in event else []
    if "effect" in pattern: parts.append(pattern["effect"] == event.get("do"))
    if "target" in pattern: parts.append(fnmatch.fnmatchcase(event.get("target", ""), place(pattern["target"])))
    if "result" in pattern and "result" in event: parts.append(bool(re.search(pattern["result"], event["result"])))
    return False if False in parts else None if None in parts else True


def applies(item, programs, history, answer=None):
    """Does the item apply here? None if that can't be known."""
    when = item.get("when", {}); parts = [None] if item.keys() - PARTS or when.keys() - WHEN else []
    if "after" in when: past = [matches(when["after"], e) for e in history if e["allowed"]]; parts.append(True if True in past else None if None in past else False)
    if "events" in when: parts.append(len(history) >= when["events"])
    if "program" in when: yes = value({"program": when["program"]}, programs, history, answer); parts.append(yes if isinstance(yes, bool) else None)
    if "on" in item: parts.append(matches(item["on"], answer))
    return False if False in parts else None if None in parts else True


def goes_in(layers, task, history, programs={}):
    """The first function: what the model receives, its text and its settings."""
    texts, settings = [], {}
    for item in (i for layer in layers for i in layer if "on" not in i):
        sure, then = applies(item, programs, history), item.get("then", {})
        if sure is not False and "say" in then: texts.append(value(then["say"], programs, history))
        if sure:
            for name, v in then.get("set", {}).items(): settings.setdefault(name, value(v, programs, history))
    return "\n\n".join([t for t in texts if isinstance(t, str)] + [task] + [json.dumps(e) for e in history]), settings


def comes_out(layers, history, answer, world, person=nobody, programs={}):
    """The second function: what becomes of the model's answer. The event that it returns is also the receipt."""
    answer = {k: str(answer[k]) for k in ("do", "target", "text") if k in answer}; refused = lambda: {**answer, "allowed": False, "result": "refused"}
    if "target" in answer: answer["target"] = place(answer["target"])
    items = [(rank, i, i.get("then", {})) for rank, layer in enumerate(layers) for i in layer if "on" in i]; named, votes, by = False, [], None
    for _, i, then in items:  # changes come first, so that the rules and the person decide on what will happen
        if then.keys() == {"replace"} and applies(i, programs, history, answer):
            new = value(then["replace"], programs, history, answer)
            if new is None: return refused()
            answer = {**answer, "text": new if isinstance(new, str) else re.sub(new[0], new[1], answer.get("text", ""))}
    for rank, i, then in items:
        sure = applies(i, programs, history, answer)
        if sure is False or sure and then.keys() == {"replace"}: continue
        if sure and then.keys() == {"perform"}: by = by or (None if rank else then["perform"]); continue
        said = value(then["decide"], programs, history, answer) if then.keys() == {"decide"} else "deny"
        if said == "allow" and (rank or not sure): continue
        votes.append(said if said in STRICT else "deny"); named = named or rank == 0 and sure is True
    decision = max(votes, key=STRICT.index) if named else "deny"
    if decision == "deny" or decision == "ask" and not person(answer): return refused()
    result = "done" if answer.get("do") in ("say", "load") else value({"program": by}, programs, history, answer) if by else world(answer)
    return {**answer, "allowed": True, "result": "failed" if result is None else str(result)}


def run(layers, model, world, task, person=nobody, programs={}, most=100):
    """The loop. It ends when the model says something, when an item stops it, or after the most steps that its runner gives it."""
    history = []; ended = lambda: any("on" not in i and "stop" in i.get("then", {}) and applies(i, programs, history) is not False for layer in layers for i in layer)
    while len(history) < most and not ended() and not (history and history[-1].get("do") == "say" and history[-1]["allowed"]):
        history.append(comes_out(layers, history, model(*goes_in(layers, task, history, programs)), world, person, programs))
    return history


def left_out(layers):
    """The items that this harness can't follow, each with the reason, so that nothing is lost in silence."""
    for rank, layer in enumerate(layers):
        for i in layer:
            when, then = i.get("when", {}), i.get("then", {})
            words = i.keys() - PARTS | when.keys() - WHEN | i.get("on", {}).keys() - ON | when.get("after", {}).keys() - AFTER | then.keys() - (ACTION if "on" in i else BEFORE)
            if words: yield i, "unknown: " + ", ".join(sorted(words))
            elif len(then) != 1: yield i, "needs exactly one word in then"
            elif rank and ("perform" in then or then.get("decide") == "allow"): yield i, "only the first layer can do that"
