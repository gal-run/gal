"""Save or reopen the two model density fields in a portable ParaView layout."""

import argparse
import json
from pathlib import Path

from paraview import simple as pv

FIELDS = ("octic_GR", "constant_response")
LABELS = ("Evolving density / GR", "Constant density / altered clustering")
CAMERA = (492, -387, 408)
FOCUS = (120, 120, 120)
PARALLEL_SCALE = 225
# The densities in both panels are in units of their common mean.
COLORS = [
    0,
    0.02,
    0.027,
    0.051,
    1,
    0.15,
    0.22,
    0.30,
    2,
    0.40,
    0.55,
    0.72,
    4,
    0.83,
    0.74,
    0.56,
    8,
    1.0,
    0.88,
    0.70,
    44,
    1.0,
    0.98,
    0.93,
]
OPACITY = [
    0,
    0,
    0.5,
    0,
    0.8,
    0,
    0.5,
    0,
    1.6,
    0.009,
    0.5,
    0,
    3,
    0.055,
    0.5,
    0,
    6,
    0.15,
    0.5,
    0,
    44,
    0.37,
    0.5,
    0,
]


def check_fields(source, report):
    source.UpdatePipeline()
    info = source.GetDataInformation()
    assert info.GetNumberOfPoints() == report["grid"] ** 3
    assert set(source.PointData.keys()) == set(FIELDS)
    for field in FIELDS:
        assert (
            list(source.PointData[field].GetRange()) == report["density_ranges"][field]
        )


def build(vti, state, report):
    source = pv.XMLImageDataReader(
        registrationName="Paired growth fields", FileName=[str(vti)]
    )
    source.PointArrayStatus = list(FIELDS)
    check_fields(source, report)
    layout = pv.CreateLayout(name="Matter growth at z = 0.35")
    layout.SplitHorizontal(0, 0.5)
    for cell, (field, label) in enumerate(zip(FIELDS, LABELS), 1):
        view = pv.CreateView("RenderView")
        layout.AssignView(cell, view)
        view.UseColorPaletteForBackground = 0
        view.Background = [0.028, 0.040, 0.064]
        view.OrientationAxesVisibility = 0
        display = pv.Show(source, view)
        display.Representation = "Volume"
        pv.ColorBy(display, ("POINTS", field))
        color = pv.GetColorTransferFunction(field)
        color.RGBPoints = COLORS
        color.ColorSpace = "RGB"
        color.AutomaticRescaleRangeMode = "Never"
        alpha = pv.GetOpacityTransferFunction(field)
        alpha.Points = OPACITY
        display.ScalarOpacityFunction = alpha
        display.ScalarOpacityUnitDistance = 2.5
        title = pv.Text(registrationName=label)
        title.Text = label
        caption = pv.Show(title, view)
        caption.WindowLocation = "Upper Left Corner"
        caption.FontSize = 16
        view.CameraPosition = CAMERA
        view.CameraFocalPoint = FOCUS
        view.CameraViewUp = [0, 0, 1]
        view.CameraParallelProjection = 1
        view.CameraParallelScale = PARALLEL_SCALE
    layout.SetSize(1280, 720)
    pv.SaveState(str(state))
    xml = state.read_text()
    assert str(vti) in xml
    state.write_text(xml.replace(str(vti), vti.name))


def verify(vti, state, report):
    pv.LoadState(
        str(state), data_directory=str(vti.parent), restrict_to_data_directory=True
    )
    source = pv.FindSource("Paired growth fields")
    assert source is not None
    check_fields(source, report)
    views = pv.GetViews()
    assert len(views) == 2
    observed = set()
    for view in views:
        display = pv.GetDisplayProperties(source, view)
        name = display.ColorArrayName.GetData()[1]
        observed.add(name)
        assert display.Representation == "Volume"
        assert view.CameraParallelProjection == 1
        assert view.CameraParallelScale == PARALLEL_SCALE
        assert tuple(view.CameraViewUp) == (0, 0, 1)
        assert (
            tuple(view.CameraPosition) == CAMERA
            and tuple(view.CameraFocalPoint) == FOCUS
        )
        assert tuple(pv.GetColorTransferFunction(name).RGBPoints) == tuple(COLORS)
        assert tuple(pv.GetOpacityTransferFunction(name).Points) == tuple(OPACITY)
    assert observed == set(FIELDS)
    assert all(pv.FindSource(label) is not None for label in LABELS)
    print(
        "ParaView",
        pv.GetParaViewVersion(),
        "reopened",
        len(views),
        "views of",
        report["grid"] ** 3,
        "points per field with matched cameras and transfer functions.",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["build", "verify"])
    parser.add_argument("vti", type=Path)
    parser.add_argument("state", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument(
        "--preview",
        type=Path,
        help="Render and check both panels using a display or offscreen-capable ParaView.",
    )
    args = parser.parse_args()
    pv._DisableFirstRenderCameraReset()
    report = json.loads(args.report.read_text())
    action = build if args.mode == "build" else verify
    action(args.vti.resolve(), args.state.resolve(), report)
    if args.preview:
        if args.mode != "verify":
            parser.error("--preview requires verify")
        from vtkmodules.vtkIOImage import vtkPNGReader
        from vtkmodules.util.numpy_support import vtk_to_numpy
        import numpy as np

        pv.RenderAllViews()
        for view in pv.GetViews():
            assert view.CameraParallelScale == PARALLEL_SCALE
        pv.SaveScreenshot(
            str(args.preview.resolve()), pv.GetLayout(), ImageResolution=[1280, 720]
        )
        reader = vtkPNGReader()
        reader.SetFileName(str(args.preview.resolve()))
        reader.Update()
        pixels = vtk_to_numpy(reader.GetOutput().GetPointData().GetScalars()).reshape(
            720, 1280, -1
        )
        # Exclude the panel captions, the divider and the 1-pixel layout border.
        left = pixels[120:600, 25:615, :3].astype(float)
        right = pixels[120:600, 665:1255, :3].astype(float)
        correlation = float(np.corrcoef(left.ravel(), right.ravel())[0, 1])
        change = float(np.abs(left - right).mean())
        print("Rendered pixel correlation", correlation, "mean absolute change", change)
        assert (
            left.std() > 5
            and right.std() > 5
            and correlation > 0.95
            and 0.05 < change < 15
        )


if __name__ == "__main__":
    main()
