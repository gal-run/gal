"""The same requests to `gal ask` before and after it was changed by parts 8 to 10. Every fourth of the 40 requests of part 5, beginning with FIRST.
    product.py files|none FIRST GAL OUT.json      with none, no request names a file. Needs Claude Code, signed in, and node."""
import re, sys
import session

all_of_them, how, first = session.requests, sys.argv[1], int(sys.argv[2])


def some(many, nouns, wrong):
    out = []
    for text, n, check in all_of_them(40, nouns, wrong)[first::4]:
        if how == "none":
            if text.startswith("The test of"): text = f"Something is wrong with the {n}: their test fails. Find out why, and repair the program. Don't change the test."
            else:
                text = re.sub(r" to `src/[^`]*`\.", f" for the {n}, beside the ones that are there.", text)
                text = re.sub(r" for it in `test/[^`]*`, in the way of the test that is there", " for it in a file of its own, in the way of the tests that are there", text)
            assert "src/" not in text and "test/" not in text, text
        out.append((text, n, check))
    return out


if __name__ == "__main__":
    session.requests = some; session.main("G", "claude-haiku-5-5", sys.argv[3], sys.argv[4], "10")
