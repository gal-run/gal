"""Save the selected native parameter tokens and provenance for each chain."""
from gzip import GzipFile
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from planck_release import ArchiveRanges, URL, TAGS, get_members

LABELS=["cmb_lensing","cmb_lensing_bao"]
COLUMNS=["omegabh2","omegach2","omegak","H0","omegal","omegam","omegamh2","omeganuh2"]


def main(target):
    target.mkdir(exist_ok=True,parents=True)
    handle=ArchiveRanges(URL)
    manifest={"archive":URL,"archive_bytes":handle.length,
              "columns":["chain","weight",*COLUMNS],"datasets":{}}
    with ZipFile(handle) as archive:
        for label,tag in zip(LABELS,TAGS,strict=True):
            selected=get_members(archive,tag)
            name=next(k for k in selected if k.endswith(".paramnames"))
            raw_names=archive.read(name)
            names=[r.split()[0].rstrip("*") for r in raw_names.decode().splitlines() if r.strip()]
            indices=[2+names.index(c) for c in COLUMNS]
            props=[n for n in selected if n.endswith(".properties.ini")]
            if not props:
                # A post-importance sample inherits the properties of its sampled chain.
                props=[name.replace("_post_lensing.paramnames",".properties.ini")]
            raw_props=archive.read(props[0])
            properties=dict(line.split("=",1) for line in raw_props.decode().splitlines() if "=" in line)
            assert properties.get("burn_removed","").strip()=="T"
            info={"archive_chain_tag":tag,"paramnames_file":name,"paramnames_sha256":sha256(raw_names).hexdigest(),
                  "properties_file":props[0],"properties_sha256":sha256(raw_props).hexdigest(),
                  "properties":properties,"members":[]}
            configuration=[n for n in selected if n.endswith(".inputparams")]
            if not configuration:
                configuration=[name.replace("_post_lensing.paramnames",".inputparams")]
            config_bytes=archive.read(configuration[0])
            info["configuration_file"]=configuration[0]
            info["configuration_sha256"]=sha256(config_bytes).hexdigest()
            info["selected_configuration"]=[line.strip() for line in config_bytes.decode().splitlines()
                if re.search(r'^(param\[mnu\]|num_massive_neutrinos|nnu|massive_neutrinos|neutrino_hierarchy|param\[nnu\]|TCMB)\s*=',line.strip(),re.I)]
            path=target/(label+".txt.gz")
            with path.open("wb") as out, GzipFile(fileobj=out,mode="wb",filename="",mtime=0) as encoded:
                encoded.write(("# "+" ".join(manifest["columns"])+"\n").encode())
                chain_members=[n for n in selected if re.search(r"_\d+\.txt$",n)]
                assert len(chain_members)==4
                for n in chain_members:
                    ordinal=re.search(r"_(\d+)\.txt$",n)[1]
                    digest=sha256()
                    count=0
                    with archive.open(n) as native:
                        for line in native:
                            digest.update(line)
                            tokens=line.split()
                            if not tokens or tokens[0].startswith(b"#"):
                                continue
                            assert len(tokens)==len(names)+2
                            encoded.write(b" ".join([ordinal.encode(),tokens[0],*[tokens[i] for i in indices]])+b"\n")
                            count+=1
                    m=archive.getinfo(n)
                    info["members"].append({"name":n,"rows":count,"length":m.file_size,"crc32":f"{m.CRC:08x}","sha256":digest.hexdigest()})
                    print("CHAIN",label,ordinal,count,flush=True)
            info["selected_columns_sha256"]=sha256(path.read_bytes()).hexdigest()
            manifest["datasets"][label]=info
    manifest["bytes_read_via_verified_ranges"]=handle.read_bytes
    manifest["http_range_requests"]=handle.requests
    (target/"provenance.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("PROVENANCE",json.dumps({k:[s["rows"] for s in v["members"]] for k,v in manifest["datasets"].items()}))


if __name__=="__main__":
    main(Path(sys.argv[1]))
