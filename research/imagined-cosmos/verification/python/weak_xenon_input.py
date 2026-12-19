"""Extract the 60 shell-model intermediate-state rows from Table 4 of a published JHEP paper."""
from pathlib import Path
from hashlib import sha256
from urllib.request import Request,urlopen
import io,json,re,tarfile
V=Path(__file__).resolve().parents[1]
URL="https://arxiv.org/src/2402.07993v2"
SHA="585627f83da7e78c30b2e625953e6c716f2f55390e8df8fb4d4114888b55729b"


def main():
    body=urlopen(Request(URL,headers={"User-Agent":"Imagined Cosmos research verification"}),timeout=70).read()
    assert sha256(body).hexdigest()==SHA
    with tarfile.open(fileobj=io.BytesIO(body),mode="r:*") as arc:
        member=next(m for m in arc.getmembers() if Path(m.name).name=="Usoft_0vbb_resubmission.tex")
        tex=arc.extractfile(member).read().decode()
    tables=re.findall(r"\\begin\{table\*\}.*?\\end\{table\*\}",tex,re.S)
    tab=next(t for t in tables if "0.0038" in t and "17.7 & 0.11" in t)
    num=r"([-+]?(?:\d+(?:\.\d*)?|\.\d+))"
    data=re.findall(r"^\s*"+num+r"\s*&\s*"+num+r"\s*&\s*"+num+r"\s*\\",tab,re.M)
    assert len(data)==60 and data[0]==("0.17","1.","0.13") and data[-1][0]=="17.7"
    out=dict(source_archive=URL,sha256=SHA,doi="10.1007/JHEP09(2024)201",section="Table 4; shell-model intermediate states of xenon-136, not observations",columns=["En_minus_Ei_MeV","GT_initial","GT_final"],states=data,
       constants=dict(A=136,gA="1.27",Vud="0.974",me_MeV="0.51099895",mpi_MeV="139.57",hbarc_MeV_fm="197.3269804",
       Q_MeV="2.5",radius_fm_prefactor="1.2",G01_per_yr="1.5e-14",Mzero="2.7",ma_MeV="157",mb_MeV="221",
       gnu_fm2="-1.01",mc_MeV="1000",md_MeV="146",MFsd="-1.94",MGTsdPP="0.74",MTsdPP="-0.02",MGTsdAP="-1.99",
       MTsdAP="0.05",g1pipi="0.36",g1piN="0",bottom_MeV="4180",top_MeV="172760",mu0_MeV="2000",
       Lam4_MeV="119",Lam5_MeV="87",Lam6_MeV="43",KamLAND_Zen_T90_yr="3.8e26"))
    (V/"inputs/weak-xenon.json").write_text(json.dumps(out,indent=2)+"\n")
    print("XENON SOURCE",len(data),SHA)


if __name__=="__main__":
    main()
