"""Reconstruct the measurement rows from the original deuterium, maser and cluster publications."""
from pathlib import Path
import gzip,html,json,re,tarfile,hashlib
from urllib.request import Request,urlopen
def text_source(path):
    if tarfile.is_tarfile(path):
        with tarfile.open(path) as a:
            tex=sorted([m for m in a.getmembers() if m.isfile() and m.name.endswith('.tex')],key=lambda m:-m.size)
            return '\n'.join(a.extractfile(t).read().decode(errors='replace') for t in tex)
    b=path.read_bytes()
    if b.startswith(b'\x1f\x8b'):b=gzip.decompress(b)
    return b.decode(errors='replace')
def reconstruct(root,manifest):
    texts={}
    for k in ('maser','mantz','mossatable','li'):
        r=manifest['papers'][k];f=root/k
        if not f.exists():f.write_bytes(urlopen(Request(r['url'],headers={'User-Agent':'Mozilla/5.0 scientific verification'}),timeout=60).read())
        if k!='mossatable':assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
        texts[k]=text_source(f)
    t=' '.join(html.unescape(re.sub('<[^>]*>',' ',texts['mossatable'])).split())
    b=re.search(r'D\s*\+\s*3\s*ν\s*\(with new LUNA data\)\s+([\d.]+)\s*±\s*([\d.]+)\s+1.61\s+3.045',t)
    assert b
    rows=[]
    for line in texts['maser'].splitlines():
        if not re.match(r'(UGC 3789|NGC 6264|NGC 6323|NGC 5765b|CGCG 074-064|NGC 4258)\s*&',line):continue
        nm,ds,vs,*tail=line.split('&')
        d=re.fullmatch(r'\s*([\d.]+)\^\{\+([\d.]+)\}_\{-([\d.]+)\}\s*',ds)
        if d:mid,plus,minus=map(float,d.groups())
        else:
            d=re.fullmatch(r'\s*([\d.]+)\s*\\pm\s*([\d.]+)\s*',ds)
            if not d:continue
            mid,plus=map(float,d.groups());minus=plus
        v=re.search(r'([\d.]+)\s*\\pm\s*([\d.]+)',vs)
        if not v:continue
        vel,sig=map(float,v.groups());rows.append(dict(name=nm.strip(),D_Mpc=mid,minus_Mpc=minus,plus_Mpc=plus,
                   velocity_CMB_kms=vel,sigma_v_kms=sig))
    assert len(rows)==6 and len({x['name'] for x in rows})==6
    m=texts['mantz'];assert all(x in m for x in ('0.096\\pm0.013','K_0=0.93\\pm0.11','0.71, \\, 0.87','0.390, \\, 0.024','1.065, \\, 0.016'))
    return dict(bbn=dict(omega_b=float(b[1]),sigma=float(b[2]),N_eff=3.045,source='Mossa et al. Table 1, primordial D and new LUNA rate only'),
        masers=rows,maser_peculiar_sigma_kms=250.,published_maser_H0=[73.9,3.0],
        clusters=dict(low_z_limit=.16,low_z_summary=[.096,.013],K0=[.93,.11],U0_uniform=[.71,.87],
            slopes=[.390,1.065],slope_sigma=[.024,.016],scatter_interval=[0.,.5],mass_slope_interval=[-1.,1.],
            evolution_uniform=[-.05,.05],catalog_galaxies=44,helium_mass_fraction=.247),
        assumptions='Flat GR at late times, adiabatic expansion, standard BBN radiation sector; maser summary quantiles reconstructed separately from the released combined H0 check. Cluster depletion is a simulation calibration.')
if __name__=='__main__':
    import sys,tempfile
    m=json.loads(Path('inputs/inventory-sources.json').read_text())
    with tempfile.TemporaryDirectory() as d:print(json.dumps(reconstruct(Path(sys.argv[1]) if len(sys.argv)>1 else Path(d),m),indent=2))
