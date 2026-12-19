"""Resolve the regular neighborhood of initial tilt and charge and check the numerical solver."""
from galaxy_profiles import clock, store, RGRID, designs
from scipy.stats import qmc
def fine_design():
    sample=qmc.Sobol(5,scramble=True,seed=813261).random_base2(7)
    return [(.65+3.25*x, 190*k, .34*(q-.5),8*(u-.5),.6+.95*z) for x,k,q,u,z in sample]
def main():
    rows=[]
    for i,p in enumerate(fine_design()):
        row=clock(*p,n=104);row['index']=len(designs())+i;rows.append(row)
        if i%24==0:print('REFINEMENT',i,row['status'],flush=True)
    store('fine',dict(radius=RGRID.tolist(),rows=rows))
if __name__=='__main__':main()
