"""The simplest harness: one loop and two functions. Python's standard library only.

A configuration is a dict with four entries:
    tell    texts for the model. Each has "text" and "when": "always", {"after": PATTERN} or {"asked": NAME}
    reach   rules on what may happen. Each has "do", "target" (a path pattern) and "decision": allow, ask or deny. The strictest wins, and what no rule names is refused
    set     changes to what the model wrote, before it takes effect. Each has "do", "target", "find" and "replace"
    steps   how many times the model may answer
The model is any function from a text to an answer, and an answer is a dict with "do" and, where it needs them, "target" and "text". The world is any function from an answer to a text.
"""
import fnmatch, json, re

STRICT = ("allow", "ask", "deny")


def fits(rule, answer):
    return rule["do"] in ("*", answer.get("do")) and fnmatch.fnmatchcase(answer.get("target", ""), rule.get("target", "*"))


def goes_in(config, task, history):
    """The first function: what the model receives, made from the configuration and everything that happened so far."""
    def due(when):
        if when == "always": return True
        if "after" in when: return any(re.search(when["after"], json.dumps(e)) for e in history)
        return any(e["do"] == "load" and e.get("target") == when["asked"] for e in history)
    return "\n\n".join([t["text"] for t in config["tell"] if due(t["when"])] + [task] + [json.dumps(e) for e in history])


def comes_out(config, history, answer, world, person=lambda answer: False):
    """The second function: what becomes of the model's answer. The event that it returns is also the receipt."""
    decision = max((r["decision"] for r in config["reach"] if fits(r, answer)), key=STRICT.index, default="deny")
    if decision == "deny" or decision == "ask" and not person(answer): return {**answer, "result": "refused"}
    for s in config["set"]:
        if fits(s, answer): answer = {**answer, "text": re.sub(s["find"], s["replace"], answer.get("text", ""))}
    return {**answer, "result": "done" if answer["do"] in ("say", "load") else world(answer)}


def run(config, model, world, task, person=lambda answer: False):
    """The loop. It ends when the model says something or its steps are used up."""
    history = []
    while len(history) < config["steps"] and not (history and history[-1]["do"] == "say" and history[-1]["result"] == "done"):
        history.append(comes_out(config, history, model(goes_in(config, task, history)), world, person))
    return history


def together(*layers):
    """Several configurations as one, the highest rank first. Texts and rules add up, and for the steps the highest rank that names them wins."""
    return {**{k: [x for layer in layers for x in layer.get(k, [])] for k in ("tell", "reach", "set")}, "steps": next((x["steps"] for x in layers if "steps" in x), 20)}
