"""Extract the numerical Table 1 of the published Local Group study and fit a projected flow control."""
import argparse,hashlib,json,re,tarfile
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from core_initial import V,write
URL='https://arxiv.org/src/0811.4610'
SHA='d1dd0949501dc1098810a08520b6f7ab0f163585157cec025d4bb2570497768e'
def extract(source):
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SHA
    with tarfile.open(source,'r:gz') as f:
        tab=f.extractfile('table1').read()
    rows=[]
    def numbers(z):return [float(q) for q in re.findall(r'[-+]?(?:\d+\.\d*|\.\d+|\d+)',z.replace('$',''))]
    for line in tab.decode('latin1').splitlines():
        col=[s.strip() for s in line.split('&')]
        if len(col)!=12:continue
        coord=col[1].replace('$','').replace(' ','')
        m=re.fullmatch(r'(\d{2})(\d{2})(\d{2}(?:\.\d+)?)([+-])(\d{2})(\d{2})(\d{2})',coord)
        if not m:continue
        h,mi,se,sign,d,dm,ds=m.groups();ra=(int(h)+int(mi)/60+float(se)/3600)*15;dec=(int(d)+int(dm)/60+int(ds)/3600)*(-1 if sign=='-' else 1)
        vh=numbers(col[2]);vlg=numbers(col[3]);d,ed=numbers(col[4]);r=numbers(col[5])[0]
        rows.append(dict(name=col[0],RA_deg=ra,Dec_deg=dec,Vhel_km_s=vh[0] if vh else None,sigma_v_km_s=vh[1] if vh else None,VLG_km_s=vlg[0] if vlg else None,D_MW_Mpc=d,sigma_D_Mpc=ed,D_055_Mpc=r))
    assert len(rows)==31 and sum(z['VLG_km_s'] is not None for z in rows)==30,(len(rows),[z['name'] for z in rows])
    return dict(doi='10.1111/j.1365-2966.2008.14300.x',author_source=URL,archive_sha256=SHA,table_sha256=hashlib.sha256(tab).hexdigest(),table='1',rows=rows)
def fit(rows,fraction,dipole=False):
    obs=[r for r in rows if r['VLG_km_s'] is not None]
    A=lambda k:np.array([r[k] for r in obs]);ra=np.deg2rad(A('RA_deg'));dec=np.deg2rad(A('Dec_deg'))
    sky=np.array([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]).T
    # Baseline adopted M31 direction and distance; comparing the tabulated D_0.55 tests geometry and rounding.
    rr,dd=np.deg2rad([10.6847,41.269]);angle=sky@np.array([np.cos(dd)*np.cos(rr),np.cos(dd)*np.sin(rr),np.sin(dd)])
    distance=A('D_MW_Mpc');sD=A('sigma_D_Mpc');v=A('VLG_km_s');ev=A('sigma_v_km_s')
    def geom(D):
        a=.77*fraction;R=np.sqrt(D*D+a*a-2*D*a*angle)
        return R,(D-a*angle)/R
    def model(D,H,R0):
        R,projection=geom(D);return projection*H*(R-R0**1.5/np.sqrt(R))
    def evaluate(x,return_dipole=False):
        H,R0,sig=x[:3];pred=model(distance,H,R0)
        h=1e-5;grad=(model(distance+h,H,R0)-model(distance-h,H,R0))/(2*h)
        var=ev**2+sig**2+(sD*grad)**2
        drift=np.linalg.lstsq(sky/np.sqrt(var)[:,None],(v-pred)/np.sqrt(var),rcond=None)[0] if dipole else np.array([])
        if return_dipole:return drift
        if dipole:pred=pred+sky@drift
        return float(.5*np.sum(np.log(2*np.pi*var)+(v-pred)**2/var))
    nll=evaluate;start=[75.,.95,25.];bounds=[(20,140),(.2,1.8),(1,100)]
    opt=minimize(nll,start,bounds=bounds,method='Nelder-Mead',options={'maxiter':6000,'xatol':5e-7,'fatol':1e-8})
    check=minimize(nll,opt.x,bounds=bounds,method='L-BFGS-B');assert opt.success and abs(check.fun-opt.fun)<1e-5
    return dict(barycentre_fraction=fraction,allow_residual_velocity_dipole=dipole,H_km_s_Mpc=float(opt.x[0]),R0_Mpc=float(opt.x[1]),sigma_v_km_s=float(opt.x[2]),dipole_km_s=evaluate(opt.x,True).tolist(),nll=float(opt.fun),tabulated_distance_max_difference_Mpc=float(max(abs(geom(distance)[0]-A('D_055_Mpc')))))
def main():
    p=argparse.ArgumentParser();p.add_argument('--author-archive',type=Path);args=p.parse_args();file=V/'inputs/core-local-catalog.json'
    if args.author_archive:file.write_text(json.dumps(extract(args.author_archive),allow_nan=False,indent=2)+'\n')
    blob=file.read_bytes();o=json.loads(blob);assert o['archive_sha256']==SHA
    fits=[fit(o['rows'],f,d) for f in (.50,.55,.60) for d in (False,True)]
    write('catalog-check',dict(input_sha256=hashlib.sha256(blob).hexdigest(),tabulated=31,measured_velocities=30,controls=fits,
        scope='Exploratory three-parameter radial-velocity law with projected distance errors, a fixed M31 distance and fixed published LG-frame velocities. It is not the original nonlinear authors fit or a likelihood for the physical scalar action. Barycentre and dipole runs are sensitivity controls.'))
    print('CATALOG',[(q['barycentre_fraction'],q['allow_residual_velocity_dipole'],q['R0_Mpc'],q['sigma_v_km_s']) for q in fits])
if __name__=='__main__':main()
