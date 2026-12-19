# Proposed: GAL Runtime's core values

*A draft from [study 001](README.md) for the founder to edit. On adoption it moves to the repository root as `VALUES.md`,
next to `MISSION.md`. Each value names what enforces it today, or says that nothing does yet.*

We want to understand the most complex things in the universe. Dark energy is where we started. Everything below
serves that, and none of it names a product, a vendor, a law or a date, so that it still holds when those change.

## How we find things out

1. **Measure, don't claim.** A result is a number someone else can re-run. An empty test passes nothing.
   *Enforced:* a change is not reported done until it is read back (agent rule); each study ships a `check.sh`.
2. **Register first.** A test is written down before it runs, and what it excluded is reported with what it found.
   *Not yet enforced.*
3. **Public data, open methods.** We start from what anyone can download, and anyone can run what we ran.
   *Not yet enforced.*
4. **Honest labels.** Every result says whether it reproduces or is new. Nothing is called solved until it is.
   *Not yet enforced.*
5. **Understood before it moves on.** Research never runs ahead of what we can explain.
   *Not mechanically checkable.*

## How we work

6. **Agents do the work; the founder decides.** No agent claims a decision it was not given.
   *Enforced:* commands that claim the founder's authority are refused.
7. **We work, not our users.** A step a customer must do by hand is a defect unless safety needs the human.
   *Not yet enforced.*
8. **Infrastructure is code.** Every change is written, planned, read and applied with a guard.
   *Enforced:* hand changes to cloud resources are refused.
9. **Real work within stated gates.** We build, run, test and ship; limits come only from a stated safety gate.
   *Enforced:* prompts with unstated limits are refused.
10. **Our own infrastructure first, open foundations always.** We run on our own systems where that is not clearly
    costlier, and build on open, upstream-maintained foundations rather than local forks.
    *Enforced for code hosting only.*
11. **Self-sustaining.** Every track pays for itself or is paid for by one that does. Revenue is a means, not the aim.
    *Spending caps exist; nothing ties spending to revenue.*

## What is open, and what is not

12. **Open by default.** An item stays closed only if it has one of these properties itself:
    - it is a credential (a key, token or password);
    - it is personal data that its subject has not chosen to publish;
    - it is customer data, or something a customer told us in confidence;
    - it would help an attacker (addresses, topology, an unfixed weakness);
    - we have no right to redistribute it;
    - it is on the trade-secret register.

    Nothing else keeps an item closed: not its product, its age, its cost or who asked. This rule decides *whether*
    an item is published. A release plan may decide *when*, with a date, and never past that date.
13. **Trade secrets are named, not assumed.** An item is a trade secret only while it has a register entry with an
    owner, a reason, a review date and the list of people who need to know it, and only those people can read it.
    Every reviewed batch of work re-checks the register, and anything released moves to the open side.
14. **Publication is final.** Once published, an item stays open. That is why review comes before publishing, not after.
15. **One source.** We publish by moving an item to the public repository, not by copying it, and we retire the
    closed copy, so that nothing is maintained twice. Over time, more of what we keep closed should become open.

Text under [CC BY 4.0](../LICENSE-TEXT).
