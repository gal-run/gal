"""One form for everything that can be configured, and the loop that runs it. Python's standard library only.

    item = when, on, then       layer = a list of items       configuration = a list of layers, the highest rank first

Everything that happens is an event: {"by": WHO, "do": EFFECT, "target": PLACE, "text": TEXT, "allowed": YES OR NO, "result": TEXT}. The history is the list of all events, and it is also the receipt.
What an item says on an action stands apart under "said", so that no pattern takes it for a result.

    when   what is true of the history. Left out: always
               after     some allowed event was like this pattern
               just      the last allowed event of somebody other than the harness is like this pattern, or one of the harness since then. The first of all is
                         {"by": "harness", "do": "start"}
               events    there are at least so many events
               program   a program says yes
    on     a pattern of the action that is about to happen: by (left out: "model"), effect, target. Left out: the item acts before the model answers
    then   one of five words, and each works in both places
                         before the model answers                                      on an action
               say       TEXT goes in                                                  TEXT goes back with the result
               set       {NAME: VALUE} for the model                                   {NAME: VALUE} for whoever performs it
               replace   [FIND, WITH] in what goes in                                  [FIND, WITH] in the text of the action
               perform   NAME runs now, once for each event that calls it              NAME performs it, and not the world
               decide    "allow", "ask", "deny": does the loop go on?                  "allow", "ask", "deny": does it happen?

A pattern can have by, effect, target (a path pattern) and result (a text pattern). A value can also be {"program": NAME}. Programs belong to whoever runs the loop: a configuration can name one, and can't bring one.
Every layer can speak and restrict: say, ask and deny. The strictest wins. Everything else only the first layer can do. To trust a project or a plugin is to put its items into the first layer.
What the model does is refused until the first layer allows it. What a person does is allowed until somebody refuses it.
A word that this loop doesn't know never makes anything looser, and `left_out` names it.
"""
import fnmatch, json, posixpath, re

STRICT, WORDS = ("allow", "ask", "deny"), {"say", "set", "replace", "perform", "decide"}
PARTS, WHEN, ON, PATTERN = {"when", "on", "then"}, {"after", "just", "events", "program"}, {"by", "effect", "target"}, {"by", "effect", "target", "result"}
START = {"by": "harness", "do": "start", "allowed": True, "result": ""}
nobody = lambda event: False


def place(target):
    """One name for each place: a, /a, ./a and b/../a are the same."""
    return posixpath.normpath("/" + target.lstrip("/"))[1:]


def all_of(parts):
    """False if one part is false, None if one can't be known, else True."""
    return False if False in parts else None if None in parts else True


def value(v, programs, *facts):
    """The value itself, or what its program makes of the facts. None if there is no such program or if it fails."""
    if not (isinstance(v, dict) and v.keys() == {"program"}): return v
    try: return programs[v["program"]](*facts)
    except Exception: return None


def like(pattern, event):
    """Is the event like the pattern? None if that can't be known, as for a target that an action should have and doesn't name."""
    unknown = pattern.keys() - PATTERN or "result" in pattern and "result" not in event or "target" in pattern and "target" not in event and event["by"] != "harness" and event.get("do") not in ("say", "prompt")
    parts = [None] if unknown else []
    if "by" in pattern: parts.append(pattern["by"] == event["by"])
    if "effect" in pattern: parts.append(pattern["effect"] == event.get("do"))
    if "target" in pattern and not (unknown and "target" not in event): parts.append("target" in event and fnmatch.fnmatchcase(event["target"], place(pattern["target"])))
    if "result" in pattern and "result" in event: parts.append(bool(re.search(pattern["result"], event["result"])))
    return all_of(parts)


def one_like(pattern, events):
    """Is one of the events like the pattern? None if that can't be known."""
    found = [like(pattern, e) for e in events]; return True if True in found else None if None in found else False


def applies(item, programs, history, event=None):
    """Does the item apply here? None if that can't be known."""
    when = item.get("when", {}); allowed = [e for e in history if e["allowed"]]; parts = [None] if item.keys() - PARTS or when.keys() - WHEN else []
    if "after" in when: parts.append(one_like(when["after"], allowed))
    if "just" in when: events = [START] + allowed; last = max(n for n, e in enumerate(events) if n == 0 or e["by"] != "harness"); parts.append(one_like(when["just"], events[last:]))
    if "events" in when: parts.append(len(history) >= when["events"])
    if "program" in when: yes = value({"program": when["program"]}, programs, history, event); parts.append(yes if isinstance(yes, bool) else None)
    if "on" in item: parts.append(like({"by": "model", **item["on"]}, event))
    return all_of(parts)


def follow(items, word, programs, history, event=None):
    """The values of this word in the items that surely apply."""
    return [value(i["then"][word], programs, history, event) for i in items if i.get("then", {}).keys() == {word} and applies(i, programs, history, event)]


def change(text, new): return new if isinstance(new, str) else re.sub(new[0], new[1], text)


def decide(items, programs, history, event, named):
    """The strictest decision of all items that may apply. `items` are pairs of a rank and an item."""
    votes = ["allow"]
    for rank, i in items:
        sure, then = applies(i, programs, history, event), i.get("then", {})
        if sure is False or then.keys() == {"say"} or sure and len(then) == 1 and then.keys() <= WORDS - {"decide"}: continue
        said = value(then["decide"], programs, history, event) if then.keys() == {"decide"} else "deny"
        votes.append(said if said in STRICT else "deny"); named = named or rank == 0 and sure is True
    return max(votes, key=STRICT.index) if named else "deny"


def goes_in(layers, history, programs={}):
    """The first function: what the model receives, its text and its settings. The text is None if a change that has to be made can't be made."""
    before = [i for layer in layers for i in layer if "on" not in i]; mine = [i for i in layers[0] if "on" not in i]; settings = {}
    doubtful = [value(i["then"]["say"], programs, history, None) for i in before if i.get("then", {}).keys() == {"say"} and applies(i, programs, history) is not False]  # better one text too many than one that is lost
    shown = [e if e["allowed"] or e["by"] == "model" else {k: v for k, v in e.items() if k != "text"} for e in history]  # a prompt that was refused doesn't reach the model
    text = "\n\n".join([t for t in doubtful if isinstance(t, str)] + [json.dumps(e) for e in shown])
    for i in mine:
        if "replace" in i.get("then", {}) and applies(i, programs, history) is not False:
            new = (follow([i], "replace", programs, history) or [None])[0]
            if new is None: return None, settings
            text = change(text, new)
    for some in follow(mine, "set", programs, history):
        for name, v in some.items(): settings.setdefault(name, value(v, programs, history, None))
    return text, settings


def happens(layers, history, by, action, world, person=nobody, programs={}):
    """The second function: what becomes of an action, whoever does it. It returns the event."""
    event = {"by": by, **{k: str(action[k]) for k in ("do", "target", "text") if k in action}}
    if "target" in event: event["target"] = place(event["target"])
    ranked = [(rank, i) for rank, layer in enumerate(layers) for i in layer if "on" in i]; mine = [i for rank, i in ranked if rank == 0]
    def said(): texts = [t for t in follow([i for _, i in ranked], "say", programs, history, event) if isinstance(t, str)]; return {"said": texts} if texts else {}
    refused = lambda: {**event, "allowed": False, "result": "refused", **said()}
    for i in mine:  # changes come first, so that the rules and the person decide on what will happen
        for new in follow([i], "replace", programs, history, event):
            if new is None: return refused()
            event = {**event, "text": change(event.get("text", ""), new)}
    decision = decide(ranked, programs, history, event, by != "model")
    if decision == "deny" or decision == "ask" and not person(event): return refused()
    settings = {k: v for some in reversed(follow(mine, "set", programs, history, event)) for k, v in some.items()}; who = follow(mine, "perform", programs, history, event)
    result = value({"program": who[0]}, programs, history, event, settings) if who else "" if event.get("do") in ("say", "load") else world(event, settings)
    return {**event, "allowed": True, "result": str("failed" if result is None else result), **said()}


def run(layers, model, world, prompts, person=nobody, programs={}, most=100):
    """The loop, for one or more prompts of a person. It goes on until the model has said something, a layer says no, or the most events that its runner gives it."""
    history = []; before = [(rank, i) for rank, layer in enumerate(layers) for i in layer if "on" not in i]; called = set()
    def harness():  # what starts by itself, once for each event that calls it
        at = sum(e["allowed"] and e["by"] != "harness" for e in history)
        for n, (rank, i) in enumerate(before):
            if rank == 0 and i.get("then", {}).keys() == {"perform"} and (at, n) not in called and applies(i, programs, history):
                called.add((at, n)); result = value({"program": i["then"]["perform"]}, programs, history, None, {}); new.append({"by": "harness", "do": i["then"]["perform"], "allowed": True, "result": str("failed" if result is None else result)})
    for prompt in [prompts] if isinstance(prompts, str) else prompts:
        new = []; harness(); history += new; history.append(happens(layers, history, "person", {"do": "prompt", "text": prompt}, lambda event, settings: "", person, programs))
        if not history[-1]["allowed"]: continue
        while len(history) < most:
            new = []; harness(); history += new; go = decide(before, programs, history, None, True)
            if go == "deny" or go == "ask" and not person(None): return history
            text, settings = goes_in(layers, history, programs)
            if text is None: return history + [{"by": "harness", "do": "withhold", "allowed": False, "result": "refused"}]
            history.append(happens(layers, history, "model", model(text, settings), world, person, programs))
            if history[-1].get("do") == "say" and history[-1]["allowed"]: break
    return history


def left_out(layers):
    """The items that this loop can't follow, each with the reason, so that nothing is lost in silence."""
    for rank, layer in enumerate(layers):
        for i in layer:
            when, then = i.get("when", {}), i.get("then", {}); words = i.keys() - PARTS | when.keys() - WHEN | i.get("on", {}).keys() - ON | when.get("after", {}).keys() - PATTERN | when.get("just", {}).keys() - PATTERN | then.keys() - WORDS
            if words: yield i, "unknown: " + ", ".join(sorted(words))
            elif len(then) != 1: yield i, "needs exactly one word in then"
            elif rank and "say" not in then and then.get("decide") not in ("ask", "deny"): yield i, "only the first layer can do that"
