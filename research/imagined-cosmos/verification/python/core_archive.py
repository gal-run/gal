"""A deterministic archive of the complete time histories and sampled spatial profiles."""
from hashlib import sha256
import io,tarfile,lzma
from core_initial import V,write
def main():
    files=sorted((V/'inputs/core-runs').glob('*.json'));assert len(files)==108,len(files)
    archive=V/'inputs/core-spheres.tar.xz';hashes={}
    with lzma.open(archive,'wb',preset=4) as stream,tarfile.open(fileobj=stream,mode='w|',format=tarfile.USTAR_FORMAT) as tar:
        for file in files:
            blob=file.read_bytes();entry=tarfile.TarInfo(file.name);entry.size=len(blob);entry.mode=0o644
            tar.addfile(entry,io.BytesIO(blob));hashes[file.name]=sha256(blob).hexdigest()
    with tarfile.open(archive,'r:xz') as tar:
        assert {m.name:sha256(tar.extractfile(m).read()).hexdigest() for m in tar}==hashes
    write('archive',dict(archive_sha256=sha256(archive.read_bytes()).hexdigest(),uncompressed_bytes=sum(f.stat().st_size for f in files),compressed_bytes=archive.stat().st_size,members=hashes))
    print('ARCHIVE',len(files),archive.stat().st_size)
if __name__=='__main__':main()
