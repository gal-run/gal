"""Change the four-dimensional volume term and solve both boundary conditions again."""
import json
import numpy as np
from scipy.optimize import brentq
from holonomy_circle import Circle, V, DATA, save
from holonomy_decay import Radion
from holonomy_match import match
from phase_matrix import reference


class ShiftedCircle(Circle):
    def __init__(self, label, rho):
        self.rho = rho
        super().__init__(label)
        self.Lf=1/brentq(lambda h:self.numerator(h)[1], .17,.21)
        self.false=-self.potential(1/self.Lf)[0]

    def numerator(self,h,angle_sign=-1,direct=False):
        c,g=super().numerator(h,angle_sign,direct)
        term=self.rho/h**4
        return c+term, g+2*term


def main():
    rho=reference()
    result=[]
    for mesh in (850,1100):
        group={}
        for mult in (-1.,0.,1.,10000.):
            c=ShiftedCircle("one_keV",rho*mult)
            rad=Radion("one_keV",mesh,circle=c)
            r=match(rad,dm=.005,eps=8e-5,tol=2e-11,end=2.6,method="areal")
            group[str(mult)]=dict(rho4_eV4=rho*mult,stationary_circumference_um=c.Lf*DATA["hbarc_eV_um"],
                                  Ufalse_eV4=-c.false,action_B=r["action_B"],boundary_mismatch=r["matching_residual"])
        base=group["0.0"]
        for row in group.values():
            row.update(fractional_action_shift=row["action_B"]/base["action_B"]-1,
                       fractional_L_shift=row["stationary_circumference_um"]/base["stationary_circumference_um"]-1)
        result.append(dict(mesh=mesh,inputs=group))
        print("RESPONSE",mesh,[(k,v["fractional_action_shift"],v["fractional_L_shift"]) for k,v in group.items()],flush=True)
    for key in ("-1.0","1.0","10000.0"):
        a,b=[r["inputs"][key]["fractional_action_shift"] for r in result]
        assert abs(a-b)<3e-7
    save("response",dict(cases=result,reference_eV4=rho,scope="The four-dimensional term is varied as an external coefficient. The Euclidean saddle is recomputed with its own stationary false vacuum and matched normalizable boundary. The comparison uses the inherited reference and measures sensitivity only."))
if __name__=="__main__":main()
