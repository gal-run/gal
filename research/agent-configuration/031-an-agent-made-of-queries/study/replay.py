"""What real sessions read, and what they would read if each question held what it needs. Counts only; no text is kept.
    replay.py FILE...   one JSON line per session"""
import json, sys
K = 0.28                       # tokens for a letter, only for the parts; the whole comes from what the maker's own numbers say
def size(c): return len(c) if isinstance(c, str) else sum(len(json.dumps(p, ensure_ascii=False)) for p in c) if isinstance(c, list) else 0
def one(path):
    past = turn = record = 0; turn0 = 0; outs = []; did = 0; said = 0; steps = []; seen = set(); opening = None
    n = dict(prompts=0, questions=0, real=0, turns=0, both=0, small=0, s8=0, s16=0, s8s=0, wrote=0, fresh_real=0, compactions=0); largest = 0
    for line in open(path, errors="replace"):
        try: d = json.loads(line)
        except ValueError: continue
        if d.get("isSidechain"): continue
        m = d.get("message") or {}; c = m.get("content"); kind = d.get("type")
        if d.get("isCompactSummary"): steps = []; past = turn = record = 0; outs = []; did = 0; record = size(c); n["compactions"] += 1; continue
        if kind == "user":
            res = [p for p in c if isinstance(p, dict) and p.get("type") == "tool_result"] if isinstance(c, list) else []
            if res:
                for p in res:
                    s = size(p.get("content")); outs.append(s); turn += s
                    if steps: steps[-1][1] += s
            else:
                s = size(c)
                if d.get("isMeta") or said == 0 and turn: turn += s      # a note, or a message in the middle of a turn
                else:
                    record += min(did, 12) * 160 + min(said, 300); past += turn; turn = s; record += min(s, 4000); steps = []; turn0 = max(0, min(s, 60000) - 4000); outs = []; did = 0; said = 0; n["prompts"] += 1
        elif kind == "assistant" and isinstance(c, list):
            u = m.get("usage") or {}; i = m.get("id")
            if u and i not in seen:
                seen.add(i); real = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                if real:
                    if opening is None or real < opening: opening = max(0, real - int(K * (past + turn)))
                    old = sum(s - 160 for s in outs[:max(0, len(outs) - 8)] if s > 1000)
                    a = opening + K * (record + turn); b = opening + K * (record + turn - old); w = min(opening, 4000) + K * (record + turn - old)
                    steps.append([0, 0])
                    for key, chunk, cap in (("s8", 8, 10**9), ("s16", 16, 10**9), ("s8s", 8, 8000)):
                        k = (len(steps) - 1) % chunk + min(3, len(steps) - 1); late = steps[len(steps) - k - 1:]; early = steps[:len(steps) - k - 1]
                        q = min(opening, 4000) + K * (record + turn0 + sum(min(a, 460) for a, _ in early) + sum(a + min(b, cap) for a, b in late))
                        n[key] += min(real, int(q))
                    n["questions"] += 1; n["real"] += real; n["turns"] += min(real, int(a)); n["both"] += min(real, int(b)); n["small"] += min(real, int(w)); n["wrote"] += u.get("output_tokens", 0); largest = max(largest, real)
            for p in c:
                s = len(json.dumps(p, ensure_ascii=False)); turn += s
                if steps: steps[-1][0] += s
                if p.get("type") == "tool_use": did += 1; said = 0
                elif p.get("type") == "text": said = len(p["text"])
    return dict(n, largest=largest, opening=opening)
for f in sys.argv[1:]:
    try: print(json.dumps(one(f)), flush=True)
    except OSError as e: print(json.dumps({"error": str(e)[:60]}))
