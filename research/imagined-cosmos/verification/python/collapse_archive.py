"""Make a byte-reproducible compressed tar of the full radial states and verify each member on restore."""
from hashlib import sha256
import io,json,tarfile,lzma
from pathlib import Path
from collapse_background import V,write

def main():
    root=V/'inputs/collapse-radial';files=sorted(root.glob('*.json'));assert len(files)>=70
    p=V/'inputs/collapse-spheres.tar.xz';hashes={}
    with lzma.open(p,'wb',preset=4) as stream,tarfile.open(fileobj=stream,mode='w|',format=tarfile.USTAR_FORMAT) as a:
        for f in files:
            b=f.read_bytes();h=tarfile.TarInfo(f.name);h.size=len(b);h.mode=0o644
            a.addfile(h,io.BytesIO(b));hashes[f.name]=sha256(b).hexdigest()
    with tarfile.open(p,'r:xz') as a:
        assert {h.name:sha256(a.extractfile(h).read()).hexdigest() for h in a}==hashes
    write('archive',dict(archive_sha256=sha256(p.read_bytes()).hexdigest(),uncompressed_bytes=sum(f.stat().st_size for f in files),compressed_bytes=p.stat().st_size,members=hashes))
    print('ARCHIVE',len(files),p.stat().st_size,flush=True)
if __name__=='__main__':main()
