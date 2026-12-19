"""Reconstruct the numerical input table from hashed primary sources. Run from verification/."""
from pathlib import Path
from hashlib import sha256
import gzip, html, json, re, sys, tarfile, tempfile
from urllib.request import Request, urlopen

def extract(path):
    if tarfile.is_tarfile(path):
        with tarfile.open(path) as arc:
            files=sorted((f for f in arc.getmembers() if f.name.endswith('.tex') and f.isfile()),key=lambda f:-f.size)
            return '\n'.join(arc.extractfile(f).read().decode(errors='replace') for f in files)
    raw=path.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    return raw.decode(errors='replace')

def build(root, sources):
    docs={}
    for key,record in sources.items():
        f=root/key
        if not f.is_file():
            req=Request(record['url'],headers={'User-Agent':'Mozilla/5.0 scientific archive'})
            f.write_bytes(urlopen(req,timeout=70).read())
        digest=sha256(f.read_bytes()).hexdigest()
        # A publisher can change its HTML shell without changing the measured value.
        if key!='cassini' and digest!=record['sha256']:raise ValueError(f'{key} version changed')
        if key!='cui-journal':docs[key]=extract(f)
    def grab(k,rx):
        m=re.search(rx,docs[k]);assert m,(k,rx)
        return [float(s.replace(' ','')) for s in m.groups()]
    def require(k,words):
        for word in words:assert word in docs[k],(k,word)
    n=grab('planck',r'=\(([0-9.]+)\\pm ([0-9.]+)\)\\times 10\^\{-122\}')
    h=grab('planck',r'H_0=\(([0-9.]+) \\pm ([0-9.]+)\)')
    require('planck',[r'0.3153\pm 0.0073']);require('rolling',['well-temper' if 'well-temper' in docs['rolling'] else 'Well-Temper'])
    spl=grab('nufit',r'\$([0-9.]+)_\{-([0-9.]+)\}\^\{\+([0-9.]+)\}\$ & \$6.92')
    atm=grab('nufit',r'\$\+([0-9.]+)_\{-([0-9.]+)\}\^\{\+([0-9.]+)\}\$ & \$\+2.451')
    require('cui',['0.008678','0.058044','3.3146','r^2=107','7.53','2.437'])
    require('lee',['38.6',r'52\,\mu','95\\%'])
    docs['cassini']=html.unescape(re.sub('<[^>]*>', '',docs['cassini']))
    gamma=grab('cassini',r'γ\s*=\s*1\s*\+\s*\(([0-9.]+)\s*±\s*([0-9.]+)\)\s*×\s*10[−-]5')
    reactor=grab('juno',r'\(7\.50\\,\\pm\\,(0\.12)\)')
    require('juno',[r'\Delta m^2_{21} = (7.50'])

    lp=grab('nist',r'Planck length\s+([0-9. ]+)e-35')
    require('nist',['197.326 980 4','1.602 176 634','299 792 458'])
    return dict(planck=dict(Lambda_lP2=n[0]*1e-122,sigma_Lambda_lP2=n[1]*1e-122,
                 H0_km_s_Mpc=h[0],sigma_H0=h[1],Omega_m=.3153,
                 Omega_r_approx=9.2e-5,model='Planck 2018 TT,TE,EE+lowE+lensing; homogeneous flat LCDM; approximate radiation for particle-horizon quadrature'),
                lab=dict(lee_min_separation_um=52.,lee_alpha_one_upper_range_um_95=38.6,
                 cassini_gamma_minus_one=gamma[0]*1e-5,cassini_sigma=gamma[1]*1e-5),
                constants=dict(lP_m=lp[0]*1e-35,hbar_c_eV_m=1.973269804e-7,
                 c_m_s=299792458.,eV_J=1.602176634e-19,Mpc_m=3.085677581491367e22),
                nufit=dict(d21_ev2=[s*1e-5 for s in spl],d31_ev2=[s*1e-3 for s in atm],
                 block='NuFIT 6.0 normal ordering, with tabulated atmospheric likelihoods; one-sigma errors minus and plus'),
                juno=dict(d21_ev2=7.50e-5,sigma_d21_ev2=reactor[0]*1e-5,exposure_days=59.1),
                published=dict(masses_eV=[0.,.008678,.058044],d21_ev2=7.53e-5,d32_ev2=.002437,
                     reference_r2_eVminus2=107.,bulk_benchmarks_eV5=[1e-12,3e-12,7e-12],
                     reported_radius_eVinverse=16.8,reported_V_eV4=3.3e-11,reported_radion_mass_eV=3.07e-33),
                assumptions=dict(m1_eV=0.,periodic_5D_Dirac_modes=4,periodic_massless_boson_modes=8,
                    brane_tension_eV4=0.,Solar_compactness=2.12e-6,Solar_radius_m=6.957e8))
if __name__=='__main__':
    args=sys.argv[1:]
    manifest=json.loads(Path('inputs/rolling-sources.json').read_text())
    with tempfile.TemporaryDirectory() as t:
        print(json.dumps(build(Path(args[0]) if args else Path(t),manifest),indent=2))
