from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from quotas import guaranteed, independent, local


class Rights(unittest.TestCase):
    def test_last_place(self):
        self.assertFalse(independent(1, [(0,1),(0,1)]), "forgot the simultaneous peer")
        self.assertTrue(independent(1, [(0,0),(0,1)]))

    def test_refuse_duplicates(self):
        with self.assertRaisesRegex(ValueError, "overlapping rights"):
            local(1,[1,1],[1,1])

    def test_burst(self):
        self.assertEqual(local(1,[1,0],[0,1]),0)
        self.assertEqual(local(1,[1,0],[1,1]),1)
        self.assertEqual(local(1,[1,0],[0,0]),0)
        self.assertEqual(guaranteed(0,[0,0],[0,0])[0],0)

    def test_common_peak(self):
        for peak,count in [(20,40),(22,38),(23,37),(40,20)]:
            self.assertEqual(guaranteed(40,[20,20],[peak,peak])[0],count)

    def test_two_peers_together(self):
        # The most adverse subset contains two schedulers, each short by one.
        count,demand=guaranteed(6,[1,1,4],[2,2,4])
        self.assertEqual(count,4)
        self.assertEqual(demand,(2,2,2))

    def test_nonmonotone(self):
        self.assertFalse(independent(3,[(0,1,2,0),(0,1,2,0)]))

    def test_bad_inputs(self):
        for q,p in [([0],[0]),([1,1],[1]),([-1,1],[1,1]),([1,0],[True,1]),([],[])]:
            with self.assertRaises(ValueError):
                guaranteed(2,q,p)
        with self.assertRaises(ValueError):
            independent(1,[(1,1)])


if __name__=="__main__":
    unittest.main(verbosity=2)
