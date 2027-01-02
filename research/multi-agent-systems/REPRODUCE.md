# Reproducing Governed Coding Swarm

Draft 0.6.0 · 2 January 2027 · Multi-Agent Systems Research

Use the included directory structure. From the root of the extracted archive the research is under research/multi-agent-systems. The other research directory contains the shared GAL template. The mark comes from logo/logo.svg.

## Calculations

Python 3.12.3 and Lean 4.36.0 were used with the standard libraries. The checks run offline. From the research directory run

~~~sh
sh check.sh
sh 002-one-conversation/check.sh
python3 -IB example.py
sh 003-questions-after-refusal/check.sh
sh 004-one-decision-many-workers/check.sh
sh decision/check.sh
sh 005-many-agents-one-gpu/check.sh
~~~

The first command checks admission, budget, the two schedules of study 001, the question list and the study 002 comparison. The second checks all withdrawal counts against the constructive test and the original schedules. The expected deliberate failure occurs in a temporary copy. The third command replays the release example and asserts the rounds, labels, grouped replies and exception in §§ 2, 5 and 6. It was added after the original studies. All work and replies are scripted. The queue checks labels, and the host in the example knows which checks need a reply. The fourth command checks the new graph study, its proof and deliberate failure. The fifth replays five question policies, both orders of claiming work, local grants, three deliberate faults, and the later change of a customer requirement. The sixth checks the [separate example](decision/README.md) of independent objections under one decision. Its proof assumptions and negative controls apply within a single process. The seventh checks the nine proofs of study 005, compares its programs with them, makes the 1,500 made-up runs of Table 7 again and the tables and the figure of the supplement from the files beside them. It also breaks the programs in six ways and requires each to be noticed. None of the seven commands calls a model, a service or a person.

The three real runs of study 005 cannot be repeated from this directory. They used our own unfinished work, a rented GPU and a model. What is here is the program that measured them, the counts that it gave and a program that makes up runs of the same form. To measure a run of your own, see [the study](005-many-agents-one-gpu/README.md).

The dated protocols of studies 001 and 002 precede the calculations they describe. The reservation plan was written after those two studies and before the additional enumeration. Study 004 has a separate plan and a later worked example. Study 005 was registered after two of its three runs and amended during the third. Its protocol gives the times. All dates are local records. See also the assumptions in MODEL.md.

## Reading copy

The PDF was built with Pandoc 3.15 and Tectonic 0.17.0 from existing local programs and a populated TeX cache. The source uses the GAL masthead, paper generator and footnote treatment. The settings for the subtitle and the supplement are in typeset.py. If these programs and the TeX resources are already available, the following commands build a separate reading copy from this directory.

~~~sh
work=$(mktemp -d)
python3 -IB typeset.py > "$work/one-conversation.tex"
(cd "$work" && SOURCE_DATE_EPOCH=1798848000 tectonic -X compile --untrusted --only-cached one-conversation.tex)
~~~

PANDOC can specify an absolute path to the existing executable. The cached TeX bundle reports a text decoding warning in a comment of lineno.sty. Inspect the output for missing characters and check all rendered pages. The source archive contains the local draft. It carries no author approval, publication or release.
