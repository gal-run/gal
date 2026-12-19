"""Archive a reproducible event selection from NASA/Fermi time-tagged photons and GWOSC."""
from hashlib import sha256
from io import BytesIO
import argparse
import json
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from pathlib import Path
from urllib.request import urlopen
import numpy as np
from astropy.io import fits

ROOT=Path(__file__).resolve().parents[1]
NASA="https://heasarc.gsfc.nasa.gov/FTP/fermi/data/gbm/bursts/2017/bn170817529/current/"
GW="https://gwosc.org/eventapi/json/GWTC-1-confident/GW170817/v3/"
def collect(replay=False):
    inputs=ROOT/"inputs";payload={};rows=[]
    path=inputs/"current-cones-fermi-originals.zip"
    with ZipFile(path,"r" if replay else "w") as archive:
      for det in ("n1","n2","n5"):
        url=NASA+f"glg_tte_{det}_bn170817529_v00.fit"
        name=url.rsplit("/",1)[-1]
        if replay:raw=archive.read(name)
        else:
            with urlopen(url,timeout=55) as f:raw=f.read()
            item=ZipInfo(name,date_time=(2017,8,17,12,41,6));item.compress_type=ZIP_DEFLATED
            archive.writestr(item,raw)
        with fits.open(BytesIO(raw),memmap=False) as ff:
            h=ff["EVENTS"];tick=h.data["TIME"];chan=h.data["PHA"];h0=ff[0].header
            trigger=h.header["TRIGTIME"];t=tick-trigger
            keep=(abs(t)<=18);e=ff["EBOUNDS"].data
            payload[det+"_t"]=t[keep].astype(np.float64);payload[det+"_ch"]=chan[keep].astype(np.int16)
            payload[det+"_elo"]=np.asarray(e["E_MIN"],dtype=np.float64)
            payload[det+"_ehi"]=np.asarray(e["E_MAX"],dtype=np.float64)
            rows.append(dict(detector=det,url=url,sha256=sha256(raw).hexdigest(),bytes=len(raw),
                        trigger_MET_s=trigger,selected_events=int(keep.sum()),full_events=len(t),
                        timesys=h.header.get("TIMESYS"),mjdrefi=h.header.get("MJDREFI",h0.get("MJDREFI")),
                        mjdreff=h.header.get("MJDREFF",h0.get("MJDREFF"))))
    np.savez_compressed(inputs/"current-cones-fermi.npz",**payload)
    if replay:gb=(inputs/"current-cones-gwosc.json").read_bytes()
    else:
        with urlopen(GW,timeout=45) as f:gb=f.read()
    e=json.loads(gb)["events"]["GW170817-v3"]
    (inputs/"current-cones-gwosc.json").write_bytes(gb)
    result=dict(fermi=rows,gwosc=dict(url=GW,sha256=sha256(gb).hexdigest(),GPS=e["GPS"],catalog=e.get("catalog.shortName")),
        selection="All recorded photon channels, ±18 seconds of the spacecraft trigger, illuminated NaI detectors n1, n2 and n5.")
    (inputs/"current-cones-photons.json").write_text(json.dumps(result,indent=2)+"\n")
    return result
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--from-archive",action="store_true")
    print(json.dumps(collect(ap.parse_args().from_archive),indent=2))
