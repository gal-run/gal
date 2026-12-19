"""Select the ACT-only released baseline archive, retaining source bytes and provenance."""
from hashlib import sha256
from pathlib import Path
import argparse
import importlib.util
import json
import tarfile
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT=Path(__file__).resolve().parents[1]
NAMES={"clkk_bandpowers_act.txt","binning_matrix_act.txt","covmat_act_cmbmarg.txt","covmat_act.txt"}
URL="https://lambda.gsfc.nasa.gov/data/suborbital/ACT/ACT_dr6/likelihood/data/ACT_dr6_likelihood_v1.2.tgz"
CODE="https://raw.githubusercontent.com/ACTCollaboration/act_dr6_lenslike/5d54308ec60acbf545fd4e46a10091cc6f8a2237/act_dr6_lenslike/act_dr6_lenslike.py"

LICENSE=CODE.rsplit("/",2)[0]+"/LICENSE"
ARCHIVE_HASH="bbcde3bcacd7c9a97138c4873c8a1217635a18504d15c4f86b1fba39d3601085"
CODE_HASH="dc8148148f55c6a319b82e81a66b1d1567c2c8e9d96b1319589828fcd462c284"

def digest(path):
    h=sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(2**20),b""):h.update(block)
    return h.hexdigest()

def prepare(archive,out):
    archive_hash=digest(archive)
    assert archive_hash==ARCHIVE_HASH
    dst=ROOT/"inputs/octic-act-baseline.zip"
    out.mkdir(exist_ok=True,parents=True)
    with tarfile.open(archive,"r|gz") as tar,ZipFile(dst,"w",compression=ZIP_DEFLATED) as z:
        got={}
        for m in tar:
            name=Path(m.name).name
            if not m.isfile() or name not in NAMES:continue
            assert name not in got and "v1.2/" in m.name,m.name
            data=tar.extractfile(m).read()
            got[name]=dict(member=m.name,sha256=sha256(data).hexdigest(),bytes=len(data))
            info=ZipInfo(name,date_time=(2024,2,5,0,0,0));info.compress_type=ZIP_DEFLATED
            z.writestr(info,data);(out/name).write_bytes(data)
    assert set(got)==NAMES
    source=out/"act_dr6_lenslike.py"
    with urlopen(CODE,timeout=35) as f: source.write_bytes(f.read())
    assert digest(source)==CODE_HASH
    with urlopen(LICENSE,timeout=35) as f: license_data=f.read()
    assert b"Redistribution and use" in license_data
    with ZipFile(ROOT/"inputs/octic-act-code.zip","w") as codezip:
        for name,blob in (("act_dr6_lenslike.py",source.read_bytes()),("LICENSE",license_data)):
            info=ZipInfo(name,date_time=(2024,2,5,0,0,0));info.compress_type=ZIP_DEFLATED
            codezip.writestr(info,blob)
    result=dict(license_url=LICENSE,license_sha256=sha256(license_data).hexdigest(),tar_url=URL,archive_bytes=archive.stat().st_size,archive_sha256=archive_hash,members=got,code_url=CODE,code_sha256=digest(source),
                variant="act_baseline",lens_only=True,like_corrections=False,as_released_nsims=796)
    (ROOT/"inputs/octic-act-source.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
def official_source(out):
    out.mkdir(exist_ok=True,parents=True)
    manifest=json.loads((ROOT/"inputs/octic-act-source.json").read_text())
    with ZipFile(ROOT/"inputs/octic-act-baseline.zip") as z:
        for n in NAMES:
            v=z.read(n);assert sha256(v).hexdigest()==manifest["members"][n]["sha256"]
            (out/n).write_bytes(v)
    source=out/"act_dr6_lenslike.py"
    with ZipFile(ROOT/"inputs/octic-act-code.zip") as z:
        source.write_bytes(z.read("act_dr6_lenslike.py"))
        assert sha256(z.read("LICENSE")).hexdigest()==manifest["license_sha256"]
    assert digest(source)==manifest["code_sha256"]
    spec=importlib.util.spec_from_file_location("octic_original_act",source)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("archive",type=Path);ap.add_argument("working_directory",type=Path)
    a=ap.parse_args();prepare(a.archive,a.working_directory)
