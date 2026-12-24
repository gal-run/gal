# Trailers

A trailer is a line of the form `Key: value` in the last paragraph of a commit message. They record who did what. Git reads them
(`git log --format='%(trailers)'`), and so do the maintainers' tools.

| Trailer | Means | Who writes it |
|---|---|---|
| `Signed-off-by:` | the person certifies the Developer Certificate of Origin for this patch. One per person who handled it, in order; the first is the author. Never an agent. | you, with `git commit -s`; a maintainer adds theirs on applying |
| `Co-developed-by:` | another person wrote part of it; their `Signed-off-by:` must follow | you |
| `Reported-by:` | who found the problem this fixes | you |
| `Suggested-by:` | who proposed the idea | you |
| `Tested-by:` | who ran it and it worked, said in the message | the tester, by replying to the patch |
| `Reviewed-by:` | who read it with a reviewer's care and has no objection | the reviewer, by replying to the patch |
| `Acked-by:` | the maintainer of an area it touches agrees; less than a review | the maintainer, by replying |
| `Fixes:` | the commit this one fixes: `Fixes: 12 hex digits ("the subject")` | you |
| `Closes:` | the issue this patch settles: `Closes: git-bug 7 hex digits` ([issues.md](issues.md)) | you |
| `Link:` | where to read more: the archive thread of the series, a source | a maintainer adds the archive address on applying |
| `Cc:` | who should see it | you |
| `Co-Authored-By:` | an AI agent helped write this change, named | the agent, or you for it; see [agents-and-ai.md](agents-and-ai.md) |

A reply to a patch that contains `Reviewed-by: Name <address>` on a line of its own is a review a maintainer may copy into the commit.
A person writes their own trailer; nobody writes it for them.
