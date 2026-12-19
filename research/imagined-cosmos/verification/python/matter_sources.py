"""Recover the original author releases with pinned checksums and rebuild the observational archive."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen
from zipfile import ZipFile
import tarfile
import matter_inputs

def rebuild(cache):
    archive=matter_inputs.ARCHIVE;expected=archive.read_bytes()
    with ZipFile(archive) as z:receipts=json.loads(z.read("source-hashes.json"))["originals"]
    cache.mkdir(parents=True,exist_ok=True)
    cols=("gravity-s2","planck-parameters","planck-topology")
    def get(pair):
        key,meta=pair
        name=key+"-src" if key in cols else key
        p=cache/name
        if p.exists():
            data=p.read_bytes()
        else:
            data=urlopen(Request(meta["url"],headers={"User-Agent":"Imagined Cosmos academic reproducibility"}),timeout=60).read()
        if len(data)!=meta["bytes"] or sha256(data).hexdigest()!=meta["sha256"]:
            raise ValueError("Original public object changed: "+key)
        if not p.exists():p.write_bytes(data)
        if key=="binding" or key in cols:
            with tarfile.open(p) as a:
                members=[m for m in a.getmembers() if m.name.endswith((".tex",".dat")) and m.size<3000000]
                if key=="binding":members=[max((m for m in members if m.name.endswith(".tex")),key=lambda m:m.size)]
                text="\n".join(a.extractfile(m).read().decode(errors="replace") for m in members)
            (cache/(key+".tex")).write_text(text)
        return key,meta["sha256"]
    with ThreadPoolExecutor(max_workers=4) as pool:verified=dict(pool.map(get,receipts.items()))
    def emit(path,keys):
        (cache/path).write_text(json.dumps({k:receipts[k] for k in keys},indent=2)+"\n")
    emit("receipts.json",("binding","binding-aps","moves"));emit("primary.json",cols);emit("extra.json",("eht",))
    with TemporaryDirectory() as tmp:
        previous=matter_inputs.ARCHIVE
        try:
            rebuilt=Path(tmp)/"observations.zip";matter_inputs.ARCHIVE=rebuilt;matter_inputs.bundle(cache)
            assert rebuilt.read_bytes()==expected
            assert matter_inputs.extract()==json.loads((previous.parent/"matter-observations.json").read_text())
        finally:matter_inputs.ARCHIVE=previous
    return dict(originals=verified,rebuilt_archive_sha256=sha256(expected).hexdigest(),extracted_measurements_match=True)
if __name__=="__main__":
    cli=argparse.ArgumentParser();cli.add_argument("cache",type=Path)
    print(json.dumps(rebuild(cli.parse_args().cache),indent=2))
