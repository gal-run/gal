# Sources and evidence

The records in [references.bib](references.bib) were resolved with the programme's source checker.
The prior [configuration](../002-what-are-the-parts/) and [rule](../E003-what-are-the-use-cases/) studies
supply the two codebooks, 27-agent documentation matrix and 450 sampled units. These are reused observations.

- [Gloaguen et al.](https://arxiv.org/abs/2602.11988) evaluate repository context on coding tasks.
  The present treatment varies the evidence supplied after a failed check.
- [Sharma](https://arxiv.org/abs/2603.00822) derives executable constraints from instruction files.
  Our controlled registry tests selection under explicit limits. It is not a comparison with that system.
- [Cai, Zhang and Wonham](https://doi.org/10.1080/00207179.2017.1397754) treat coobservability
  in decentralized supervisory control. Our fixed-attempt model is a specialization and makes no priority claim.
- [Jimenez et al.](https://arxiv.org/abs/2310.06770) describe SWE-bench. We use the Verified split in the
  [experiment archive](https://github.com/SWE-bench/experiments/tree/05ad61feb9c9f334dc340baea7c4f31cf7854274/evaluation/verified).
  The specific submissions are [SWE-agent](https://github.com/SWE-bench/experiments/tree/05ad61feb9c9f334dc340baea7c4f31cf7854274/evaluation/verified/20250225_sweagent_claude-3-7-sonnet)
  and [OpenHands](https://github.com/SWE-bench/experiments/tree/05ad61feb9c9f334dc340baea7c4f31cf7854274/evaluation/verified/20250415_openhands).
  Their generation protocols differ. We use their recorded outcomes and patch entry counts. The predictions
  are never applied. The four input digests are in [field.py](study/field.py).
- The [Git manual](https://git-scm.com/docs/githooks#pre-receive) documents the receiving hook.
  The Git experiment checks the actual reference after each command.

The three inputs for the proposed label tasks are one pinned module each from
[Click](https://github.com/pallets/click/blob/934813e4d421071a1b3db3973c02fe2721359a6e/src/click/utils.py),
[Django](https://github.com/django/django/blob/373cb3037fe4e67adbac9ac43340391e859aa957/django/utils/text.py)
and [Jinja](https://github.com/pallets/jinja/blob/877f6e51be8e1765b06d911cfaa9033775f051d1/src/jinja2/filters.py).
The study specifies the changes and tests. They are not upstream issues. Each expression is interpreted on
plain strings only. Source hashes, the original return expressions and the input strings are in
[tasks.py](study/tasks.py). The repository contains no upstream source trees or third-party instruction corpus.

M17 used Codex CLI 0.177.4 with gpt-6.3-astra requested at medium reasoning effort, Python 3.12.3 and Git 2.43.0
on Linux. The failed pilot used Claude Code 2.1.322 with claude-sonnet-5-5. The pilot did not retain an error
message. The earlier [M16 process control](../E006-the-foundation/data/) recorded a weekly limit. No conclusion
about Claude's task performance follows. In the fresh benchmark the instruction is explicitly supplied to
the client. Its presence on disk also permits native discovery. We do not distinguish those delivery paths.
