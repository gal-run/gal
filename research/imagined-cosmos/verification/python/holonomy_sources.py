"""Link the model assumptions, gravity stability criteria, and input masses to peer-reviewed articles."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from tensor_sources import verify, get
from hashlib import sha256
V=Path(__file__).resolve().parents[1]


def article(arxiv,*phrases):
    return (["https://arxiv.org/pdf/"+arxiv],list(phrases))


def main():
    articles={
        "10.1088/1126-6708/2007/06/078":article("hep-th/0703067","casimir","wilson"),
        "10.1007/JHEP11(2017)043":article("1707.06326","wilson","radion"),
        "10.1007/JHEP06(2018)051":article("1803.08455","bounce","runaway"),
        "10.1007/JHEP07(2017)104":article("1705.01853","lineoperators","magnetic"),
        "10.1016/0550-3213(82)90007-4":None,
        "10.1016/0003-4916(82)90116-6":None,
        "10.1103/PhysRevD.21.3305":None,
        "10.1103/PhysRevD.90.124002":article("1408.6547","negativemodes","kinetic"),
        "10.1103/PhysRevD.98.085017":None,"10.1103/PhysRevD.104.096009":None,
        "10.1016/j.physletb.2019.07.027":(["https://s3.cern.ch/inspire-prod-files-f/fc2607a3e1402604764842decf1d4151"],["139.57021","134.97657"]),
        "10.1103/PhysRevLett.115.071801":article("1506.05845","1.2344","0.0023","0.0019"),
        "10.1103/PhysRevLett.99.231801":(["https://pienu.triumf.ca/related-papers/Theory/standard-model/PhysRevLett.99.231801_cirigliano.pdf/at_download/file","https://arxiv.org/pdf/0707.3439"],["1.2352","0.0001"]),
        "10.1016/j.nima.2015.04.004":article("1505.02737","2.2%","fwhm"),
        "10.1063/5.0279860":None,
        "10.1088/1475-7516/2020/03/003":article("1911.04504","equationofstate","log-dependent","5e"),
        "10.1051/0004-6361/201833910":article("1807.06209","67.36","0.6847"),
    }
    with ThreadPoolExecutor(max_workers=4) as pool:out=list(pool.map(verify,articles.items()))
    institution="https://collaborate.princeton.edu/en/publications/instability-of-the-kaluza-klein-vacuum/"
    original=get(institution)
    check=original.decode().lower()
    assert "barrier penetration" in check and "elementary fermions" in check
    wit=next(row for row in out if row['doi'].endswith('90007-4'))
    wit.update(author_institution=institution,statement_checked=["barrier penetration","elementary fermions"])
    # Dynamic institutional HTML is not a reproducible byte source. Pin the author
    # TeX of the QED equations in addition to the published journal DOI and PDF.
    import io,tarfile
    archive=get("https://arxiv.org/src/1911.04504v3")
    with tarfile.open(fileobj=io.BytesIO(archive),mode='r:*') as t:
        src=next(m for m in t if m.name.endswith("NeffPaper1v3.tex"))
        raw=t.extractfile(src).read()
    digest=sha256(raw).hexdigest()
    assert digest=="858effabf7a03f3d6047021d455f889f070dd64370f9e1b2c4a018695569b5f6"
    assert all(q in raw for q in (b"e^2_pressure",b"e^3_pressure",b"16 \\pi^4",b"12 \\pi^4"))
    next(row for row in out if row['doi'].endswith('2020/03/003')).update(author_tex_sha256=digest)
    (V/"results/holonomy-sources.json").write_text(json.dumps(dict(articles=out),indent=2)+"\n")
    print("Journal metadata",len(out),"with primary text where specified.")
if __name__=="__main__":main()
