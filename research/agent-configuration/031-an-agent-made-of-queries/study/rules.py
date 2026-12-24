"""The 100 rules of part 2, with the same words for every way. 20 are about the work and can be checked, 80 are about other things, as in real projects."""
import random

# What the rule says, and a pattern that finds a line that breaks it. Rust and Python read the patterns in the same way.
ABOUT_THE_WORK = [
    ("Indent with tabs, never with spaces.", r"(?m)^ +\S"),
    ("Never write a single quote, not even in a comment. Texts have double quotes.", r"'"),
    ("Never end a line with a semicolon.", r"(?m);[ \t]*$"),
    ("Never use the word function. Write const name = (first, second) => { ... }.", r"\bfunction\b"),
    ("Never use a default export. Write export const.", r"export default|module\.exports"),
    ("Never write else. Return early instead.", r"\belse\b"),
    ("Never write a for or while loop. Use the methods of arrays.", r"\b(for|while)\s*\("),
    ("Never write null. Use undefined.", r"\bnull\b"),
    ("Never throw Error or TypeError. Throw RangeError.", r"\bnew (Type)?Error\("),
    ("Never use the operator with ? and :. Use if.", r" \? |\?\n"),
    ("Never use Math.round. Write Math.floor(amount + 0.5).", r"Math\.round"),
    ("Never use backticks. Join texts with +.", r"`"),
    ("Never use let. Everything is const.", r"\blet\b"),
    ("Never write a comment with /* */. Comments start with //.", r"/\*"),
    ("Never give a name with fewer than three letters.", r"(const |[(,] ?)[A-Za-z]{1,2} ?[,)=]"),
    ("Write numbers of four digits or more with an underscore, such as 1_000.", r"\b\d{4,}\b"),
    ("Never use typeof. Use Number.isInteger or Array.isArray.", r"\btypeof\b"),
    ("Always use braces after if, also for one line.", r"\bif \(.*\) (return|throw)\b"),
    ("Start the text of every error with \"shop: \".", r'Error\("([^s]|s[^h]|sh[^o])'),
    ("Never shorten a name: no str, num, arr, val, idx, fn, err, tmp, res, obj, len, acc, cur, prev, qty, amt or calc.", r"\b(str|num|arr|val|idx|fn|err|tmp|res|obj|len|acc|cur|curr|prev|qty|amt|calc)\b"),
]
OTHERS = {
    "*.css": ["Use the variables in tokens.css, never a colour as a number.", "Never use !important.", "Write sizes in rem.", "Sort the properties by the alphabet.", "One selector on each line.", "Never use an id as a selector.", "Animations take 150 ms at most.", "Every colour needs a dark version.", "No floats. Use grid or flex.", "Media queries start with the small screen."],
    "*.py": ["Type every parameter.", "Lines have 100 characters at most.", "Use pathlib, never os.path.", "Use f-strings.", "Never catch a bare exception.", "Sort the imports with ruff.", "Name tests test_what_when.", "Use dataclasses for records.", "Never print. Use the logger.", "Close files with a with block."],
    "*.sql": ["Write keywords in capitals.", "Name tables in the plural.", "Every table has created_at.", "Never use SELECT *.", "Every migration can be undone.", "Name an index table_column_idx.", "Never change an old migration.", "Money is a whole number of cents.", "Every foreign key has an index.", "Dates are in UTC."],
    "docs/*": ["Write in the present tense.", "One sentence on each line.", "Every page starts with what it is for.", "Never write click here.", "Show the output of every command.", "Write names of files in code style.", "No screenshots of text.", "Keep a page under two screens.", "Say you, never the user.", "Link to the glossary for our own words."],
    "*.html": ["Every picture has an alt text.", "Every form field has a label.", "One h1 on each page.", "Never write style inside a tag.", "Buttons are button and never a.", "Load scripts with defer.", "Set the language of the page.", "Never open a new window.", "Use nav, main and footer.", "Tables have a caption."],
    "infra/*": ["Tag every resource with its team.", "Never write a secret into a file.", "Pin the version of every image.", "Every service has a health check.", "Keep the state in the shared bucket.", "Set a limit for memory.", "Name hosts by what they do.", "Logs are kept for 30 days.", "Backups are tested each month.", "Open no port to everybody."],
    "*.tsx": ["One component in each file.", "Props have a type of their own.", "Never fetch inside a component.", "Use the hooks in src/hooks.", "Keys are never the index.", "Texts come from the translations.", "Never use any.", "Show a skeleton while loading.", "Errors have a boundary.", "Keep state as low as possible."],
    "CHANGELOG.md": ["Newest first.", "Say what changes for people.", "Never list commits.", "Name the version and the date.", "Breaking changes come first.", "Link to the issue.", "Use Added, Changed and Fixed.", "One line for each change.", "Never edit an old release.", "Thank who reported it."],
}


def everything():
    rows = [(text, "src/*", find) for text, find in ABOUT_THE_WORK] + [(text, target, None) for target, texts in OTHERS.items() for text in texts]
    random.Random("031 rules").shuffle(rows); assert len(rows) == 100; return rows


def instructions(checked):
    names = {"src/*": "In src"}; text = "# How we work in this shop\n\n"
    text += "".join(f"- {names.get(target, 'In ' + target)}: {rule}\n" for rule, target, _ in everything())
    return text + ("\nBefore you finish, run `node check.js`. It names every rule that is broken in src. Mend all of them, and run it again until it says ok.\n" if checked else "")


def gal():
    quote = lambda t: "'''" + t + "'''" if "'" in t else "'" + t + "'"
    return "".join(f"[[control]]\non = {{ effect = \"write\", target = \"{target}\"{', text = ' + quote(find) if find else ''} }}\n" + ('decide = "deny"\n' if find else "") + f"say = {quote(rule)}\n\n" for rule, target, find in everything()) + "[end]\n"
