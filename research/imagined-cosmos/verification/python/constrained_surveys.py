"""Read the four original SDSS DR12v5 catalogs and the ACT authors' vector curves."""
from pathlib import Path
from tempfile import NamedTemporaryFile
import hashlib,json,os,urllib.request,tarfile,sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.integrate import cumulative_trapezoid

V=Path(__file__).resolve().parents[1]
BASE='https://data.sdss.org/sas/dr12/boss/lss/'
ARTICLE='https://arxiv.org/src/2405.12795'
ARTICLE_HASH='18b0aa71ea51bd15994407064ae73170c81ba4a1b7d7494152b170c40f229834'
FIG_HASH={'LOWZ':'d2b3bbe7b57127ed4fe2b82e7cb5e5a67e9a832408aad7159f2d4a1a8825d57c',
          'CMASS':'435883792fa230038d569ecaf13f7a71b467541276997ad572ec20653c4a8f63'}


def galaxies():
    import fitsio
    sha=urllib.request.urlopen(BASE+'boss_lss.sha1sum',timeout=45).read()
    checks={s.split()[-1].lstrip('./'):s.split()[0] for s in sha.decode().splitlines() if len(s.split())==2}
    rows={}
    for pop,low,high in [('LOWZ',.15,.43),('CMASS',.43,.7)]:
        edges=np.linspace(low,high,1+round((high-low)/.0025));summary=[]
        for cap in ['North','South']:
            name=f'galaxy_DR12v5_{pop}_{cap}.fits.gz'
            with NamedTemporaryFile(suffix='.fits.gz') as tmp:
                h=hashlib.sha256();h1=hashlib.sha1();size=0
                with urllib.request.urlopen(BASE+name,timeout=70) as stream:
                    for block in iter(lambda:stream.read(1<<20),b''):
                        h.update(block);h1.update(block);size+=len(block);tmp.write(block)
                tmp.flush()
                assert h1.hexdigest()==checks[name]
                cols=['Z','WEIGHT_FKP','WEIGHT_NOZ','WEIGHT_CP','WEIGHT_SEEING','WEIGHT_STAR']
                with fitsio.FITS(tmp.name) as ff:
                    names=ff[1].get_colnames();assert set(cols)<=set(names),names
                    d=ff[1].read(columns=cols)
            z=d['Z'];cut=(z>low)&(z<high)
            wt=d['WEIGHT_FKP']*(d['WEIGHT_NOZ']+d['WEIGHT_CP']-1)*d['WEIGHT_SEEING']*d['WEIGHT_STAR']
            assert np.isfinite(wt[cut]).all() and min(wt[cut])>0
            hist=np.histogram(z[cut],edges,weights=wt[cut])[0]
            counts=np.histogram(z[cut],edges)[0]
            assert counts.sum()==cut.sum()
            summary.append(dict(cap=cap,source=BASE+name,sha1=h1.hexdigest(),sha256=h.hexdigest(),
                                bytes=size,catalog_rows=len(d),used=int(cut.sum()),unweighted=counts.tolist(),weighted=hist.tolist()))
            print('CATALOG',pop,cap,len(d),int(cut.sum()),h.hexdigest(),flush=True)
        rows[pop]=dict(edges=edges.tolist(),caps=summary)
    target=V/'inputs/constrained-boss-windows.json'
    target.write_text(json.dumps(dict(doi='10.1093/mnras/stv2382',sha1_manifest=hashlib.sha256(sha).hexdigest(),
                                     cuts='Wenzl et al. SDSS DR12v5 and Eq. 23 w_auto, strict redshift boundaries',samples=rows),indent=2)+'\n')


if __name__=='__main__' and sys.argv[1:] == ['windows']:
    galaxies()


def vector_curves():
    import pymupdf
    with NamedTemporaryFile() as tmp:
        data=urllib.request.urlopen(ARTICLE,timeout=35).read()
        assert hashlib.sha256(data).hexdigest()==ARTICLE_HASH
        tmp.write(data);tmp.flush()
        with tarfile.open(tmp.name) as tf:
            curves={}
            for pop in FIG_HASH:
                n='E_G_baseline_measurement_ACT_'+pop+'.pdf'
                raw=tf.extractfile(n).read()
                assert hashlib.sha256(raw).hexdigest()==FIG_HASH[pop]
                page=pymupdf.open(stream=raw,filetype='pdf')[0]
                words=page.get_text('words')
                values=[a for a in words if a[4].replace('.','',1).isdigit()]
                # Tick labels share a baseline. Calibrate x with every abscissa tick.
                xrow=max(a[1] for a in values)
                xt=[a for a in values if abs(a[1]-xrow)<.25]
                px=[(a[0]+a[2])/2 for a in xt];xx=[float(a[4]) for a in xt]
                scale,shift=np.polyfit(px,xx,1);assert len(xx)>=5
                draw=page.get_drawings();colors={'simulation':[.902,.624,0],'analytic':[.337,.706,.914]}
                dist={}
                for method,color in colors.items():
                    lines=[v for v in draw if v['type']=='s' and v.get('color') and
                           np.max(abs(np.array(v['color'])-color))<.005 and len(v['items'])>40]
                    assert len(lines)==1
                    pts=lines[0]['items'];assert all(i[0]=='l' for i in pts)
                    xy=np.array([[p.x,p.y] for p in [pts[0][1]]+[q[2] for q in pts]])
                    x=xy[:,0]*scale+shift
                    y=xy[:,1].max()-xy[:,1]
                    assert np.all(np.diff(x)>0) and np.all(y>=0)
                    y/=np.trapezoid(y,x)
                    cdf=cumulative_trapezoid(y,x,initial=0)
                    quant=np.interp([.15865,.5,.84135],cdf,x)
                    dist[method]=dict(E_G=x.tolist(),density=y.tolist(),q16_50_84=quant.tolist())
                expected=[.38,.49,.63] if pop=='LOWZ' else [.26,.31,.37]
                assert max(abs(np.array(dist['simulation']['q16_50_84'])-expected))<.011
                curves[pop]=dict(figure=n,sha256=FIG_HASH[pop],points=dist,
                                 max_x_tick_residual=float(np.max(abs(np.polyval([scale,shift],px)-xx))))
    result=dict(source=ARTICLE,archive_sha256=ARTICLE_HASH,published_doi='10.1103/PhysRevD.111.043535',
                interpretation='Normalized vector paths in Fig. 13. ACT-only baseline simulation covariance and analytic covariance control. Only the plotted support is recoverable. These are measurement PDFs of ratios, not a joint data likelihood.',
                populations=curves)
    (V/'inputs/constrained-act-curves.json').write_text(json.dumps(result,indent=2)+'\n')
    print('VECTORS',[(p,r['points']['simulation']['q16_50_84']) for p,r in curves.items()])


if __name__=='__main__' and sys.argv[1:] == ['curves']:
    vector_curves()
