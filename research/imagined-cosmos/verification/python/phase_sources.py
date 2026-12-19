"""Verify primary papers and numerical input provenance; the source archive is a mirror of published work."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from tensor_sources import verify
V=Path(__file__).resolve().parents[1]
def pdf(name,*strings):return (["https://arxiv.org/pdf/"+name],list(strings))
papers={
 "10.1038/s41586-025-09599-3":pdf("2510.19888","0.561","0.563","0.0855","0.0859"),
 "10.1038/s41586-026-10538-z":pdf("2511.14593","7.50","0.3092"),
 "10.1126/science.adq9592":pdf("2406.13516","0.45","259"),
 "10.1103/jkf6-48j8":pdf("2406.11438","122","3.8","decay"),
 "10.1051/0004-6361/201833910":pdf("1807.06209","0.26","67.36","0.6847"),
 "10.1016/j.physletb.2005.08.075":pdf("hep-ph/0505124","goldstone","neutrino"),
 "10.1103/PhysRevD.7.1888":None,
 "10.1103/PhysRevLett.55.1039":None}
def main():
    with ThreadPoolExecutor(max_workers=4) as pool:checked=list(pool.map(verify,papers.items()))
    (V/"results/phase-sources.json").write_text(json.dumps(dict(papers=checked),indent=2)+"\n")
    print("SOURCES",len(checked),[(p.get("pages"),p["doi"]) for p in checked])
if __name__=="__main__":main()
