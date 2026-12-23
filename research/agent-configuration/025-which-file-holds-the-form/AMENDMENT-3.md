# Amendment 3. How the other formats are measured

*Written on 23 December 2026, after the search of amendment 2, part A, and before any slip in the formats below was counted.*

**The search.** Of 877 formats, six answered yes to all five questions: TOML, YAML, JSON with Comments, KDL, XML and Amazon Ion. "Maintained" was made exact while the search was written: one well known reader in each of the four languages, with a release in the last three years. I also measure the best known formats that left at question 4 or 5: JSON, JSON5, HCL and HOCON.

**Equal terms.** The mark at the end was first tried in TOML only. By our proof it works in every format. So each format in which a file can be cut without notice is measured twice, as it is and with a mark as its last line. YAML has such a mark of its own, `...`.

**Readers.** For the slips I use one reader in Python for each format. Which four readers agree was measured for TOML, JSON and YAML only. If another format wins, it is measured for that one too, before we decide.

**The decision, for all formats.** The rule of the protocol stays, and I add its order:

1. Of the formats with comments, as they are, which has the smallest share of slips that are *changed and looser*?
2. With the mark, which has?
3. If two are within 0.1 percentage points of each other, the slips don't decide. Then these do, in this order: the share of real texts that fit unchanged (M3), whether a name that is written twice is refused by its readers (M2), and the number of characters.

**A doubt about part B, before it is measured.** Two kinds of item act before the model answers and aren't guidance in the usual sense: a limit that stops the loop, and a program that starts by itself, such as a formatter after a change. If a file names the halves by `on`, these stand under *guidance*. I count in the data of study 024 how many documented fields this concerns.
