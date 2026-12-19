"""A fixed, seeded large-scale density illustration using Zel'dovich displacement (1970)."""
import base64
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from scipy.ndimage import gaussian_filter


def field():
    n = 40
    rng = np.random.default_rng(2049)
    grid = np.indices((n, n, n), dtype=float)
    wave = np.meshgrid(*(2 * np.pi * np.fft.fftfreq(n) for _ in range(3)), indexing="ij")
    k2 = sum(k**2 for k in wave)
    density = np.fft.fftn(rng.normal(size=(n, n, n)))
    density *= np.exp(-1.4 * k2)
    density[0, 0, 0] = 0
    safe = np.where(k2 > 0, k2, 1)
    displacement = np.array([np.fft.ifftn(1j*k*density/safe).real for k in wave])
    displacement *= 1.35 / np.std(displacement)
    positions = np.mod(grid + displacement, n)
    cells = np.rint(positions).astype(int) % n
    counts = np.zeros((n,n,n))
    np.add.at(counts, tuple(cells), 1)
    if counts.sum() != n**3:
        raise ArithmeticError("Tracer mass changed in the periodic box")
    smoothed = gaussian_filter(counts, 1.05, mode="wrap")
    centre = np.array(np.unravel_index(smoothed.argmax(), smoothed.shape))
    relative = (positions.reshape(3,-1).T - centre + n/2) % n - n/2
    weights = smoothed[tuple(cells)].ravel()
    sample = rng.choice(len(weights), 10400, replace=False)
    particles = np.column_stack([relative[sample] * (30000/(n/2)),
                                 np.minimum(1, weights[sample]/np.percentile(weights,99.8))*30000])
    packed = np.rint(particles).astype("<i2")
    floor = np.percentile(smoothed, 85)
    voxels = np.argwhere(smoothed > floor)
    comoving = (voxels - centre + n/2) % n - n/2
    brightness = np.minimum(1, (smoothed[tuple(voxels.T)]-floor) /
                            (np.percentile(smoothed,99.8)-floor))
    volume = np.rint(np.column_stack([comoving/(n/2), brightness])*30000).astype("<i2")
    return {"count": len(packed), "scale": 30000, "seed": 2049,
            "packed": base64.b64encode(packed.tobytes()).decode("ascii"),
            "volume": base64.b64encode(volume.tobytes()).decode("ascii")}


def export_snapshot(directory):
    """Write the very same quantized comoving points used by the browser to VTK and PLY."""
    data = field()
    values = np.frombuffer(base64.b64decode(data["packed"]), dtype="<i2").reshape(-1,4)
    values = values.astype("<f4") / data["scale"]
    directory.mkdir(parents=True, exist_ok=True)
    n = len(values)
    ply = directory / "cosmic-web.ply"
    header = ("ply\nformat binary_little_endian 1.0\ncomment Imagined Cosmos comoving model units; "
              "illustrative Zel'dovich snapshot, seed 2049\n"
              f"element vertex {n}\nproperty float x\nproperty float y\nproperty float z\n"
              "property float relative_density_weight\nend_header\n")
    ply.write_bytes(header.encode("ascii") + values.astype("<f4").tobytes())
    vtk = ET.Element("VTKFile", type="PolyData", version="1.0", byte_order="LittleEndian")
    piece = ET.SubElement(ET.SubElement(vtk,"PolyData"),"Piece",NumberOfPoints=str(n),
                          NumberOfVerts=str(n),NumberOfLines="0",NumberOfStrips="0",NumberOfPolys="0")
    weights = ET.SubElement(piece,"PointData", Scalars="relative_density_weight")
    ET.SubElement(weights,"DataArray",type="Float32",Name="relative_density_weight",format="ascii").text = " ".join(map(str,values[:,3]))
    points = ET.SubElement(piece,"Points")
    ET.SubElement(points,"DataArray",type="Float32",NumberOfComponents="3",format="ascii").text = " ".join(map(str,values[:,:3].ravel()))
    verts = ET.SubElement(piece,"Verts")
    for label, offset in [("connectivity",0),("offsets",1)]:
        ET.SubElement(verts,"DataArray",type="Int32",Name=label,format="ascii").text = " ".join(map(str,range(offset,n+offset)))
    ET.ElementTree(vtk).write(directory/"cosmic-web.vtp",encoding="utf-8",xml_declaration=True)
    return n


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Write the ParaView VTP and Blender PLY snapshots here.")
    print(f"Exported {export_snapshot(parser.parse_args().directory)} comoving tracers.")
