#!/usr/bin/env python3
"""A second coder answers question 1 of PROTOCOL.md for every field: python3 study/second.py WITH-TEXT.json data/second.json     WITH-TEXT comes from fields.py. Needs Claude Code, signed in."""
import concurrent.futures as cf, json, random, subprocess, sys, tempfile
MODEL = "claude-sonnet-5-6"
RULES = """Each line below is one field or one file of the configuration of a coding agent: a number, the kind of file, the name, and the first words of its documentation.
Give each one exactly one class:
run     it changes what goes into the model, or what comes of an action (whether it happens, what it is, who does it), now or later in the session. This includes rules about the actions of a person or of another program, and tools that become available
layers  it says which configuration files, plugins, servers or sources count at all, or which of them wins
runner  it is about the program itself: how it is started, signed in, updated, billed, where it keeps its files, or how it reaches its services
person  only a person sees or hears a difference, on the screen or in a notification
label   a name, a licence, a link or a comment that nothing acts on
gone    the documentation says that it is deprecated, removed or has no effect
Answer with one JSON object and nothing else: every number as a key, and the class as its value.

"""


def ask(batch):
    text = RULES + "\n".join(f"{i} | {f['kind']} | {f['name']} | {f['text']}" for i, f in batch)
    out = subprocess.run(["claude", "-p", text, "--model", MODEL, "--tools", "", "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence", "--output-format", "json"], cwd=tempfile.mkdtemp(prefix="gal-second-"), stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=500).stdout
    d = json.loads(out); d = d[-1] if isinstance(d, list) else d; t = d["result"]; return json.loads(t[t.index("{"):t.rindex("}") + 1])


def main(fields, out):
    f = list(enumerate(json.load(open(fields))["fields"])); random.Random("024 second coder").shuffle(f); size = 102; answers = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for a in ex.map(ask, [f[i:i + size] for i in range(0, len(f), size)]): answers.update(a)
    assert set(answers) == {str(i) for i, _ in f}, len(answers); json.dump({"model": MODEL, "answers": [answers[str(i)] for i in range(len(f))]}, open(out, "w"), indent=0); print(len(answers))


if __name__ == "__main__": main(*sys.argv[1:])
