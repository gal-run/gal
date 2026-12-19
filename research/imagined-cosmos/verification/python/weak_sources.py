"""Peer-reviewed articles underlying the dataset and theory. Mirrors identify author copies of published work."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tensor_sources import verify
V=Path(__file__).resolve().parents[1]


def article(identifier,*terms):
    return (["https://arxiv.org/pdf/"+identifier],list(terms))


def main():
    articles={
        "10.1016/j.physletb.2005.08.075":article("hep-ph/0505124","vanishingvacuumenergy","radiativestability","right-handed"),
        "10.1016/S0550-3213(01)00475-8":article("hep-ph/0103065","neutrino","orthogonal"),
        "10.1103/PhysRevLett.43.1566":None,"10.1103/PhysRevLett.55.1039":None,
        "10.1007/JHEP09(2024)201":article("2402.07993","ultrasoft","136xe"),
        "10.1088/1126-6708/2007/06/078":article("hep-th/0703067","casimir","majorana"),
        "10.1007/JHEP11(2017)066":None,
        "10.1016/0370-2693(86)90307-2":None,"10.1103/PhysRevD.100.046021":None,
        "10.1103/PhysRevLett.106.041803":article("1010.0991","lifetime","1.166"),
        "10.1103/PhysRevD.108.032006":article("2305.19116","1777.09"),
        "10.1038/s41586-025-09599-3":article("2510.19888","0.563","0.0859"),
        "10.1038/s41586-026-10538-z":article("2511.14593","0.3092"),
        "10.1103/jkf6-48j8":article("2406.11438","122","3.8"),
        "10.1051/0004-6361/201833910":article("1807.06209","67.36","0.6847","0.26"),
        "10.1126/science.adq9592":article("2406.13516","0.45"),
    }
    with ThreadPoolExecutor(max_workers=4) as pool:out=list(pool.map(verify,articles.items()))
    (V/"results/weak-sources.json").write_text(json.dumps(dict(articles=out),indent=2)+"\n")
    print("Peer-reviewed source metadata and primary-text checks",len(out))


if __name__=="__main__":
    main()
