import unittest
import sys
from pathlib import Path
import json

import numpy as np
from scipy.integrate import quad
from scipy.stats import multivariate_normal
from scipy.special import logsumexp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"python"))
import survey_prediction as p
from gft_stabilized_bao import StabilizedProfile
from gft_bao_density_profile import C, MASS, RADIATION, R_DRAG


class PredictionChecks(unittest.TestCase):
    def test_original_physical_units_and_nesting(self):
        here = Path(__file__).resolve().parents[2]
        d = json.loads((here/"data/dr2-exact/bao.json").read_text())
        h = .70
        om = MASS / h**2
        delta = h**2 - MASS - RADIATION
        old = StabilizedProfile(d, MASS, R_DRAG, 32)
        for beta in [0., .2, 1.]:
            shape = p.distance_shapes(np.array(d["z"]), d["kind"], np.array([om]), np.array([beta]), 20)[0]
            np.testing.assert_allclose(shape * C/(100*h*R_DRAG), old.predict([delta,beta*delta])[0], atol=3e-11, rtol=0)
    def test_predictive_density_and_moments_across_correlated_blocks(self):
        y = np.array([10.,12.,16.])
        cov = np.array([[.09,.04,-.01],[.04,.16,.08],[-.01,.08,.25]])
        shapes = np.array([[.34,.41,.53],[.32,.39,.49]])
        w = [.4,.6]
        keep = np.array([True,True,False])
        full,*_ = p.fold(shapes, y, cov, np.ones(3,dtype=bool), np.log(w))
        sub, mean, sd = p.fold(shapes,y,cov,keep,np.log(w))
        inv = np.linalg.inv(cov[:2,:2])
        b = cov[2,:2] @ inv
        noise = cov[2,2] - b @ cov[:2,2]
        def independent(k):
            def integrand(scale):
                a = 0.
                for shape, weight in zip(shapes,w):
                    density = multivariate_normal.pdf(y[:2],mean=scale*shape[:2],cov=cov[:2,:2])
                    right = scale*shape[2] + b @ (y[:2]-scale*shape[:2])
                    moment = [1,right,noise + right**2][k] if k<3 else None
                    if k==3:
                        a += weight*multivariate_normal.pdf(y,mean=scale*shape,cov=cov)
                    else:
                        a += weight*density*moment
                return a / (p.SCALE_LIMITS[1]-p.SCALE_LIMITS[0])
            return quad(integrand,*p.SCALE_LIMITS,epsabs=1e-12)[0]
        den = independent(0)
        self.assertAlmostEqual(full-sub,np.log(independent(3)/den),places=10)
        self.assertAlmostEqual(mean[0], independent(1)/den, places=9)
        self.assertAlmostEqual(sd[0]**2, independent(2)/den - mean[0]**2, places=9)
    def test_released_measurements_are_mapped_by_kind(self):
        root = Path(__file__).resolve().parents[2]
        a = json.loads((root/"verification/results/survey-prediction.json").read_text())
        data = json.loads((root/"data/dr2-exact/bao.json").read_text())
        self.assertEqual([v["value"] for v in a["observations"]],data["value"])
        self.assertEqual(a["covariance"],data["cov"])
        self.assertEqual(a["observations"][11]["kind"],"DH_over_rs")
        for m in [a["constant"],a["variants"]["0.5"]["folds"]]:
            self.assertEqual([i for r in m for i in r["rows"]],list(range(13)))
            self.assertTrue(all(s>0 for r in m for s in r["predictive_sd"]))

if __name__ == "__main__":
    unittest.main()
