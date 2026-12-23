#!/usr/bin/env python3
"""The large numbers of the theory, from its formulas: python3 study/scale_up.py data/scale-up.json     Nothing is measured here, everything is calculated from the numbers at the top."""
import json, math, sys
VOCABULARY, CONTEXT, ANSWER, OUTCOME = 200_000, 1_000_000, 100, 1000  # words in a model's list; tokens in a context, in an answer, and in what comes of it
token = math.log2(VOCABULARY); log2_X, log2_O, log2_S = CONTEXT * token, ANSWER * token, OUTCOME * token


def digits(n):
    """How many configurations there are for n steps, as the number of digits of the number of digits: log2 of the count is T * (log2 X + O * log2 S), and T is about O^(n-1)."""
    log10_T = (n - 1) * log2_O * math.log10(2); log10_inside = max(math.log10(log2_X), log2_O * math.log10(2) + math.log10(log2_S)); return log10_T + log10_inside
def chance(m, tries): return min(1.0, tries * 2.0 ** -m)


r = {"assumed": {"vocabulary": VOCABULARY, "tokens in a context": CONTEXT, "tokens in an answer": ANSWER, "tokens in an outcome": OUTCOME}, "bits that a context can hold": round(log2_X), "bits of a file with 1 MB": 8 * 10 ** 6,
     "digits of the number of bits that name one configuration": {str(n): round(digits(n)) for n in (1, 2, 10)},
     "agents needed for a certain hit with m bits missing": {str(m): 2 ** m for m in (1, 2, 4, 10, 20, 30)}, "the best chance with 10 bits missing": {str(n): chance(10, n) for n in (1, 10, 100, 1000)},
     "controls of 3 decisions with k conditions and a patterns, digits": {f"{k}, {a}": math.floor(2 ** k * 2 ** a * math.log10(3)) + 1 for k, a in ((0, 1), (0, 5), (3, 5), (5, 5))},
     "messages between n agents if each talks to each": {str(n): n * (n - 1) // 2 for n in (2, 10, 100, 1000)}}
print(json.dumps(r, indent=1))
if sys.argv[1:]: open(sys.argv[1], "w").write(json.dumps(r, indent=1) + "\n")
