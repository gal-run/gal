"""Extract the shaded two-dimensional posterior contours from the collaboration's vector Fig. 3."""
import hashlib
import io
import json
import sys
import tarfile
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream

PANELS = {"normal": (121.606,294.803), "inverted": (300.472,473.669)}
PALETTE = {"normal":[(1,150,190),(92,199,226),(206,238,246)],
           "inverted":[(248,136,16),(243,184,81),(251,218,178)]}
FIG_SHA="ed91d8f42de685e91c792006779d54830603cb73bb59a465750e878d27dbbad4"

def extract(blob):
    if hashlib.sha256(blob).hexdigest()!=FIG_SHA:raise ValueError("Fig. 3 source changed")
    reader=PdfReader(io.BytesIO(blob))
    form=reader.pages[0]["/Resources"]["/XObject"]["/Im3"].get_object()
    out={o:{str(i):[] for i in (1,2,3)} for o in PANELS}
    fill=None;stack=[];paths=[]
    for args,op in ContentStream(form,reader).operations:
        if op==b"q":stack.append(fill)
        elif op==b"Q":fill=stack.pop()
        elif op==b"rg":fill=tuple(round(255*float(v)) for v in args)
        elif op==b"m":paths.append([list(map(float,args))])
        elif op==b"l":paths[-1].append(list(map(float,args)))
        elif op in [b"f*",b"f",b"S",b"s",b"B",b"n"]:
            if op==b"f*":
                for order,(left,right) in PANELS.items():
                    if fill not in PALETTE[order]:continue
                    group=[]
                    for points in paths:
                        if len(points)<6:continue  # Four-vertex legend swatches occupy the lower panel margin.
                        if not all(left-.02<=x<=right+.02 and 37<=y<=188 for x,y in points):continue
                        group.append([[round(2*(x-left)/(right-left)-1,8),
                                       round(.5+(y-112.252)/593.928,8)] for x,y in points])
                    if group and group not in out[order][str(PALETTE[order].index(fill)+1)]:
                        out[order][str(PALETTE[order].index(fill)+1)].append(group)
            paths=[]
    assert all(g for d in out.values() for g in d.values())
    return dict(source="T2K and NOvA, Nature, Fig. 3 (reactor constraint), doi:10.1038/s41586-025-09599-3",
                archive="https://arxiv.org/src/2510.19888",sha256=FIG_SHA,
                axes=["delta_CP / pi","sin(theta23)^2"],fill_rule="union of groups, even-odd parity within a group",
                contours=out)

def inside(points,groups):
    import numpy as np
    x,y=np.asarray(points).T
    inside_region=np.zeros(len(x),dtype=bool)
    for group in groups:
        parity=np.zeros(len(x),dtype=bool)
        for polygon in group:
            a,b=polygon[-1]
            for c,d in polygon:
                if b!=d:parity^=((b>y)!=(d>y)) & (x<(c-a)*(y-b)/(d-b)+a)
                a,b=c,d
        inside_region|=parity
    return inside_region

def raster_check(blob,table):
    import numpy as np
    import pypdfium2 as pdfium
    doc=pdfium.PdfDocument(blob);page=doc[0];scale=4
    img=np.asarray(page.render(scale=scale).to_pil().convert("RGB"))
    result={}
    for o,(lo,hi) in PANELS.items():
        pts=np.array([(x,y) for x in np.linspace(-.993,.993,130) for y in np.linspace(.379,.621,70)])
        original_x=lo+(1+pts[:,0])*(hi-lo)/2
        original_y=112.252+(pts[:,1]-.5)*593.928
        ix=np.floor(scale*(.91508*original_x-.056)).astype(int)
        iy=np.floor(scale*(page.get_height()-(.91508*original_y+.91))).astype(int)
        rgb=img[iy,ix].astype(int)
        colors=np.array([(255,255,255)]+PALETTE[o])
        distances=abs(rgb[:,None]-colors).max(axis=2)
        actual=distances.argmin(axis=1);solid=distances.min(axis=1)<=1
        prediction=np.zeros(len(pts),int)
        for level in (3,2,1):prediction[inside(pts,table[o][str(level)])]=level
        # The collaboration strokes the contour with a 1.5-point pen in its fill colour.
        # The geometric curve runs through the pen's centre. Validate the unambiguous
        # interiors independently in the original rendered page, and retain raw agreement.
        solid &= original_y>64
        raw=float(np.mean(actual[solid]==prediction[solid]))
        for dy in (-5,0,5):
            for dx in (-5,0,5):
                solid &= (abs(img[iy+dy,ix+dx].astype(int)-rgb).max(axis=1)<=2)
        acc=np.mean(actual[solid]==prediction[solid])
        counts=[int(np.sum(solid & (actual==level))) for level in range(4)]
        print("RASTER",o,np.sum(solid),acc,counts,flush=True)
        assert min(counts)>35 and acc>.993,(o,acc)
        result[o]=dict(pixels=int(sum(solid)),agreement=float(acc),counts=counts,
                       raw_with_stroke=raw,stroke_width_vector_points=1.5)
    return result

if __name__=="__main__":
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"inputs/phase-contours.json"
    if len(sys.argv)>2:blob=Path(sys.argv[2]).read_bytes()
    else:
        from tensor_sources import get
        with tarfile.open(fileobj=io.BytesIO(get("https://arxiv.org/src/2510.19888")),mode="r:*") as t:
            member=next(m for m in t.getmembers() if m.name.endswith("figures/Fig3.pdf"))
            blob=t.extractfile(member).read()
    result=extract(blob);result["independent_raster"]=raster_check(blob,result["contours"])
    dest.write_text(json.dumps(result,separators=(",",":"))+"\n")
