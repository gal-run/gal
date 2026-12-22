"""python3 -I test_verdicts.py : the verdicts on the recorded run, and breakages that must change them."""
import copy, os, sys, unittest
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from verdicts import load, verdicts
RUN, WRITES, TEXTS = load(os.path.join(here, "data"))

class T(unittest.TestCase):
    def test_recorded(self):
        v = verdicts(RUN, WRITES, TEXTS)
        self.assertEqual((v["H3b_holds_as_registered"], v["H3b_holds_amended"], v["H4b_holds"], v["H4c_holds"]), (False, True, True, True))
        self.assertEqual([p for p, ok in v["H3b_as_registered"].items() if not ok], ["linkedin"])
        self.assertEqual(v["posts"], 10)
    def test_a_lost_mark_fails(self):
        w = copy.deepcopy(WRITES)
        for r in w: r["body"] = r["body"].replace("\\u05c1", "").replace("\u05c1", "").replace("%D7%81", "")
        self.assertFalse(any(verdicts(RUN, w, TEXTS)["H3b_amended"].values()))
    def test_a_second_post_fails(self):
        w = WRITES + [next(r for r in WRITES if "createRecord" in r["path"])]
        v = verdicts(RUN, w, TEXTS); self.assertFalse(v["H4b_holds"]); self.assertFalse(v["H4c_holds"])
    def test_a_post_before_publish_fails(self):
        r = copy.deepcopy(RUN); r["texts"]["plain"]["writes_before_publish"] = ["x"]
        self.assertFalse(verdicts(r, WRITES, TEXTS)["H4b_holds"])
    def test_silence_everywhere_fails(self):
        self.assertFalse(verdicts(RUN, [], TEXTS)["H4b_holds"])
    def test_unescaping_is_for_linkedin_only(self):
        w = copy.deepcopy(WRITES)
        for r in w:
            if "/2/tweets" in r["path"]: r["body"] = r["body"].replace("(agent", "\\\\(agent")
        self.assertFalse(verdicts(RUN, w, TEXTS)["H3b_amended"]["x"])
if __name__ == "__main__": unittest.main()
