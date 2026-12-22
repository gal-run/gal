# Regressions

A regression is a change that breaks something that worked: a reproduction that passed and now fails, a number that no longer follows
from its data, a script that no longer runs.

- **Revert first, discuss after.** If a change breaks a reproduction, the maintainers revert it and the discussion happens on the
  archive thread. Being reverted is not a verdict on the idea.
- **A report names the change and the check.** Say which commit, which check, and what you saw.
- **A fix names what it fixes.** Use `Fixes: <12 hex digits of the commit> ("its subject")`.
- **A maintainer tracks open regressions** in the archive until a fix is recorded. Tracking by an agent is planned and does not exist yet.
