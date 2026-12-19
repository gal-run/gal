"""Independent tests of transfer rank, late projection, numerical convergence and positivity."""
from pathlib import Path
import json
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from cone_windows import grid
from cone_opt import hats,aggregate
from cone_survey import Survey
V=Path(__file__).resolve().parents[1]
def history(g,key,z,k):
    H=RegularGridInterpolator((g['z'],np.log(g['k'])),g[key].astype(float))
    return H(np.column_stack((np.broadcast_to(z,k.shape),np.log(k))))
def triple(g,k,z):
    return np.column_stack([history(g,t,z,k) for t in ('delta_m','weyl','dweyl_dchi')])
def mode_rows(R,S,G):
    rows=[]
    for r,s,g in zip(R,S,G):
        divisor=np.maximum(abs(g),np.finfo(float).tiny);T=np.column_stack((r,s))/divisor[:,None];v=g/divisor
        u,sv,_=np.linalg.svd(T,full_matrices=True);w=u[:,-1]
        det=np.linalg.det(T[:2]);vec=np.linalg.solve(T[:2],v[:2]);P=np.outer(vec,vec)
        # This works for the rank-one GR realization and for an arbitrary positive target.
        U=T[:2];target=np.array([[1.,.3],[.3,.8]])
        inv=np.linalg.inv(U);P2=inv@target@inv.T
        check=float(np.max(abs(U@P2@U.T-target)))
        rows.append(dict(singular_values=sv.tolist(),normalized_rival_null=float(abs(w@v)/np.linalg.norm(v)),
            null_response_max=float(max(abs(w@T))),inverse_det=float(det),two_channel_residual=check,
            mimicking_RR_RS_SS=[float(P[0,0]),float(P[0,1]),float(P[1,1])],third_mismatch=float(T[2]@vec-v[2])))
    return rows
def main():
    models={'regular':('regular-early','pure-early','quarter-early'),'bridge':('bridge-early','bridgepure-early','bridgequarter-early'),
            'cold':('cold-early','coldpure-early','coldquarter-early')}
    k=np.array([.001,.003,.007,.015,.035,.07]);G=grid('gr');ret={}
    gr=Survey('gr');grobs=gr.assess(gr.K[:,0].sum(axis=1));res=json.loads((V/'results/cone-survey.json').read_text())
    for m,(r,s,t) in models.items():
        A=grid(r);B=grid(s);D=grid(t)
        controls={}
        for q in ('delta_m','weyl','dweyl_dchi'):
            y=D[q].astype(float);x=A[q].astype(float)+.25*B[q].astype(float)
            norm=np.maximum(np.max(abs(y),axis=0),1e-30)
            controls[q]={'rms':float(np.sqrt(np.mean(((x-y)/norm)**2))),'max':float(np.max(abs(x-y)/norm))}
        byz={str(z):mode_rows(triple(A,k,z),triple(B,k,z),triple(G,k,z)) for z in (.55,1.5,2.5)}
        aps=np.load(V/'inputs/cone-windows'/(m+'-2048.npz'));apg=np.load(V/'inputs/cone-windows/gr-2048.npz')
        keys=list(aps['tracers']);idx=[keys.index(n) for n in ('T','qso1','qso2')];q=aps['q']
        wt=np.gradient(np.log(q))*2.1e-9*(q/.05)**-.035;wt[[0,-1]]*=.5
        sky={}
        for ell in (6,15,35,72):
            aq=aps['maps'+str(ell)][:,idx,:].astype(float);g=apg['maps'+str(ell)][0,idx,:].astype(float)
            C=np.einsum('mik,mjk,k->ij',aq,aq,wt);gscale=np.sqrt(np.diag(C))
            Z=aq/gscale[None,:,None];W=C/np.outer(gscale,gscale)
            # Select the k where GR contributes the largest power to these normalized maps.
            i=int(np.argmax(np.sum((g/gscale[:,None])**2,axis=0)*wt));T=Z[:,:,i].T
            u=np.linalg.svd(T,full_matrices=True)[0][:,-1];v=g[:,i]/gscale
            sky[str(ell)]=dict(k_at_peak=float(q[i]),fixed_null_rival=float(abs(u@v)/np.linalg.norm(v)),
                integrated_corr_eigenvalues=np.linalg.eigvalsh(W).tolist(),determinant=float(np.linalg.det(W)),
                fixed_null_after_window=float(u@W@u))
        survey=Survey(m);alt=Survey('regular-fine',4096) if m=='regular' else None
        chk={}
        for key in ('gr-12-calibrated','gr-80-free','data-12-calibrated','joint-12'):
            state=np.array(res[m][key]['state']);h=hats(A['k'],len(state))@state
            ia=abs(A['z']-1.5).argmin();dr,ds=A['delta_m'][ia],B['delta_m'][ia]
            p=2.1e-9*(A['k']/.05)**-.035*(h[:,0]*dr**2+2*h[:,1]*dr*ds+h[:,2]*ds**2)
            chk[key]=dict(max_dimensionless_matter_power=float(np.max(p[A['k']<=.12*.7])),redshift=float(A['z'][ia]))
            if alt is not None:
                x=state.ravel();mean=aggregate(survey.K,survey.k,len(state))@x;fine=aggregate(alt.K,alt.k,len(state))@x
                b,_=survey.bias(mean);err=(mean-fine)*survey.factors(b)/np.sqrt(np.diag(survey.cov))
                chk[key]['fine_max_band_sigma']=float(np.max(abs(err[survey.linear])))
                chk[key]['fine_quasar_chi2']=alt.assess(fine)['quasar12']
        ret[m]=dict(ideal=byz,same_mode_superposition=controls,angular=sky,late_solution_checks=chk)
        print('RANK',m,'fixed',byz['1.5'][4]['normalized_rival_null'],'window',sky['15'],'mixture',controls,'convergence',chk['gr-80-free'],flush=True)
    out=dict(k_Mpc_inverse=k.tolist(),channels=['total matter density','Phi+Psi','d(Phi+Psi)/dchi'],gr_tomography=grobs,models=ret)
    (V/'results/cone-identify.json').write_text(json.dumps(out,allow_nan=False,separators=(',',':'))+'\n')
if __name__=='__main__':main()
