"""Deliberate breakages of one measurement script: each must make a test fail. Run: python3 -I study/mutants/mutate_artifacts.py"""
import os, re, shutil, subprocess, sys, tempfile
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the study/ folder
M = [
 ("environment may sit anywhere", "bool(ENVIRONMENT.match(p[0]))", "bool(ENVIRONMENT.match(p[-1]))"),
 ("AUTHORS counts as owners", '"owners": re.compile(r"(maintainers|owners|codeowners)', '"owners": re.compile(r"(authors|maintainers|owners|codeowners)'),
 ("matching is case-sensitive", 'parts = path.lower().split("/")', 'parts = path.split("/")'),
 ("the kernel's process folder does not count", ' or low.startswith("documentation/process/"))', ')'),
 ("any text has the phrase", 'if any(s in (read(first_file) or "").lower() for s in PHRASES):', "if True:"),
 ("the phrase is case-sensitive", '(read(first_file) or "").lower()', '(read(first_file) or "")'),
 ("CONDUCT alone does not count", '(code[_-]of[_-]conduct|conduct)', '(code[_-]of[_-]conduct)'),
 ("templates may sit in docs", 'p[0] in (".github", ".gitlab")', 'p[0] in (".github", ".gitlab", "docs")'),
 ("architecture may sit anywhere under a docs folder", "len(p) >= 2 and p[0] in DOC_FOLDERS and bool(ARCHITECTURE_DOCS", "len(p) >= 2 and bool(ARCHITECTURE_DOCS"),
 ("the count ignores what was found", "sum(1 for a in ARTIFACTS if found[a])", "len(ARTIFACTS)"),
 ("README may sit anywhere", "any(README.match(r.lower()) for r in root)", 'any(README.match(p.lower().split("/")[-1]) for p in paths)'),
 ("test share counts file names", 'p.split("/")[:-1]', 'p.split("/")'),
 ("governance may sit in .github", "at_root_or(p, NAMES[\"governance\"], DOC_FOLDERS)", "at_root_or(p, NAMES[\"governance\"])"),
 ("the guide is not read", '(read(first_file) or "").lower()', '"first patch"'),
 ("git output is decoded strictly", '.stdout.decode("utf-8", "replace")', '.stdout.decode("utf-8")'),
 ("deeper: four parts allowed", 'if len(parts) > 3 or any(d in EXCLUDED_FOLDERS', 'if len(parts) > 4 or any(d in EXCLUDED_FOLDERS'),
 ("deeper: vendored folders count", 'or any(d in EXCLUDED_FOLDERS for d in parts[:-1]):', ':'),
 ("deeper: the last path wins", 'if found[name] is None and any(rx.match(part) for part in parts):', 'if any(rx.match(part) for part in parts):'),
]
bad = 0
for name, old, new in M:
    d = tempfile.mkdtemp(prefix="mutfl-")
    try:
        shutil.copytree(SRC, d + "/study", ignore=shutil.ignore_patterns("__pycache__"))
        p = d + "/study/measure_artifacts.py"
        t = open(p, encoding="utf-8").read()
        if old not in t:
            print(f"SKIP  {name}: pattern not found"); bad += 1; continue
        open(p, "w", encoding="utf-8").write(t.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-I", d + "/study/test_measure_artifacts.py"], capture_output=True, text=True, timeout=120)
        failed = re.findall(r"^(?:FAIL|ERROR): (\S+)", r.stderr, re.M)
        ok = r.returncode != 0
        print(("KILLED " if ok else "SURVIVED ") + f"{name:62} by {failed[0] if failed else '-'}" + ("" if ok else "  <-- NOT CAUGHT"))
        bad += 0 if ok else 1
    finally:
        shutil.rmtree(d, ignore_errors=True)
print("all mutants killed" if not bad else f"{bad} problem(s)")
