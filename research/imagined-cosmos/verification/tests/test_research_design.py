"""Regression and independent checks of the research design and the paper-linked 3D replay."""
import copy
import json
from math import exp, log, pi, sqrt
from pathlib import Path
import unittest
import sys

import numpy as np
from scipy.integrate import quad
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"verification"/"python"))
import experiment_design as design
import condensate_expansion_3d as scene


class ResearchDesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.growth=json.loads((design.RESULTS/"gft-stabilized-growth.json").read_text())
        cls.quintic=json.loads((design.RESULTS/"gft-quintic-response.json").read_text())

    def test_prior_predictive_entropy(self):
        def entropy(p):
            return 0 if p <= 0 or p >= 1 else -(p*log(p)+(1-p)*np.log1p(-p))/log(2)
        for d,prior in ((0,.5),(.16,.2),(.93,.5),(2.6,.8),(4,.2)):
            # Integrate posterior entropy in the observed coordinate, independently of the whitened log-odds code.
            def integrand(x):
                a=prior*exp(-((x-d/2)**2)/2)/sqrt(2*pi)
                b=(1-prior)*exp(-((x+d/2)**2)/2)/sqrt(2*pi)
                posterior=expit(log(prior/(1-prior))+d*x)
                return (a+b)*entropy(posterior)
            expected=entropy(prior)-quad(integrand,-16,16,epsabs=1e-12)[0]
            self.assertAlmostEqual(expected,design.information_bits(d,prior),places=8)
            self.assertAlmostEqual(expected,design.information_bits(d,1-prior),places=8)

    def test_cost_calibration_noise_and_unused_observations(self):
        kw=dict(prior=.5,noise=1,costs={})
        result=design.analyze(self.growth,self.quintic,**kw)
        censored=copy.deepcopy(self.growth)
        for sample in censored["consensus"].values():
            sample.pop("observed")
        for calibration in censored["fits"].values():
            for item in calibration.values():
                for record in item["released_consensus_comparisons"].values():
                    for key in list(record):
                        if key!="all_observables_model": del record[key]
        self.assertEqual(result,design.analyze(censored,self.quintic,**kw))
        self.assertTrue(all(top==["LRG/joint"] for top in result["ranking_by_calibration"].values()))
        priced=design.analyze(self.growth,self.quintic,.5,1,{"LRG/joint":4})
        self.assertNotEqual(priced["ranking_by_calibration"]["desdovekie"],["LRG/joint"])
        for noise in (.5,2):
            changed=design.analyze(self.growth,self.quintic,.2,noise,{})
            self.assertEqual(changed["ranking_by_calibration"],result["ranking_by_calibration"])
        rows=result["observational_designs"]
        self.assertLess(rows["bao-only"]["LRG/joint"]["expected_bits"],rows["union3"]["LRG/joint"]["expected_bits"])
        for case in rows.values():
            for sample in self.growth["consensus"]:
                both=case[sample+"/joint"]
                self.assertGreaterEqual(both["additional_bits_from_growth"],0.)
        same=copy.deepcopy(censored)
        for pair in same["fits"].values(): pair["octic"]=pair["constant"]
        null=design.analyze(same,self.quintic,**kw)
        self.assertTrue(all(len(w)==6 for w in null["ranking_by_calibration"].values()))
        self.assertTrue(all(r["expected_bits"]==0 and r["correct_choice_equal_prior"]==.5
                            for case in null["observational_designs"].values() for r in case.values()))
        self.assertEqual(design.exact_controls(self.quintic)["distinct_parameter_points"],6)
        with self.assertRaises(ValueError): design.analyze(self.growth,self.quintic,.5,1,{"typo":1})
        with self.assertRaises(ValueError): design.analyze(self.growth,self.quintic,.5,0,{})

    def test_simulation_replays_published_curve_and_stays_in_sync(self):
        fragment,page,error,data=scene.render()
        self.assertEqual(page,scene.PAGE.read_text())
        self.assertIn(fragment,page)
        self.assertLess(error,2e-10)
        for branch,curvature in zip(data["branches"],scene.CURVATURES):
            a=np.array(branch["scale"])
            h=np.array(branch["rate"])
            np.testing.assert_allclose(h**2,scene.hubble_ratio(a**3,curvature),rtol=5e-9)
            self.assertEqual((a[0],h[0]),(1.,1.))
        self.assertLess(len(fragment.encode()),1_000_000)


if __name__ == "__main__":
    unittest.main()
