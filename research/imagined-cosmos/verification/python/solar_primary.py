"""Recover Winter's Table IV and the two Borexino response plots from signed-by-hash author files."""
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
import argparse
import io
import json
import re
import tarfile

V = Path(__file__).resolve().parents[1]
FILES = {
    "winter": ("nucl-ex/0406019", {"PRC.tex": "d25dc84df8418abe6b0d2898348efce8dd7ff094caebde6d59495427d7fe478a"}),
    "bor": ("1311.5347", {"Fig3.eps": "9934a2e476b8e4d4374c2159a35e096d8cd25b596c6f39182481dd68e7ec2d99",
                           "Fig5.eps": "25ff86e17c53278eab7cc8106de0c09269fe74aab23ab10815da9ffce77715a2"}),
}


def read_author_files(local):
    result = {}
    for tag, (article, hashes) in FILES.items():
        if local:
            data = {n: (local / tag / n).read_bytes() for n in hashes}
        else:
            req = Request("https://arxiv.org/src/" + article, headers={"User-Agent": "Imagined-Cosmos-Research/1.0"})
            with urlopen(req, timeout=60) as response:
                raw = response.read()
            with tarfile.open(fileobj=io.BytesIO(raw), mode="r:*") as archive:
                data = {Path(m.name).name: archive.extractfile(m).read() for m in archive
                        if m.isfile() and Path(m.name).name in hashes}
        for name, digest in hashes.items():
            assert sha256(data[name]).hexdigest() == digest, name
            result[name] = data[name].decode("latin1")
    return result


def points(path):
    return [(int(x), int(y)) for x, y in re.findall(r"(-?\d+) (-?\d+) [MI]\b", path.split("rc N ", 1)[1])]


def main(local):
    sources = read_author_files(local)
    tab = sources["PRC.tex"].split(r"\label{tab:nutable}", 1)[1].split(r"\end{tabular}", 1)[0]
    rows = []
    for line in tab.splitlines():
        if re.match(r"^\d+\.\d+", line):
            nums = [float(x) for x in re.findall(r"-?\d+\.\d+", line)]
            assert len(nums) == 15
            rows.extend([nums[j:j+3] for j in range(0, 15, 3)])
    rows.sort()
    assert len(rows) == 155 and rows[65][:2] == [6.6, 131.063]
    f3, f5 = sources["Fig3.eps"], sources["Fig5.eps"]
    assert all(t in f3 for t in ("1015 5420 M 1015 5351 I", "1427 5420 M 1427 5351 I", "740 4106 M 809 4106 I"))
    lines = [l for l in f3.splitlines() if "rc N " in l and l.count(" I ") > 100]
    assert len(lines) == 4
    spectra = {}
    for mass, line in zip([4, 8, 10, 12], lines):
        spectra[mass] = [[round(2+(x-1015)/206.05, 3), 10**(-3+(5351-y)/1245.3)] for x, y in points(line)]
    assert all(t in f5 for t in ("1033 5421 M 1033 5352 I", "1475 5421 M 1475 5352 I", "743 4431 M 812 4431 I"))
    curve = next(l for l in f5.splitlines() if "scol 9 Lw" in l and l.count(" I ") > 20)
    limits = [[round(2+(x-1033)/220.85, 3), 10**(-6+(5352-y)/921.2)] for x, y in points(curve)]
    assert all(limits[i][0] < limits[i+1][0] for i in range(len(limits)-1))
    output = dict(table_IV=rows, figure_3=spectra, figure_5_lower_90=limits,
                  file_sha256={n:h for _,hs in FILES.values() for n,h in hs.items()},
                  units="Winter: MeV, per 1000 per MeV, correlated signed shape error. Fig. 3: MeV, counts per 0.1 MeV per 100 t per 1000 d at electron mixing squared 1e-5. Fig. 5: MeV, |UeH| squared; the lower edge of the single-state contour.")
    path=V/"inputs/solar-primary.json"
    path.write_text(json.dumps(output, sort_keys=True, indent=2)+"\n")
    print("Recovered",len(rows),"spectrum rows, calibration curves",list(spectra),"and",len(limits),"exclusion vertices.")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local",type=Path)
    main(parser.parse_args().local)
