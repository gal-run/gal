# Path and content bytes

During retrieval, the second anchor produced a nine-byte path and a different E003 digest.
The tree records mode 120000 and the published contents endpoint returns the referenced AGENTS.md
text. We retained the bytes at the path privately and recorded their length separately whenever a
short single-line blob and the contents endpoint differed. The text measurement follows E003.
The structural tree still counts ordinary files only. Every complete tree verifies the anchor's
file mode against this distinction. Rerun from the first anchor. For sensitivity, also report
the subset without differences in the returned window. The API lists changes to the requested path.
An unchanged link can point to a file that changes without producing another entry in this series.
