"""Reanalyze four-dimensional causal and Euclidean triangulations at their simulated volumes."""
from math import log,pi,sqrt
from pathlib import Path
import json
import numpy as np
from scipy.linalg import cholesky,solve_triangular
from scipy.optimize import least_squares
from gravity_running import A,B,K,Y0,CONFIG,slope

def causal():
    measure={}
    for label,points in CONFIG["causal_fig5"].items():
        pts=np.asarray(points);x,y,low,high=pts.T;lx=np.log(x);ly=np.log(y)
        design=np.column_stack((np.ones(len(x)),lx-lx.mean()))
        beta=np.linalg.lstsq(design,ly,rcond=None)[0]
        alt=np.polyfit(lx,ly,1)[0];assert abs(alt-beta[1])<1e-13
        omit=[float(np.polyfit(np.delete(lx,i),np.delete(ly,i),1)[0]) for i in range(len(x))]
        omega0=(3/(8*pi*pi))**.25
        product=y/(np.sqrt(x)*omega0**2*(24*pi/sqrt(24*pi*pi)))
        measure[label]=dict(unweighted_exponent=beta[1],published_exponent=.54 if label=="blob" else .58,
            published_sigma=.04,volume_range=[min(x),max(x)],leave_one_out=omit,
            fractional_change_product=float(product[-1]/product[0]-1),
            dimensionless_product=product.tolist(),using_published_radius=(3*product).tolist(),product_formula="geometric Eq. 41 and S4 radius in Planck units")
    return measure

def bare():
    blocks={}
    for row in CONFIG["bare_ensembles"]:blocks.setdefault((row["group"],row["beta"]),[]).append(row)
    fits=[]
    for (group,beta),rows in sorted(blocks.items()):
        data=[r for r in rows if not r["flag"]]
        n=np.array([r["N"] for r in data]);x=1/np.sqrt(n)
        y,e=np.array([r["kappa4"] for r in data]).T
        X=np.column_stack((np.ones(len(x)),x));par=np.linalg.lstsq(X/e[:,None],y/e,rcond=None)[0]
        weight=e**-2;dx=x-np.average(x,weights=weight);s=sum(weight*dx*(y-np.average(y,weights=weight)))/sum(weight*dx**2)
        assert abs(s-par[1])<1e-9
        fits.append(dict(kappa2=group,beta=beta,n=len(n),kappa4_infinite=par[0],finite_volume_slope=par[1],
            slope_sigma=1/sqrt(sum(weight*dx**2)),chi2=float(sum(((y-X@par)/e)**2)),dof=len(n)-2))
    return fits

def fit_edt():
    data=CONFIG["euclidean_tab21"];unique=sorted({r["group"] for r in data})
    groups=np.array([unique.index(r["group"]) for r in data]);n=np.array([r["N"] for r in data])
    eta=np.array([CONFIG["eta_infinite"][str(g)] for g in unique])
    rods=[CONFIG["newton"][str(g)]["a_rel"] for g in unique]
    a=np.array([r[0] for r in rods]);ae=np.array([r[1] if len(r)>1 else 0 for r in rods])
    x=np.sqrt(n*sqrt(5)/96*eta[groups,0])*a[groups]**2
    sx=np.hypot(.5*eta[:,1]/eta[:,0],2*ae/a)
    arows=np.array([r["nu"] for r in data]);y,stat,shared=arows.T
    stat=np.where(stat==0,.005,stat) # zero printed errors are rounded to two decimals in excluded rows
    C=np.diag(stat**2)+(groups[:,None]==groups)*np.outer(shared,shared)
    keep=np.array([r["fig14"] for r in data]);held=np.zeros(len(x),dtype=bool)
    for g in range(4):held[np.where(keep & (groups==g))[0][-1]]=True
    # Verify the chosen source rows against independent original vector marker coordinates.
    idx=np.where(keep)[0];xy=np.array([data[i]["figure_xy"] for i in idx])
    estimated=np.polyfit(xy[:,1],y[idx],1);max_graphic_error=max(abs(np.polyval(estimated,xy[:,1])-y[idx]))
    assert max_graphic_error<.009
    x_table=x.copy()
    x_graph=x.copy()
    for i in idx:x_graph[i]=data[i]["figure_volume_sqrt"]
    def fit(mode,selection,share_x=True,figure_values=True):
        use=np.where(selection)[0];L=cholesky(C[np.ix_(use,use)],lower=True)
        def model(p):
            vx=x_graph if figure_values else x_table
            xx=vx*np.exp(sx[groups]*p[2:][groups]) if share_x else vx
            if mode=="power":return np.exp(p[0])*(xx/15.)**(-np.exp(p[1]))
            return np.exp(p[0])/np.log(np.exp(p[1])*xx)
        init=np.r_[np.log([.146,.138] if mode=="log" else [.25,1.5]),np.zeros(4)] if share_x else np.log([.146,.138] if mode=="log" else [.25,1.5])
        def residuals(p):
            d=solve_triangular(L,(model(p)-y)[use],lower=True)
            return np.r_[d,p[2:]] if share_x else d
        opt=least_squares(residuals,init,max_nfev=5000,ftol=1e-13,gtol=1e-12,xtol=1e-13)
        assert opt.success
        r=y-model(opt.x);remaining=np.where(keep&~selection)[0]
        pred=None
        if len(remaining):
            cross=C[np.ix_(remaining,use)];cov=C[np.ix_(remaining,remaining)]-cross@np.linalg.solve(C[np.ix_(use,use)],cross.T)
            innovation=r[remaining]-cross@np.linalg.solve(C[np.ix_(use,use)],r[use]);pred=float(innovation@np.linalg.solve(cov,innovation))
        return dict(parameters=np.exp(opt.x[:2]).tolist(),horizontal_pulls=opt.x[2:].tolist(),n=len(use),chi2=2*opt.cost,
            dof=len(use)-2,held_count=len(remaining),conditional_held_chi2=pred)
    fits={m:{k:fit(m,selection,sxflag) for k,selection,sxflag in [
        ("figure14",keep,True),("no_x_nuisance",keep,False),("hold_largest",keep&~held,True),("all_published",np.ones(len(x),dtype=bool),True)]} for m in ("log","power")}
    # Demonstrate a matter threshold as a hypothetical infrared matching condition only.
    ye=(.51099895/1.22089e22)**2
    scale=np.sqrt(24)*pi*CONFIG["newton"]["3.0"]["G"][0]/x
    return dict(x=x_graph.tolist(),table_x=x_table.tolist(),table_log_fit=fit("log",keep,True,False),nu=y.tolist(),combined_sigma=np.sqrt(np.diag(C)).tolist(),selected=keep.tolist(),groups=groups.tolist(),
        selected_N=[int(v) for v in n[keep]],max_reconstructed_plot_y_error=max_graphic_error,
        fits=fits,threshold_test=dict(physical_scale_y=ye,cosmic_no_threshold=slope(Y0),cosmic_with_threshold=slope(Y0+ye),
        max_log_scale_displacement_in_all_simulations=float(np.max(np.log1p(ye/scale)))))
def run():
    return dict(causal=causal(),finite_volume=bare(),euclidean=fit_edt())
if __name__=="__main__":print(json.dumps(run(),indent=2))
