"""Small instances for exact review assignment under clustered response draws."""
from itertools import product
import importlib.util
from pathlib import Path
import random
import unittest

spec=importlib.util.spec_from_file_location("recombine",Path(__file__).with_name("recombine.py"))
M=importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


class TestRecombination(unittest.TestCase):
    def test_polynomial(self):
        for widths in ([],[[0,0,0]],[[1,2,1],[0,3,4],[1,1,1]],[[0,4,0]]*4):
            for limit in range(-1,21):
                answer=sum(sum(z)<limit for z in product(*widths))
                self.assertEqual(M.polynomial(widths,limit,3),answer)

    def test_partitions(self):
        rng=random.Random(172)
        for n in range(1,7):
            for passes in (2,3):
                # Equal primary priorities often require the secondary order.
                rows=[[((rng.randint(0,1),-i),rng.randint(-1,1),rng.randint(-1,1))
                       for _ in range(passes)] for i in range(n)]
                for blocks in ([0]*n,[i%2 for i in range(n)],list(range(n))):
                    for k in range(n+1):
                        M.evaluate(rows,blocks,k,True)

    def test_unseen_competition(self):
        # When both records share a pass, A always gets the one review. Its lower priority
        # in the second pass loses to B's first-pass priority if the draws are independent.
        rows=[[((4,0),-1,2),((2,0),-1,2)],[((3,1),0,0),((1,1),0,0)]]
        self.assertEqual(M.counts(rows,[1,1],1),[[1,1],[0,0]])
        self.assertEqual(M.counts(rows,[1,2],1),[[2,1],[1,0]])
        self.assertEqual(M.evaluate(rows,[1,1],1,True)[0],[2,0])
        self.assertEqual(M.evaluate(rows,[1,2],1,True)[0],[2,0])

    def test_same_record_repeated(self):
        rows=[[((a,-i),0,(-1)**i)]*3 for i,a in enumerate([0,4,2,4,2,3])]
        for blocks in ([1]*6,[1,3,3,1,7,7],list(range(6))):
            parts=M.evaluate(rows,blocks,3,True)[0]
            self.assertEqual(sum(parts),-3*3**len(set(blocks)))


if __name__=="__main__":
    unittest.main()
