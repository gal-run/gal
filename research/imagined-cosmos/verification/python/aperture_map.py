"""Cross-check the one-dimensional MUSE measurements against the independent plotted sky contours."""
import argparse, io, json
from pathlib import Path
from hashlib import sha256

import numpy as np
from PIL import Image, ImageDraw, ImageChops
from pypdf import PdfReader
from pypdf.generic import ContentStream

from aperture_data import DIGEST


def run(data,raw):
    assert sha256(raw).hexdigest()==DIGEST
    reader=PdfReader(io.BytesIO(raw));f=reader.pages[19]['/Resources']['/XObject']['/Fm3']['/Resources']['/XObject']['/Im3']
    color=None; paths=[];bar={};ticks=[]
    ops=ContentStream(f,reader).operations
    for i,(args,op) in enumerate(ops):
        if op==b'rg':color=tuple(map(float,args))
        elif op==b'Do' and str(args[0]).startswith('/P') and color is not None:
            nn=int(str(args[0])[2:])
            if nn>=126:continue
            obj=f['/Resources']['/XObject'][args[0]]
            rings=[]
            for aa,k in ContentStream(obj,reader).operations:
                if k==b'm':rings.append([])
                if k in (b'm',b'l'):rings[-1].append(tuple(map(float,aa)))
            rings=[p for p in rings if len(p)>=3]
            if not rings:continue
            if max(y for ring in rings for x,y in ring)<100:
                xs=[x for x,y in rings[0]];bar[color]=(max(xs)+min(xs))/2
            elif min(y for ring in rings for x,y in ring)>140:paths.append((color,rings))
        if op==b'Tj' and str(args[0]) in ('0','1','300','400'):
            seg=[tuple(map(float,a)) for a,k in ops[i-12:i] if k==b'm']
            if seg:ticks.append((str(args[0]),seg[0]))
    xmin,xmax=63.9675,290.565;ymin,ymax=157.505099,387.870065
    ox,oy,s=179.066898,273.412806,29.53446
    assert any(k=='0' and abs(x-ox)<1e-5 for k,(x,y) in ticks)
    assert any(k=='0' and abs(y-oy)<1e-5 for k,(x,y) in ticks)
    assert any(k=='300' and abs(x-xmin)<1e-5 for k,(x,y) in ticks)
    assert any(k=='400' and abs(x-xmax)<1e-5 for k,(x,y) in ticks)
    factor=3;shape=(int((xmax-xmin)*factor)+1,int((ymax-ymin)*factor)+1)
    canvas=Image.new('I',shape,0)
    for color,rings in paths:
        if color not in bar:continue
        mask=Image.new('1',shape,0)
        for ring in rings:
            one=Image.new('1',shape,0)
            ImageDraw.Draw(one).polygon([((x-xmin)*factor,(ymax-y)*factor) for x,y in ring],fill=1)
            mask=ImageChops.logical_xor(mask,one)
        sigma=300+100*(bar[color]-xmin)/(xmax-xmin)
        canvas.paste(round(100*sigma),mask=mask)
    mp=np.asarray(canvas)/100
    r=data['rows'];p=data['spaxel_arcsec'];rs=sorted(v['radius_arcsec'] for v in r)
    c=np.array([(p*p+rs[0]**2-rs[i]**2)/(2*p) for i in (1,2)])
    grid=np.array([c+p*np.array([i,j]) for i in range(-8,9) for j in range(-8,9)])
    gnorm=np.linalg.norm(grid,axis=1)
    pts=[]
    for q in r:
        if q['radius_arcsec']>2.5 or q['dispersion_km_s']<305:continue
        matches=grid[abs(gnorm-q['radius_arcsec'])<2e-6]
        if len(matches)==1:pts.append([*matches[0],q['dispersion_km_s']])
    pts=np.array(sorted(pts,key=lambda z:z[0]**2+z[1]**2))
    ids=np.arange(len(pts));x,y,ref=pts.T
    def sample(angle,reflection):
        co,si=np.cos(angle),np.sin(angle);v=reflection*y
        xx=np.rint((ox+s*(co*x-si*v)-xmin)*factor).astype(int)
        yy=np.rint((ymax-oy-s*(si*x+co*v))*factor).astype(int)
        return mp[yy,xx]
    def score(a):
        sel=(ids%2==0)&(a>0)
        if np.sum(sel)<.85*np.sum(ids%2==0):return 1e6
        return np.mean(abs(a[sel]-ref[sel]))
    angle,reflection=min(((a,f) for a in np.arange(0,2*np.pi,.004) for f in (-1,1)),
                         key=lambda q:score(sample(*q)))
    a=sample(angle,reflection)
    sel=(ids%2==1)&(a>0)
    assert sum(sel)>=16 and len(bar)>45
    return dict(contour_levels=len(bar),training_pixels=int(sum((ids%2==0)&(a>0))),held_out_pixels=int(sum(sel)),
       training_mean_absolute_difference_km_s=score(a),held_out_mean_absolute_difference_km_s=float(np.mean(abs(a[sel]-ref[sel]))),
       held_out_median_difference_km_s=float(np.median(a[sel]-ref[sel])),sky_rotation_radians=float(angle),sky_reflection=int(reflection),
       plotted_points=ref[sel].tolist(),held_out_sky_contours=a[sel].tolist(),
       scope="Sky orientation fitted to alternate radii. Comparison is limited to unique lattice positions within 2.5 arcsec and inside the Fig. 3 colour scale. These are two presentations of the same MUSE observations, not independent telescope data.")


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--pdf',type=Path);arg=p.parse_args()
    if arg.pdf:raw=arg.pdf.read_bytes()
    else:
        from urllib.request import urlopen
        from aperture_data import SOURCE
        with urlopen(SOURCE,timeout=45) as f:raw=f.read()
    dat=json.loads((Path(__file__).resolve().parents[1]/'inputs/aperture-e325.json').read_text())
    arg.out.write_text(json.dumps(run(dat,raw),indent=2)+'\n')
