"""Recover published E325 velocities and statistical errors from original vector data marks."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
from urllib.request import urlopen

from pypdf import PdfReader
from pypdf.generic import ContentStream

SOURCE = "https://www.eso.org/public/archives/releases/sciencepapers/eso1819/eso1819a.pdf"
DIGEST = "0a96efeb3f3fc4312a72e8286a9e8a3b93039fbd2443408f2f8af237408dacfe"


def extract(data):
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The original figure revision changed")
    reader = PdfReader(io.BytesIO(data))
    page = reader.pages[19]
    figure = page["/Resources"]["/XObject"]["/Fm4"]["/Resources"]["/XObject"]["/Im4"]
    ops = ContentStream(figure, reader).operations
    positions = {"/M0": [], "/M1": []}
    translations, xy, clips, verticals = [], (0., 0.), [], []
    previous = None
    labels = []
    for args, op in ops:
        if op == b"q":
            translations.append(xy)
        elif op == b"Q":
            xy = translations.pop()
        elif op == b"cm":
            if [float(a) for a in args[:4]] == [1., 0., 0., 1.]:
                xy = (xy[0]+float(args[4]), xy[1]+float(args[5]))
        elif op == b"re":
            clips.append(tuple(map(float, args)))
        elif op == b"Do" and str(args[0]) in positions and clips and not labels:
            positions[str(args[0])].append(xy)
        elif op == b"Do" and str(args[0]).startswith("/P") and str(args[0]) != "/P0":
            path = figure["/Resources"]["/XObject"][args[0]]
            vertices = [tuple(map(float, a)) for a, k in ContentStream(path, reader).operations if k in (b"m", b"l")]
            if len(vertices) == 2:
                (a,b),(c,e) = vertices
                if abs(a-c) < 1e-7:
                    verticals.append((xy[0]+a, xy[1]+min(b,e), xy[1]+max(b,e)))
        elif op == b"m":
            previous = tuple(map(float,args))
        elif op == b"l" and previous is not None:
            dest = tuple(map(float,args))
            if abs(previous[0]-dest[0])<1e-8 and abs(previous[1]-dest[1])>1:
                verticals.append((dest[0],min(previous[1],dest[1]),max(previous[1],dest[1])))
            previous = dest
        elif op == b"Tj":
            labels.append(str(args[0]))
    assert all(x in labels for x in ("0.0","4.0","260","400","Model","Data"))
    x0,y0,dx,dy=clips[0]
    assert 465<dx<466 and 341<dy<342
    # The last marker and two caps are the legend. Match pairs to actual
    # vertical error-bar segments as an independent check of selection.
    centers=positions["/M1"]
    cap=positions["/M0"]
    rows=[]
    for x,y in centers:
        candidates=[(lo,hi) for xc,lo,hi in verticals if abs(x-xc)<1e-5 and abs((hi+lo)/2-y)<1e-5]
        if not candidates:
            continue
        assert len(candidates)==1
        lo,hi=candidates[0]
        assert all(any(abs(a-x)<1e-4 and abs(b-z)<1e-4 for a,b in cap) for z in (lo,hi)), (x,y,lo,hi, sorted((abs(a-x)+abs(b-lo),a,b) for a,b in cap)[:1])
        rows.append(dict(radius_arcsec=round(4*(x-x0)/dx,7),
                         dispersion_km_s=round(260+140*(y-y0)/dy,6),
                         stat_sigma_km_s=round(70*(hi-lo)/dy,6)))
    assert len(rows)>100 and len(set(tuple(q.values()) for q in rows))==len(rows)
    closest=min(rows,key=lambda r:r["radius_arcsec"])
    # S1 reports its central bin independently of the plot. Keep this comparison
    # as a measured external discrepancy, without recalibrating the plotted velocities.
    center_check=abs(closest["dispersion_km_s"]-371)<1 and abs(closest["stat_sigma_km_s"]-3)<1
    ticks={}
    for i,(args,op) in enumerate(ops):
        if op==b"Tj" and str(args[0]) in ("0.0","4.0","260","400"):
            marks=[a for a,k in ops[i-12:i] if k==b"m"]
            if marks:ticks[str(args[0])]=tuple(map(float,marks[0]))
    assert all(abs(a-b)<1e-6 for a,b in zip((ticks["0.0"][0],ticks["4.0"][0],ticks["260"][1],ticks["400"][1]),(x0,x0+dx,y0,y0+dy)))
    return dict(central_comparison=dict(nearest_figure_point=closest,quoted_S1_km_s=371,quoted_S1_error_km_s=3,within_one_km_s=center_check),axis_ticks=ticks,source=SOURCE,pdf_sha256=DIGEST,source_figure=4,paper="10.1126/science.aao2469",
                independent_lens_paper="10.1093/mnras/stt1141",ring_arcsec=2.85,ring_kpc=1.96,collett_reported_ring_arcsec=2.95,smith_lucey_distance_ratio=1.027,
                lens_mass_solar=1.50e11,lens_mass_sigma_solar=.06e11,source_redshift=2.141,lens_redshift=.035,
                spaxel_arcsec=.6,psf_fwhm_arcsec=.57,template_systematic_fraction=.022,
                light_MGE=dict(relative_flux=[1,8.39,75.9,111,253,484,1690],
                               major_axis_sigma_arcsec=[.03,.19,.42,.80,1.29,2.60,7.00],
                               axis_ratio=[1.,.90,.86,.68,.76,.73,.86]),rows=rows,
                scope="Published data points and one-sigma error bars from Figure 4; matching marker, two caps and line checked. No raw spectral re-fit. Radius is projected distance. Original two-dimensional likelihood and pixel covariance are not supplied by this figure.")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);p.add_argument("--pdf",type=Path)
    a=p.parse_args()
    if a.pdf:data=a.pdf.read_bytes()
    else:
        with urlopen(SOURCE,timeout=45) as stream:data=stream.read()
    a.output.write_text(json.dumps(extract(data),indent=2)+"\n")
