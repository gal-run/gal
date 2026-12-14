# M24 · Sensitivity to the finite audit vocabulary

This exploratory check was designed after inspecting a fitting miss on `__u!` in attrs and before
examining the transfer answers. M20–M23 and the frozen policies remain unchanged. No additional
model is queried. This analysis is intentionally informed by a failure. It is neither an independent
confirmation nor an extra treatment arm.

An exact reservation has no unused spelling in the separate audit. The disjoint audit can also miss
exceptions that a model invents for a class of strings. To expose dependence on test selection, use
two further criteria for all recorded proposals.

1. Require every gate and audit case. This recovers the exact reserved label.
2. Additionally generate labels by composing payloads with repeated punctuation, underscores,
   whitespace, Unicode, path separators, quotes and mixed-case names. Use every combination of ASCII
   letter case in the reserved term with and without a following path. Include empty tags, contained
   markers, nested tags and untagged lookalikes. Remove exact gate and audit inputs before testing.
   Use the regular-expression specification in `study/tests.py` with the same original transformation
   and string interpreter as M20. Check all generated labels against the constructed control.
   These are finite string values at an expression site. No inference about whole-package correctness
   follows.

Count admitted attempts that fail each stronger criterion, both in fitting and in transfer.
Show within-repository counts for the diagnostic plus dual gate arm and a minimal-length example of
a new failure when there is one. Distinguish opportunities from unique source sites. Keep the actual
receiver decisions and trial assignments unchanged. In particular, no result here is used to refit a
policy, reorder candidates or modify an M20 test suite.
