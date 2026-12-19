"""Verify primary papers for the particle inputs, gravitational calculation and observational comparisons."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from tensor_sources import verify
V=Path(__file__).resolve().parents[1]


def article(identifier,*phrases):
    return ["https://arxiv.org/pdf/"+identifier],list(phrases)


def main():
    refs={
      "10.1103/PhysRevD.87.025005":article("1207.5046","current","periodic"),
      "10.1016/j.physletb.2020.135466":article("1911.01493","fermi","chargedcurrent"),
      "10.1016/0550-3213(88)90113-7":None,
      "10.1103/PhysRevD.46.4140":article("hep-ph/9206209","refracti","symmetric"),
      "10.1103/PhysRevLett.106.041803":article("1010.0991","1.166","lifetime"),
      "10.1016/0003-4916(91)90237-3":None,
      "10.1088/0264-9381/33/1/015004":article("1509.00590","hyperbolic","minimal"),
      "10.1088/1126-6708/2007/06/078":article("hep-th/0703067","casimir","wilson"),
      "10.1038/s41586-025-09599-3":article("2510.19888","2.43","2.48"),
      "10.1038/s41586-026-10538-z":None,
      "10.1016/j.physletb.2007.01.015":article("hep-ph/0611389","two-loop","mass"),
      "10.1016/j.physletb.2010.11.006":article("1008.1232","dirac","majorana"),
      "10.1126/science.adq9592":article("2406.13516","0.45","katrin"),
      "10.1103/jkf6-48j8":article("2406.11438","122","3.8"),
      "10.3847/1538-4357/ac8e04":article("2202.04077","0.334","0.018"),
      "10.3847/2041-8213/ac5c5b":article("2112.04510","73.04","1.04"),
      "10.1051/0004-6361/201833910":article("1807.06209","67.36","0.6847"),
    }
    with ThreadPoolExecutor(max_workers=5) as pool:rows=list(pool.map(verify,refs.items()))
    (V/"results/micro-sources.json").write_text(json.dumps(dict(articles=rows),sort_keys=True,indent=2)+"\n")
    print("Published primary records",len(rows),flush=True)


if __name__=="__main__":main()
