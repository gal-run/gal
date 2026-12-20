# Submitting patches

A patch is one change, written so that a person can decide yes or no to it, and so that it can be applied and understood years from now.
This page is the rules. [first-patch.md](first-patch.md) is an example; [checklist.md](checklist.md) is what to check before you send.

## One change, one patch

Each patch does one thing: fixes one error, adds one measurement, rewords one page. If you find two things, send two patches. A series
of patches that depend on each other is fine, each one still doing one thing and each one leaving the repository in a state that works.

## Write the description for a stranger

The subject is one line, in the imperative, at most 75 characters, with no full stop:

```
research/002: correct the count of agents with a hook to 25
```

Then a blank line, then why. What was wrong or missing? How do you know? What did you check? Wrap lines at 75 characters. Quote the
source for a claim, with the page and the date you read it. If a number changed, say which script made it and the date of its data file.
A description that says only what the diff already shows is not a description.

## Measurements: script and data change together

- Every number in a text comes from a script and a dated data file. A change to a number changes both, and the text.
- A data file is never edited by hand. Rerun its script; the new file carries a new date.
- A new measurement is **registered** before its data are read: a short file that states the question, what you will measure, and what
  would count as support, committed first. A later change to the registration is a dated amendment, never an edit.
- The measurement scripts use Python's standard library only. Each project's README says how to rerun it.

## Sign it off

Add `Signed-off-by: Your Name <you@example.org>` as the last line of the description. `git commit -s` does it. It means you certify the
[Developer Certificate of Origin](https://developercertificate.org/):

> By making a contribution to this project, I certify that:
>
> (a) The contribution was created in whole or in part by me and I have the right to submit it under the open source license indicated in the file; or
>
> (b) The contribution is based upon previous work that, to the best of my knowledge, is covered under an appropriate open source license and I have the right under that license to submit that work with modifications, whether created in whole or in part by me, under the same open source license (unless I am permitted to submit under a different license), as indicated in the file; or
>
> (c) The contribution was provided directly to me by some other person who certified (a), (b) or (c) and I have not modified it.
>
> (d) I understand and agree that this project and the contribution are public and that a record of the contribution (including all personal information I submit with it, including my sign-off) is maintained indefinitely and may be redistributed consistent with this project or the open source license(s) involved.

The text is version 1.1 of the Developer Certificate of Origin, verbatim from developercertificate.org.

Use your real name and an address you read. If the work is done for an employer, make sure the employer lets you give it away, as you
would for any open work. If it is anything the project keeps closed (a credential, personal data, customer data, an attack's details),
do not send it; see [`research/company/001-core-values`](../../research/company/001-core-values/) for where the line is.

## Trailers and credit

A patch can carry lines that credit the people and tools that helped: `Reported-by:`, `Suggested-by:`, `Co-developed-by:`, `Tested-by:`.
[trailers.md](trailers.md) says what each means. A maintainer adds `Reviewed-by:` and `Acked-by:`; you do not write them for yourself.

## Versions

If you are asked to change something, send the whole series again as `[PATCH v2]`, then `v3`. Under the `---` line of each patch, say
what changed since the last version. Reply to your own first message with the new one (`--in-reply-to`), so the archive keeps them in
one thread.

## What is not accepted

- A patch that adds or changes a file that sets instructions or settings for an agent (`CLAUDE.md`, `.claude/`, `.mcp.json`,
  `.cursorrules` and the like). Such a file is code to review, never instructions to load. Only the root `AGENTS.md` and `GEMINI.md`
  exist here, and only a maintainer changes them.
- Text a reader cannot see: zero-width or direction-changing characters, or comments and hidden elements in Markdown, HTML or SVG.
- Binary files and archives. A patch carries text.
- A secret, or anything shaped like one.
- A change that is not yours to give.
