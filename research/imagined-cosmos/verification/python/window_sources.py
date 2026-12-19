"""Record the published references and verify the exact journal PDF used for the 5D benchmark."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,json,urllib.request
V=Path(__file__).resolve().parents[1]
def read(sub,key):return json.loads((V/sub/(key+".json")).read_text())
def save(key,data):(V/"results"/("micro-"+key+".json")).write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
from tensor_sources import verify


def main():
    refs=["10.1103/PhysRevD.100.083527","10.1103/RevModPhys.61.1","10.1103/PhysRevLett.108.051101","10.1103/PhysRevD.90.084023",
          "10.1007/JHEP02(2026)156","10.1016/j.physletb.2024.138775","10.1038/nature01997",
          "10.1103/PhysRevLett.124.101101","10.1088/1126-6708/2007/06/078","10.1038/s41586-025-09599-3",
          "10.1038/s41586-026-10538-z","10.1051/0004-6361/201833910"]
    with ThreadPoolExecutor(max_workers=4) as p:rows=list(p.map(verify,[(k,None) for k in refs]))
    doc=read("inputs","window-inputs")["journal"]
    req=urllib.request.Request(doc["source"],headers={"User-Agent":"Mozilla/5.0"})
    pdf=urllib.request.urlopen(req,timeout=45).read()
    assert pdf.startswith(b"%PDF") and hashlib.sha256(pdf).hexdigest()==doc["pdf_sha256"]
    save("window-sources",dict(articles=rows,benchmark_pdf=dict(bytes=len(pdf),sha256=doc["pdf_sha256"],source=doc["source"],
        inspected="Published Figure 1 caption and equations 3.6, 3.9 and 4.2. The radius reference is 107 inverse-square eV.")))
    print("SOURCES",len(rows),len(pdf))


if __name__=="__main__":main()
