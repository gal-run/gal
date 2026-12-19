"""Read and verify the original telescope products for the E325 aperture experiment.

The HST sample records a reproducible detector window. It is not a measurement
of gravitational slip. Run the script with an optional output JSON path.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from html import unescape
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

import numpy as np

ESO_ID = "ADP.2016-09-07T12:23:32.515"
HST_IMAGE = "j9ed02020_drc.fits"
HST_SAMPLE_SHA256 = "4069ad9646444449227c75743e254f07d79fca1430401ee11ec30a5a073aefa5"


def eso_header():
    url = f"https://archive.eso.org/hdr?DpId={ESO_ID}"
    with urlopen(url, timeout=30) as response:
        text = unescape(re.sub("<[^>]*>", " ", response.read().decode()))
    fields = {}
    for name in ("INSTRUME", "OBJECT", "EXPTIME", "PRODCATG", "TEXPTIME", "NAXIS1", "NAXIS2", "NAXIS3"):
        match = re.search(r"(?m)^\s*" + name + r"\s*=\s*([^/\r\n]{1,65})", text)
        if not match:
            raise ValueError(f"Missing ESO header field {name}")
        fields[name] = match.group(1).strip().strip("'").strip()
    if fields["PRODCATG"] != "SCIENCE.CUBE.IFS" or fields["OBJECT"] != "ESO325-G004":
        raise ValueError("Unexpected MUSE product")
    return {"dataset": ESO_ID, "source": url, "cards": fields}


def read_range(url, start, end):
    request = Request(url + "&segment=" + str(start), headers={
        "Range": f"bytes={start}-{end}", "Accept-Encoding": "identity",
    })
    with urlopen(request, timeout=30) as response:
        content_range = response.headers.get("Content-Range", "")
        if start and not content_range.startswith(f"bytes {start}-"):
            raise ValueError(f"Missing requested byte range at {start}")
        data = response.read(end - start + 1)
    if len(data) != end - start + 1:
        raise ValueError("Incomplete archive response")
    return data


def fits_header(data, offset):
    fields = {}
    for pos in range(offset, len(data), 80):
        card = data[pos:pos+80].decode("ascii")
        name = card[:8].strip()
        if name == "END":
            length = pos - offset + 80
            return fields, offset + 2880 * ((length + 2879) // 2880)
        if card[8:10] != "= ":
            continue
        value = card[10:].lstrip()
        if value.startswith("'"):
            # A slash inside a quoted FITS unit is part of the unit.
            value = re.match(r"'((?:[^']|'')*)'", value).group(1).replace("''", "'")
        else:
            value = value.split("/", 1)[0]
        fields[name] = value.strip()
    raise ValueError("FITS header exceeds requested prefix")


def hst_pixels():
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HST/product/" + HST_IMAGE
    prefix = read_range(url, 0, 115199)
    primary, first_extension = fits_header(prefix, 0)
    extension, image_offset = fits_header(prefix, first_extension)
    if primary["NAXIS"] != "0" or extension["EXTNAME"] != "SCI" or extension["BITPIX"] != "-32":
        raise ValueError("Unexpected Hubble science image format")
    width, height = int(extension["NAXIS1"]), int(extension["NAXIS2"])
    column, row = width // 2 - 32, height // 2
    offset = image_offset + 4 * (row * width + column)
    raw = read_range(url, offset, offset + 4 * 65 - 1)
    digest = hashlib.sha256(raw).hexdigest()
    values = np.frombuffer(raw, dtype=">f4")
    if digest != HST_SAMPLE_SHA256 or not np.isfinite(values).all() or np.ptp(values) == 0:
        raise ValueError("Science window changed or has no usable variation")
    return {
        "product": HST_IMAGE, "source": url, "filter": [primary["FILTER1"], primary["FILTER2"]],
        "exposure_seconds": float(primary["EXPTIME"]), "bunit": extension["BUNIT"],
        "shape": [height, width], "zero_based_j_i": [row, column], "offset": offset,
        "pixels": values.astype(float).tolist(), "median": float(np.median(values)), "sha256": digest,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=2) as pool:
        spectroscopy = pool.submit(eso_header)
        imaging = pool.submit(hst_pixels)
        result = {"eso": spectroscopy.result(), "hst": imaging.result()}
    result.update(source_paper="10.1126/science.aao2469",
                  scope="Archive provenance and pixel extraction. Inferring curvature requires a lens and dynamics analysis.")
    content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(content)
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
