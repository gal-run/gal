"""Read a verified byte range from the official Planck/IRSA parameter archive."""
from collections import OrderedDict
from io import SEEK_CUR, SEEK_END, SEEK_SET
import re
from urllib.request import Request, urlopen
from zipfile import ZipFile


URL = "https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/COM_CosmoParams_fullGrid_R3.01.zip"
TAGS = ["plikHM_TTTEEE_lowl_lowE_lensing", "plikHM_TTTEEE_lowl_lowE_BAO_post_lensing"]


class ArchiveRanges:
    """A bounded cache lets zipfile verify the original CRC without saving 11 GB."""
    def __init__(self,url):
        self.url=url
        self.pos=0
        self.cache=OrderedDict()
        self.block=1024*1024
        self.read_bytes=0
        self.requests=0
        _,self.length=self.fetch(0,0)

    def fetch(self,first,last):
        request=Request(self.url+f"?range={first}-{last}",headers={
            "Range":f"bytes={first}-{last}","Accept-Encoding":"identity","User-Agent":"Imagined-Cosmos-Research/1"})
        with urlopen(request,timeout=60) as response:
            if response.status!=206:
                raise ValueError(f"Server did not return a partial response: {response.status}")
            span=re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)",response.headers['Content-Range'])
            if not span or tuple(map(int,span.group(1,2)))!=(first,last):
                raise ValueError("Unexpected archive extent")
            buf=response.read(last-first+2)
            if len(buf)!=last-first+1:
                raise ValueError("Unexpected archive length")
        self.read_bytes+=len(buf)
        self.requests+=1
        return buf,int(span.group(3))

    def seek(self,offset,whence=SEEK_SET):
        self.pos={SEEK_SET:0,SEEK_CUR:self.pos,SEEK_END:self.length}[whence]+offset
        if self.pos<0:
            raise OSError("negative seek")
        return self.pos

    def tell(self):
        return self.pos

    def seekable(self):
        return True

    def read(self,n=-1):
        if n<0:
            n=self.length-self.pos
        end=min(self.length,self.pos+n)
        pieces=[]
        while self.pos<end:
            chunk=self.pos//self.block
            start=chunk*self.block
            if chunk not in self.cache:
                buf,total=self.fetch(start,min(start+self.block,self.length)-1)
                if total!=self.length:
                    raise ValueError("Archive length changed")
                self.cache[chunk]=buf
                if len(self.cache)>6:
                    self.cache.popitem(last=False)
            data=self.cache[chunk]
            count=min(len(data)-(self.pos-start),end-self.pos)
            pieces.append(data[self.pos-start:self.pos-start+count])
            self.pos+=count
        return b"".join(pieces)


def get_members(zipfile,tag):
    stem="base_omegak_"+tag
    return sorted(n for n in zipfile.namelist() if re.search("/"+re.escape(stem)+r"(_[0-9]+\.txt|\.paramnames|\.properties\.ini|\.inputparams|\.ranges)$",n))


if __name__=="__main__":
    handle=ArchiveRanges(URL)
    with ZipFile(handle) as data:
        for tag in TAGS:
            members=get_members(data,tag)
            print(tag,[(n.rsplit("/",1)[-1],data.getinfo(n).compress_size) for n in members])
            for n in members:
                if n.endswith(".paramnames"):
                    print("COLUMNS", [row.split()[0] for row in data.read(n).decode().splitlines() if row and any(w in row.split()[0] for w in ("omeg","H0","mnu"))])
                elif n.endswith(".properties.ini"):
                    print("PROPERTIES",data.read(n).decode()[:360])
        print("ARCHIVE_BYTES",handle.length,"READ",handle.read_bytes,"REQUESTS",handle.requests)
