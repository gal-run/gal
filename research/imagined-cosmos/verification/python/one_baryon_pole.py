"""Spin-averaged stress tensor of a composite on-shell proton in the Breit frame."""
import json
from pathlib import Path
import sys

import numpy as np

PAULI=np.array([[[0,1],[1,0]],[[0,-1j],[1j,0]],[[1,0],[0,-1]]],dtype=complex)
I2=np.eye(2)
Z2=np.zeros((2,2))
G0=np.diag([1,1,-1,-1])
GSPACE=[np.block([[Z2,s],[-s,Z2]]) for s in PAULI]


def projected_lapse(qvec,mass,ff):
    """Positive-energy spinors in metric (+---), divided by external-state norm and mass."""
    energy=np.sqrt(mass**2+np.dot(qvec,qvec)/4)
    sigma_dot_p=np.tensordot(qvec/2,PAULI,axes=1)
    outgoing=np.vstack((I2,sigma_dot_p/(energy+mass)))*np.sqrt(energy+mass)
    incoming=np.vstack((I2,-sigma_dot_p/(energy+mass)))*np.sqrt(energy+mass)
    # Indices of the transferred momentum in i sigma^(0 i) Delta_i are covariant.
    contracted=sum((-.5*(G0@g-g@G0))*(-q) for q,g in zip(qvec,GSPACE))
    A,J,D=ff
    tensor=(A*energy**2/mass+D*np.dot(qvec,qvec)/(4*mass))*np.eye(4)+J*energy/mass*contracted
    return float(np.trace(outgoing.conj().T@G0@tensor@incoming).real/(4*energy*mass))


def main(inputs,dest):
    src=json.loads(Path(inputs).read_text())
    p=src["gff_parameters"]
    m=p["ensemble_am"]*p["hbar_c_GeV_fm"]/p["lattice_spacing_fm_approx"]
    coeff=src["quark_gluon_fit_parameters"]
    def form(q2):
        d=[];z=[]
        cut=4*p["pion_mass_GeV_approx"]**2
        t0=cut*(1-np.sqrt(1+4/cut))
        root,ref=np.sqrt(cut+q2),np.sqrt(cut-t0)
        coordinate=(root-ref)/(root+ref)
        for name in ("A","J","D"):
            dipole=zexp=0.
            for comp in ("q","g"):
                amp,scale=coeff[name][comp]["dipole"]
                dipole+=amp[0]/(1+q2/scale[0]**2)**2
                zexp+=sum(val[0]*coordinate**i for i,val in enumerate(coeff[name][comp]["z_expansion"]))
            d.append(dipole);z.append(zexp)
        return np.array(d),np.array(z)
    direction=np.array([1,2,3])/np.sqrt(14)
    rows=[]
    for q2 in (0,.1,.25,.5,1.,2.):
        w=q2/(4*m**2)
        components=np.array([1+w,-2*w,w])
        def envelope():
            # Triangle inequality for a first-order standard deviation with arbitrary covariance.
            bound=0.
            for factor,name in zip(components,("A","J","D")):
                for comp in ("q","g"):
                    (a,sa),(s,ss)=coeff[name][comp]["dipole"]
                    x=1+q2/s**2
                    bound+=abs(factor)*(sa/x**2+abs(4*a*q2/s**3/x**3)*ss)
            return bound
        dip,z=form(q2)
        values={}
        for name,ff in (("dipole",dip),("z_expansion",z)):
            direct=projected_lapse(direction*np.sqrt(q2),m,ff)
            energy=float(components@ff)
            assert abs(direct-energy)<2e-14
            values[name]={"A_J_D":ff.tolist(),"energy_over_mass":energy,"explicit_spinors":direct}
        rows.append({"Q2_GeV2":q2,"models":values,"dipole_first_order_marginal_error_envelope":envelope()})
    A,J,D=form(0)[0]
    slope=sum(-2*coeff["A"][c]["dipole"][0][0]/coeff["A"][c]["dipole"][1][0]**2 for c in ("q","g"))
    r2=-6*(slope+(A-2*J+D)/(4*m**2))*p["hbar_c_GeV_fm"]**2/A
    def normalized(q):
        ff=form(q)[0]
        return float((ff[0]+q*(ff[0]-2*ff[1]+ff[2])/(4*m*m))/A)
    finite=(-3*normalized(0)+4*normalized(.00001)-normalized(.00002))/.00002
    assert abs(r2+6*finite*p["hbar_c_GeV_fm"]**2)<1e-8
    mass,unc=src["mass_MeV_value_and_standard_uncertainty"]
    result={"physical_experimental_proton_mass_MeV":[mass,unc],"relative_mass_uncertainty":unc/mass,
            "approximate_GFF_ensemble_mass_GeV":m,"measured_fit_totals":src["forward_total_fit_A_J_D"],
            "forward_ward":{"A":1,"J":.5,"B":0,"spinor_at_unit_A":projected_lapse(np.zeros(3),mass,[1,.5,-3])},
            "Breit_density_dipole_radius_fm_central":float(np.sqrt(r2)),
            "example_fractional_finite_size_at_inverse_Mpc":r2/(6*(3.0856775814913673e37)**2),
            "finite_momentum":rows,"caveat":"Lattice fit predictions. Dipole envelope is a worst-correlation linear propagation of published marginals, not a joint confidence interval. Approximate ensemble scale is held fixed."}
    Path(dest).write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print("WARD",result["measured_fit_totals"],"radius",np.sqrt(r2),"Q2 0.25",rows[2]["models"])


if __name__=="__main__":
    main(*sys.argv[1:])
