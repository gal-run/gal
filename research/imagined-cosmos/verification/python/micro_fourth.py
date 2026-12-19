"""Check the sign of the fourth-mode vacuum source at eight central rank-two spectra."""
from math import pi
from micro_inverse import sectors
from micro_moment import images
from micro_neutrino import masses,osc
from micro_thermal import read,save


def main():
    moments=read("results","micro-moment")
    reference=read("results","holonomy-response")["reference_eV4"]
    results=[]
    for branch in moments["massless_branches"]:
        if branch["n"]!=4:
            continue
        order,sector,h=branch["order"],branch["sector"],branch["h_eV"]
        m=masses(order,osc["solar"]["d21"],abs(osc[order]["d32"]))
        weights=[2 if letter=="M" else 4 for letter in sector]
        c,d,d2=sectors(m,weights,h)
        _,l,s,_,_=sum(w*images(x/h) for x,w in zip(m,weights))
        density=-(c+d/2)*h**4
        moment_density=(l-s)*h**4/12
        assert abs(moment_density/density-1)<1e-10 and abs(d2/d-13)<1e-8
        results.append(dict(order=order,sector=sector,h_eV=h,vacuum_density_eV4=density,
                            moment_density_eV4=moment_density,density_over_reference=density/reference,
                            S_over_L=s/l,cubic_endpoint=-pi*branch["signed_even_combination"]/128))
    assert len(results)==8
    save("fourth",dict(rows=results,scope="Central oscillation inputs with a massless lightest neutrino and two polarizations in that massless eigenstate. This is a check of the eight catalogued branches. A uniform sign statement over all masses requires a separate certificate."))
    print("Fourth-mode central cases",len(results),min(r["S_over_L"] for r in results),max(r["S_over_L"] for r in results))


if __name__=="__main__":main()
