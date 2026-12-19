"""Forward geometry and compatibility with the published ACT+BOSS measurement PDFs."""
from pathlib import Path
import json
import numpy as np
from scipy.special import ndtr
from scipy.integrate import cumulative_trapezoid
from constrained_matter import calibration
from constrained_growth import Background,project,FID,growth,windows

V=Path(__file__).resolve().parents[1]
BAND_EDGES=np.array([48,59,71,87,106,129,157,191,233,283,345,420])
BAND_CENTERS=(BAND_EDGES[:-1]+BAND_EDGES[1:]-1)/2
POPS={'LOWZ':(.316,BAND_CENTERS[:8]),'CMASS':(.555,BAND_CENTERS)}


def projected(sample,z,ell,bg,fid,model,**kw):
    return project(bg,fid,sample,z,ell.tolist(),free=model=='free',**kw)


def score_at(x,sample,method,model_fraction):
    m=sample['points'][method];e=np.asarray(m['E_G']);p=np.asarray(m['density'])
    # The published systematics are represented as one fractional calibration shift
    # per population. We also evaluate the statistical-only PDF.
    nodes,weights=np.polynomial.hermite.hermgauss(18)
    factor=1+np.sqrt(2)*model_fraction*nodes
    return float(np.sum(weights*np.interp(x*factor,e,p,left=0,right=0))/np.sqrt(np.pi))


def summarize(w,rows,datum,pop):
    projected_values=np.array([np.mean(r['projection']) for r in rows])
    point=np.array([r['point'] for r in rows])
    def quantiles(x):
        order=np.argsort(x);return np.interp([.16,.5,.84],np.cumsum(w[order])-w[order]/2,x[order]).tolist()
    def avg(xs):return float(np.sum(w*np.array(xs)))
    sys_frac=.04 if pop=='LOWZ' else .03
    def overlap(vals,method='simulation',frac=sys_frac):
        return avg([score_at(v,datum,method,frac) for v in vals])
    # Wenzl's two covariance choices are separate checks of the same data.
    band=np.array([r['projection'] for r in rows])
    return dict(projected_q16_50_84=quantiles(projected_values),effective_point_q16_50_84=quantiles(point),
        f_q16_50_84=quantiles(np.array([r['f'] for r in rows])),
        mu_q16_50_84=quantiles(np.array([r['mu'] for r in rows])),
        simulation_density_overlap=overlap(projected_values),analytic_density_overlap=overlap(projected_values,'analytic'),
        statistical_only_overlap=overlap(projected_values,'simulation',0),point_overlap=overlap(point),
        mean_band_predictions=list(w@band),ell_mixing_envelope_median=max(quantiles(np.ptp(band,axis=1))[1],0.),
        positive_power_envelope_at_median=[float(x) for x in rows[np.searchsorted(np.cumsum(w),.5)]['bounds']],
        minimum_scale_inside_horizon=float(min(r['subhorizon_min'] for r in rows)),
        smallest_parent_sound_horizon_ratio=(min(r['parent_sound_horizon_min'] for r in rows) if rows[0]['parent_sound_horizon_min'] is not None else None))


def evaluate(n=71):
    surveys=json.loads((V/'inputs/constrained-boss-windows.json').read_text())['samples']
    observed=json.loads((V/'inputs/constrained-act-curves.json').read_text())['populations']
    x,w,_=calibration(701)
    fid=Background(FID,'lcdm')
    all_rows={};diagnostics={}
    for kind,prior in [('horizon',w[0]),('free',w[0]),('lcdm',w[1])]:
        qs=(np.arange(n)+.5)/n
        grid=np.interp(qs,np.cumsum(prior)-prior/2,x)
        stored={pop:[] for pop in POPS}
        for om in grid:
            bg=Background(float(om),'lcdm' if kind=='lcdm' else 'horizon')
            for pop,(z,ell) in POPS.items():
                stored[pop].append(projected(surveys[pop],z,ell,bg,fid,kind))
        all_rows[kind]={pop:summarize(np.ones(n)/n,stored[pop],observed[pop],pop) for pop in POPS}
        central=Background(float(grid[n//2]),'lcdm' if kind=='lcdm' else 'horizon')
        diagnostics[kind]={}
        for pop,(z,ell) in POPS.items():
            baseline=stored[pop][n//2];m=np.mean(baseline['projection'])
            variations={}
            for key,cfg in [('initial_50',{'initial_z':50}),('initial_180',{'initial_z':180}),('riccati',{'riccati':True}),
                            ('coarse_z',{'delta':4}),('north',{'cap':'North'}),('south',{'cap':'South'}),
                            ('bias_up',{'bias_slope':1}),('bias_down',{'bias_slope':-1}),
                            ('tilt_up',{'tilt':1.165}),('tilt_down',{'tilt':.765}),('rsd_redshift_weight',{'match_rsd':True})]:
                r=projected(surveys[pop],z,ell,central,fid,kind,**cfg)
                variations[key]=float(np.mean(r['projection'])/m-1)
            assert abs(variations['riccati'])<1e-7
            diagnostics[kind][pop]=dict(omega=float(grid[n//2]),central=baseline,relative_variations=variations,
                                       mu_internal_check=central.muidentity,
                                       published_effective_z=z,reconstructed_effective_z=baseline['effective_z'])
    return all_rows,diagnostics


def run():
    s,d=evaluate()
    reduced,_=evaluate(35)
    odds={p:{k:s[k][p]['simulation_density_overlap']/s['lcdm'][p]['simulation_density_overlap']
                for k in ('horizon','free')} for p in POPS}
    err=max(abs(reduced[m][p]['simulation_density_overlap']/s[m][p]['simulation_density_overlap']-1) for m in s for p in POPS)
    assert err < .018
    ref={p:FID/float(growth(Background(FID,'lcdm'),[z])[1][0]) for p,(z,ells) in POPS.items()}
    assert abs(ref['LOWZ']-.452)<.006 and abs(ref['CMASS']-.401)<.006
    out=dict(models=s,diagnostics=d,fiducial_point_check=ref,marginal_density_ratios=odds,
        quadrature_relative_error=err,parameter_midpoint_quantiles=71,
        interpretation='Each sample uses its own published ACT ratio PDF, including the internal cross covariance from 400 simulations. These are density-compatibility ratios conditional on the forward model. No joint likelihood or joint Bayes factor is constructed for samples sharing a sky and a microwave map. Angular compression weights were not released with Fig. 13. All retained bands and strictly positive power bounds are reported; a full multipole RSD/Alcock-Paczynski refit and rederivation of magnification would be required for a survey-level model likelihood.')
    (V/'results/constrained-lensing.json').write_text(json.dumps(out,indent=2)+'\n')
    print('LENSING',json.dumps(dict(ratios=odds,grid_error=err,fid=ref,medians={k:{p:s[k][p]['projected_q16_50_84'] for p in POPS} for k in s})))
if __name__=='__main__':run()
