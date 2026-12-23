# Amendment 2. Who sorted the names, and a second sorter

*Written on 23 December 2026, after the results of this study and before the second sorter was asked.*

## What was wrong

The protocol and the README said that one person sorted the 1,021 names. No person did. An AI agent, Claude Opus 5.6 in Claude Code, read the names and wrote the patterns in [study/sort.py](study/sort.py), and nobody has checked every name. The same agent had helped to write the theory that says which kinds there are. So the claim "no name needed another kind" rested on somebody who expected it.

## What we do

A model of another firm, GPT-6.3 Astra in Codex 0.179.0, sorts all names again ([study/second.py](study/second.py)). It gets the names in a random order, the systems that use each name, and the five questions of the protocol in the same order. It isn't told what we found, what the kinds are for, or that there is a theory. It has a sixth answer: *none of these*, for a name that changes what an agent does and that fits no kind.

## What we report

- how many names both put into the same kind, and Cohen's kappa
- the same for the question that the form depends on: does the name need a word in the form (rule, event), or not (given, worked out, label)?
- every name that got the sixth answer, with our judgement of it, printed in full

**Expected.** A kappa of at least 0.6 for both, and no name with the sixth answer that holds up. **What would refute the claim:** a name with the sixth answer that changes what an agent does and that none of the three words can say. If the kappa is under 0.6, the counts for each kind are one sorter's opinion, and we say so wherever they stand.

**What it can't show.** Both sorters are language models, and they can share a mistake. Only the names are compared, without their documentation.
