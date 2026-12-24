"""Does `gal ask` find the place that a request is about, when the request names no file? No model is asked.
    find.py GAL      One fault of question 026 after the other: its words are the request, and the part of the program that would hold the fault is the right one."""
import concurrent.futures, importlib.util, os, pathlib, re, shutil, subprocess, sys, tempfile

TOP = pathlib.Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location("broken", TOP / "research/agent-configuration/026-where-does-configuration-end/study/broken.py")
broken = importlib.util.module_from_spec(spec); spec.loader.exec_module(broken)


def main(gal):
    with tempfile.TemporaryDirectory() as top:
        root = pathlib.Path(top) / "gal"; home = pathlib.Path(top) / "home"; home.mkdir()
        shutil.copytree(TOP / "products/gal/cli", root / "products/gal/cli", ignore=shutil.ignore_patterns("target")); subprocess.run(["git", "init", "-q", root], check=True)

        def one(fault):
            words, file, right, _ = fault; text = (root / "products/gal/cli/src" / file).read_text()
            if text.count(right) != 1 or words.startswith("-"): return None   # the program has changed there since, or the words would be an option
            said = subprocess.run([gal, "ask", "--show", words], cwd=root, env={"PATH": os.environ["PATH"], "HOME": str(home)}, capture_output=True, text=True, check=True).stdout
            whole, _, names = said.partition("Parts of the project that this may be about, the likeliest first:\n")[2].partition("Parts that are less likely, by file:\n")
            parts = re.findall(r"^(\S+?)(?:: [^\n]*)?\n```\n(.*?)\n```$", whole, re.M | re.S)
            at = next((i + 1 for i, (f, t) in enumerate(parts) if f.endswith("src/" + file) and right in t), 0)
            before = re.findall(r"\bfn (\w+)", text[:text.index(right)]); line = next((x for x in names.split("\n") if x.startswith(f"products/gal/cli/src/{file}: ")), "")
            return at, not at and bool(before) and before[-1] in re.split(r"[;:] ", line)

        rows = [r for r in concurrent.futures.ThreadPoolExecutor(os.cpu_count()).map(one, broken.FAULTS) if r]
    at = [a for a, _ in rows if a]
    print(f"{len(rows)} faults. The right part came first {sum(a == 1 for a in at)} times, among the first three {sum(a <= 3 for a in at)} times, and whole into the question {len(at)} times. Only its name came {sum(n for _, n in rows)} times.")


if __name__ == "__main__": main(sys.argv[1])
