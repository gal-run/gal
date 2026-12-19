"""Profile the shared velocity field and its halo response with matched observation operators."""
from time import monotonic

import numpy as np
from scipy.sparse.linalg import LinearOperator, cg

from joint_halo_operator import Fourier, Sample, mode_multiplier
from staggered_operator import Modes


HIGH=.182
RIDGE=2e-7
MODELS=("band","shared","separate")


def weights(mask,cells=None):
    mask=np.asarray(mask,bool)
    assert np.any(mask)
    a=mask.astype(float)
    if cells is not None:
        count=np.bincount(cells[mask],minlength=64)
        a[mask]/=count[cells[mask]]
    a/=a.sum()
    return a


def mean_square(z,w):
    return float(np.sum(w[:,None]*z*z))


def conditional_sigma(scores):
    values=np.asarray(scores,float)
    centered=values-values.mean()
    return float(np.linalg.norm(centered)*np.sqrt(len(values)/(len(values)-1)))


def transfer(beta,project):
    x,w,_,_=project
    basis=np.vstack((np.ones(len(x)),x*x,x**4)).T
    b=1+basis@beta
    if np.any(b<=1e-6):
        return None,None
    return float(np.log(b)@w),basis.T@(w/b)


class JointFit:
    def __init__(self,L,particles,halos,kind,project,maxiter=180,ridge=RIDGE,max_k=HIGH,max_outer=6):
        assert kind in MODELS
        self.kind=kind
        self.L=L
        self.modes=Modes(L,0.,.10 if kind=="band" else max_k)
        f=Fourier(self.modes)
        self.particle=Sample(particles,f)
        self.halo=Sample(halos,f)
        self.polynomial=mode_multiplier(self.modes)
        self.n=self.modes.coefficients
        q=self.modes.k>.10
        self.extra=np.r_[np.zeros(3,bool),q,q] if kind=="separate" else np.zeros(self.n,bool)
        self.latent=self.n+int(np.count_nonzero(self.extra))
        self.project=project
        self.maxiter=maxiter
        self.ridge=ridge
        self.max_outer=max_outer
        scale=np.full(self.latent,1.)
        scale[:3]=1/np.sqrt(2)
        scale[np.flatnonzero(self.extra)]=np.sqrt(2.)
        scale[self.n:]=np.sqrt(2.)
        self.scale=scale

    def factor(self,beta):
        x=1+beta@self.polynomial
        x[self.extra]=0
        return x

    def hcoef(self,field,fac):
        c=field[:self.n]*fac
        c[self.extra]=field[self.n:]
        return c

    def obs(self,field,fac):
        return self.particle.forward(field[:self.n]), self.halo.forward(self.hcoef(field,fac))

    def adj(self,p,h,fac):
        a=self.particle.transpose(p)
        b=self.halo.transpose(h)
        return np.r_[a+fac*b,b[self.extra]]

    def jacobian(self,field):
        return np.stack([self.halo.forward(field[:self.n]*u) for u in self.polynomial],axis=-1)

    def solve(self,fac,wp,wh,yp,yh,anchor=None,J=None,guess=None,precondition=None):
        both=J is not None
        if both:
            scale=np.r_[self.scale,1/np.sqrt(np.maximum(np.einsum("n,nij,nij->j",wh,J,J),1e-8))]
        else:
            scale=self.scale
        left=yp*wp[:,None];right=yh*wh[:,None]
        rhs=self.adj(left,right,fac)
        if anchor is not None:
            rhs-=self.ridge*anchor
        if both:
            rhs=np.r_[rhs,np.einsum("nij,ni->j",J,right)]
        def product(c):
            f=c*scale
            m=f[:self.latent]
            p,h=self.obs(m,fac)
            if both:
                h+=np.einsum("nij,j->ni",J,f[self.latent:])
            p*=wp[:,None];h*=wh[:,None]
            dest=self.adj(p,h,fac)+self.ridge*m
            if both:
                dest=np.r_[dest,np.einsum("nij,ni->j",J,h)]
            return dest*scale
        size=len(scale)
        rhs=rhs*scale
        count=[0]
        M = None if precondition is None else precondition(scale)
        def count_each(_):
            count[0]+=1
        found,flag=cg(LinearOperator((size,size),matvec=product,dtype=float),
                      rhs,x0=None if guess is None else guess/scale,rtol=2e-7,atol=0.,
                      maxiter=self.maxiter,callback=count_each,M=M)
        relative=float(np.linalg.norm(product(found)-rhs)/max(np.linalg.norm(rhs),1e-30))
        if flag<0 or not np.isfinite(relative):
            raise ArithmeticError("Joint velocity solve failed with a nonfinite normal residual")
        return found*scale,dict(converged=bool(flag==0),steps=count[0],relative_residual=relative)

    def halo_weight(self, pick):
        return weights(pick,self.halo.cells)

    def fit(self,yp,yh,pick_particle,pick_halo,profile=True):
        stamp=monotonic()
        wp=weights(pick_particle)
        wh=self.halo_weight(pick_halo)
        beta=np.zeros(3)
        field,first=self.solve(self.factor(beta),wp,wh,yp,yh)
        log=[first]
        moves=[]
        stationary=False
        stop_on_failure = getattr(self, "stop_on_failure", False)
        for _ in range(self.max_outer):
            if stop_on_failure and not log[-1]["converged"]:
                break
            fac=self.factor(beta)
            v1,v2=self.obs(field,fac)
            a=yp-v1;b=yh-v2
            jac=self.jacobian(field)
            rate,receipt=self.solve(fac,wp,wh,a,b,anchor=field,J=jac)
            log.append(receipt)
            if stop_on_failure and not receipt["converged"]:
                break
            dm,dB=rate[:self.latent],rate[self.latent:]
            step_B=transfer(beta,self.project)[0]
            cost=mean_square(a,wp)+mean_square(b,wh)+self.ridge*np.dot(field,field)
            chosen=None
            for step in (1.,.5,.25,.125,.0625):
                mb=beta+step*dB
                newer,_=transfer(mb,self.project)
                if newer is None:
                    continue
                mf=field+step*dm
                t1,t2=self.obs(mf,self.factor(mb))
                trial=mean_square(yp-t1,wp)+mean_square(yh-t2,wh)+self.ridge*np.dot(mf,mf)
                if trial<=cost*(1+1e-12):
                    chosen=(mf,mb,newer,trial,step)
                    break
            if chosen is None:
                stationary=bool(np.linalg.norm(dB)<3e-6)
                break
            prior_beta = beta
            candidate_norm = float(chosen[-1]*np.linalg.norm(dB))
            stationary = abs(chosen[2]-step_B)<2e-8 and candidate_norm<8e-6
            mix = getattr(self, "mix", None)
            mixed = False
            if mix is not None and not stationary:
                chosen, mixed = mix(beta, chosen, yp, yh, wp, wh)
            field,beta,current,trial,step=chosen
            moves.append(dict(coefficient_step_norm=float(np.linalg.norm(beta-prior_beta)),signed_B=current,
                             weighted_loss=trial,step_fraction=step))
            if mixed:
                moves[-1]["accepted_mixing"] = True
            if stationary:
                break
        fac=self.factor(beta)
        p,h=self.obs(field,fac)
        residp,residh=yp-p,yh-h
        value,grad=transfer(beta,self.project)
        q=dict(beta=beta.tolist(),node_B=value,optimizer_stationary=stationary,linear_solves=log,history=moves,
               field_columns=self.latent,role_rows=[int(np.sum(pick_particle)),int(np.sum(pick_halo))],
               selected_particle_rms_kms=float(np.sqrt(mean_square(residp,wp)/3)),
               selected_halo_rms_kms=float(np.sqrt(mean_square(residh,wh)/3)),
               ridge=self.ridge,grid=self.particle.base.n)
        for label,sel,r in (("particle",~pick_particle,residp),("halo",~pick_halo,residh)):
            q[f"heldout_{label}_rows"]=int(sel.sum())
            q[f"heldout_{label}_rms_kms"]=float(np.sqrt(np.mean(r[sel]**2))) if np.any(sel) else None
        if profile:
            if stop_on_failure and not all(s["converged"] for s in log):
                q.update(profile_identified=False, profile_solves=[])
            else:
                q.update(self.profile(field,fac,wp,wh,residp,residh,grad))
        q["valid"]=bool(value is not None and q.get("profile_identified",True) and stationary and all(z["converged"] for z in log))
        q["wall_seconds"]=monotonic()-stamp
        return q,field

    def profile(self,field,fac,wp,wh,p_error,h_error,grad):
        J=self.jacobian(field)
        projections=[]
        logs=[]
        null=np.zeros_like(p_error)
        h_projected=[]
        score=np.zeros((64,3))
        for i in range(3):
            co,s=self.solve(fac,wp,wh,null,J[:,:,i])
            logs.append(s)
            if getattr(self, "stop_on_failure", False) and not s["converged"]:
                return dict(profile_identified=False, profile_solves=logs)
            p,h=self.obs(co,fac)
            sides=(J[:,:,i]-h,-p)
            h_projected.append(sides[0])
            for k,b,r,w in ((self.halo.cells,sides[0],h_error,wh),
                            (self.particle.cells,sides[1],p_error,wp)):
                score[:,i]+=np.bincount(k,weights=(b*r).sum(axis=1)*w,minlength=64)
            projections.append(float(np.sum(wp[:,None]*p*p)+np.sum(wh[:,None]*sides[0]**2)))
        reduced=np.einsum("n,nij,nik->jk",wh,J,np.stack(h_projected,axis=-1))
        reduced=(reduced+reduced.T)/2
        raw=np.einsum("n,nij,nik->jk",wh,J,J)
        diag=np.sqrt(np.maximum(raw.diagonal(),1e-30))
        eig=np.linalg.eigvalsh(reduced/diag[:,None]/diag[None,:])
        valid=bool(np.isfinite(eig).all() and eig[0]>1e-10 and abs(eig[-1])>1e-8 and all(x["converged"] for x in logs))
        report=dict(profile_identified=valid,profile_solves=logs,
                    normalized_profile_information_eigenvalues=eig.tolist(),projected_curvature=reduced.tolist(),
                    tangent_information_retained=(np.asarray(projections)/np.maximum(raw.diagonal(),1e-30)).tolist(),
                    block_scores=score.tolist(),projection_gradient=grad.tolist())
        if valid:
            v=score @ np.linalg.solve(reduced,grad)
            report.update(block_influence=v.tolist(),internal_sigma=conditional_sigma(v))
        return report


def paired(a,b):
    if not a.get("valid") or not b.get("valid"):
        return dict(valid=False)
    val=a["node_B"]-b["node_B"]
    error=conditional_sigma(np.asarray(a["block_influence"])-np.asarray(b["block_influence"]))
    return dict(valid=True,node_shift=val,internal_paired_sigma=error,upper_abs_approx95=abs(val)+1.96*error)
