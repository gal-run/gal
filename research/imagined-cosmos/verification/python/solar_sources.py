"""Check peer-reviewed provenance and bind author figures and numerical inputs to their journals."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from tensor_sources import verify
V=Path(__file__).resolve().parents[1]


def article(identifier,*text):
    return ["https://arxiv.org/pdf/"+identifier],list(text)


def main():
    refs={
        "10.1016/0003-4916(91)90237-3":None,
        "10.1103/PhysRevD.88.072010":article("1311.5347","borexino","446.2"),
        "10.1103/PhysRevC.73.025503":article("nucl-ex/0406019","spectrum","tableiv"),
        "10.1103/PhysRevC.88.025501":article("1109.0763","5.25","sudbury"),
        "10.1103/PhysRevD.104.015038":None,
        "10.1088/1126-6708/2009/05/030":None,
        "10.1103/PhysRevD.95.103508":article("1703.02076","lapse","airy"),
        "10.1016/0370-2693(89)91251-3":None,
        "10.1103/PhysRevD.21.3305":None,
        "10.1103/PhysRevD.71.044014":None,
        "10.1088/1126-6708/2007/06/078":article("hep-th/0703067","casimir","wilson"),
        "10.1088/1475-7516/2020/03/003":article("1911.04504","log-dependent","equationofstate"),
        "10.1051/0004-6361/201833910":None,
    }
    with ThreadPoolExecutor(max_workers=5) as pool:rows=list(pool.map(verify,refs.items()))
    inp=json.loads((V/"inputs/solar-primary.json").read_text())
    out=dict(articles=rows,author_artifacts=inp["file_sha256"],public_data="Published boron-8 source spectrum, SNO flux, Borexino exposure, response controls and exclusion figure. Cosmological reference only for post-calculation scale comparison.")
    (V/"results/solar-sources.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print("Verified journal identities",len(rows),flush=True)


if __name__=="__main__":main()
