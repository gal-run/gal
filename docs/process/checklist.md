# The checklist

What `scripts/check_patch.py` checks, and what only a person can check. Run the script on every patch before you send it.

## Checked by the script

| Check | Why |
|---|---|
| plain text, not HTML or a MIME message | a patch that a mail client has rewritten cannot be applied |
| a subject; at most 75 characters; no full stop | the subject is what the log and the archive show |
| a description for any change of more than five lines | the reason is what cannot be recovered later |
| description lines at most 75 characters | the log is read in a terminal |
| a `Signed-off-by:` from the author | the Developer Certificate of Origin |
| no agent among the signers | only a person certifies ([agents-and-ai.md](agents-and-ai.md)) |
| trailers from the known set ([trailers.md](trailers.md)) | credit that a tool can read |
| no invisible or direction-changing characters | text must be what it looks like |
| no agent configuration file added | such files are code to review, never instructions to load |
| a warning for the files only a maintainer changes (`AGENTS.md`, `GEMINI.md`, the hidden-text check, `.githooks/`) | they change on request only |
| no binary or archive | patches are text |
| a warning above 2,000 changed lines | a reviewer must be able to hold it in their head |
| nothing shaped like a secret | a published secret is a leaked one |

## Checked by you

- The patch does one thing, and the description says why.
- Every number in the text comes from a script and a dated data file, and you changed both.
- A new measurement has its registration committed before the data.
- You reran the project's check (`check.sh`, or what its README says) and it passes.
- `python3 -I scripts/check_hidden_text.py` passes, and `gitleaks git .` finds nothing, on what you send.
- The work is yours to give, and none of it is something the project keeps closed.
- If an AI assistant helped, the patch says so.

## Checked by the maintainers

The same checks again in a sandbox, then the reading: does the claim follow from the evidence, does the method stand, is it the smallest
change that does the job.
