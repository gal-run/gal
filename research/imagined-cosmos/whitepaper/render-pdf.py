"""Render the white paper with Pandoc 3.8.3 and Typst 0.14.2."""
from argparse import ArgumentParser
from json import dumps
from pathlib import Path
from posixpath import normpath
from shutil import copyfile, copytree
import re
import subprocess
import tempfile

DIRECTORY = Path(__file__).resolve().parent
MANUSCRIPT = DIRECTORY / "mono-whitepaper.md"
ART = "figures/neutral-sextic-matching.png"
FIGURES = (
    ART, "figures/causal-feedback.png", "figures/present-data-condensate.png",
    "figures/quantum-real-time.png", "figures/survey-prediction.png", "figures/same-note.png", "figures/gravity-bench.png", "figures/velocity-spectrum.png", "figures/velocity-volume.png", "figures/common-volume.png", "figures/common-calibration.png", "figures/common-control.png", "figures/sahyadri-precision.png", "figures/sahyadri-mixture.png", "figures/high-redshift-anchor.png", "figures/particle-sampling.png", "figures/large-z2-reconstruction.png", "figures/staggered-z2-calibration.png", "figures/staggered-z2-full-volume.png", "figures/joint-halo-calibration.png", "figures/window-cutoff-calibration.png", "figures/halo-weighting-calibration.png", "figures/potential-closure.png", "figures/time-potential-windows.png", "figures/nearby-vacuum.png", "figures/qcd-curvature.png", "figures/electroweak-crossover.png", "figures/causal-past.png", "figures/matter-boundary.png", "figures/null-state.png", "figures/one-baryon.png", "figures/cold-charge.png", "figures/bounce-mixture.png", "figures/tensor-inverse.png", "figures/matter-clock.png", "figures/transient-response.png", "figures/octic-fluid.png", "figures/current-cones.png", "figures/volume-gravity.png", "figures/matter-measure.png", "figures/hole-exchange.png", "figures/rolling-vacuum.png", "figures/horizon-inventory.png", "figures/horizon-anchors.png", "figures/horizon-boundary.png", "figures/horizon-tensors.png", "figures/fourform-flux.png", "figures/fourform-lattice.png", "figures/fourform-phase.png", "figures/fourform-sky.png", "figures/flux-labels.png", "figures/flux-capacity.png", "figures/flux-particles.png", "figures/flux-pathways.png", "figures/axion-scales.png", "figures/axion-cover.png", "figures/axion-harmonics.png", "figures/axion-history.png", "figures/chiral-mode.png", "figures/chiral-strange.png", "figures/chiral-cycle.png", "figures/chiral-sky.png", "figures/hot-bounce-optics.png", "figures/hot-bounce-critical.png", "figures/hot-bounce-scale.png", "figures/hot-bounce-quantum.png", "figures/hot-bounce-regional.png", "figures/massive-residual.png", "figures/massive-infrared.png", "figures/massive-response.png", "figures/retarded-crossing.png", "figures/retarded-memory.png", "figures/retarded-poles.png", "figures/retarded-flat.png", "figures/tensor-ward.png", "figures/tensor-modes.png", "figures/tensor-pole.png", "figures/tensor-window.png", "figures/tensor-ricci.png", "figures/aperture-horizon.png", "figures/horizon-flash.png", "figures/aperture-exposure.png", "figures/aperture-projection.png", "figures/aperture-velocities.png", "figures/aperture-escape.png", "figures/aperture-dust.png", "figures/neutrino-budget.png", "figures/neutrino-pressure.png", "figures/neutrino-drift.png", "figures/neutrino-growth.png", "figures/neutrino-endpoint.png", "figures/neutrino-distances.png", "figures/neutrino-pauli.png", "figures/phase-potential.png", "figures/phase-contours.png", "figures/phase-masses.png", "figures/phase-clocks.png", "figures/phase-chord.png", "figures/phase-threshold.png", "figures/phase-lift.png", "figures/phase-evolution.png", "figures/weak-completion.png", "figures/weak-majorana.png", "figures/weak-texture.png", "figures/weak-projector.png", "figures/weak-xenon.png", "figures/weak-threshold.png", "figures/weak-circle.png", "figures/weak-light.png", "figures/weak-joint.png", "figures/holonomy-angle.png", "figures/holonomy-threshold.png", "figures/holonomy-radiative.png", "figures/holonomy-saddle.png", "figures/holonomy-signature.png", "figures/holonomy-boundary.png", "figures/holonomy-pion.png", "figures/solar-cone.png", "figures/solar-tower.png", "figures/solar-nonlinear.png", "figures/solar-tuned.png", "figures/solar-scaling.png", "figures/solar-lapse.png", "figures/solar-solar.png", "figures/micro-mode.png", "figures/micro-residue.png", "figures/micro-rank.png", "figures/micro-mass.png", "figures/micro-late.png", "figures/micro-weak.png", "figures/micro-controls.png", "figures/window-tides.png", "figures/window-metric.png", "figures/window-mixed.png", "figures/window-saddle.png", "figures/window-modes.png", "figures/window-centres.png", "figures/window-radius.png", "figures/window-observer.png", "figures/range-capacity.png", "figures/range-release.png", "figures/range-extremal.png", "figures/range-distances.png", "figures/charged-matter.png", "figures/charged-vacuum.png", "figures/charged-growth.png", "figures/charged-isospin.png", "figures/finite-galaxies.png", "figures/finite-temperature.png", "figures/finite-cold.png", "figures/finite-rank.png", "figures/primordial-states.png", "figures/primordial-quasars.png", "figures/primordial-precision.png", "figures/primordial-tides.png", "figures/cone-rank.png", "figures/cone-windows.png", "figures/cone-polarization.png", "figures/cone-scale.png", "figures/clock-rulers.png", "figures/clock-radius.png", "figures/clock-current.png", "figures/clock-energy.png", "figures/collapse-sheets.png", "figures/collapse-family.png", "figures/collapse-cone.png", "figures/collapse-modes.png", "figures/collapse-sphere.png", "figures/core-cone.png", "figures/core-sizes.png", "figures/core-sky.png", "figures/core-matter.png", "figures/core-frame.png", "figures/core-distance.png", "figures/core-reach.png", "figures/flow-catalogue.png", "figures/flow-external.png", "figures/flow-curvature.png", "figures/flow-future.png", "figures/flow-memory.png", "figures/local-horizon-scale.png", "figures/local-horizon-distance.png", "figures/local-horizon-focus.png", "figures/local-horizon-material.png", "figures/local-horizon-force.png", "figures/constrained-lensing.png", "figures/constrained-matter.png", "figures/constrained-ringing.png", "figures/optical-horizon.png", "figures/curved-optics.png",
)
FIGURE_MARKER = "CosmosFigureInsertionPoint"
ARCHIVE_START = "\n\n---\n\n## Verification white paper\n"


def normalize(markdown, ref):
    """Translate legacy roman math and preserve private repository links in print."""
    text = re.sub(r"\\rm ([A-Za-z]+)", r"\\mathrm{\1}", markdown)

    def link(match):
        relative = match[1]
        if relative in FIGURES:
            return match[0]
        path = normpath("research/imagined-cosmos/whitepaper/" + relative)
        if not path.startswith("research/imagined-cosmos/"):
            raise ValueError(f"Unexpected manuscript link: {relative}")
        return f"](private file {path} at monorepo {ref})"

    return re.sub(r"\]\(((?:\.\./|figures/)[^)]+)\)", link, text)


def typst_fragment(text, pandoc, shift):
    run = subprocess.run(
        [pandoc, "--from=gfm+tex_math_dollars", "--to=typst", "--wrap=none",
         "--fail-if-warnings", f"--shift-heading-level-by={shift}"],
        input=text, text=True, check=True, stdout=subprocess.PIPE,
    )
    rule = '#line(length: 52%, stroke: 0.45pt + rgb("#a8b3bd"))'
    return run.stdout.replace("#horizontalrule", rule)


def prepare(source, staging, pandoc):
    front, archive_first = source.split(ARCHIVE_START, 1)
    archive = "## Verification white paper\n" + archive_first
    _, front = front.split("## Abstract\n", 1)
    abstract, front = front.split("## Contents\n", 1)
    toc, article = front.split("## Introduction\n", 1)
    article, _ = article.split("## Archived studies\n", 1)
    article = "## Introduction\n" + article
    index = "\n".join(line.strip() for line in toc.splitlines() if line.startswith("  - "))
    chapter_titles = re.findall(r"^## ([^\n]+)$", archive, flags=re.MULTILINE)
    index_titles = re.findall(r"^- \[([^\]]+)\]\(#[^)]+\)$", index, flags=re.MULTILINE)
    if index_titles != chapter_titles:
        raise ValueError("The supporting index must list the source chapters in manuscript order")

    pattern = r"^!\[([^\n]*)\]\(" + re.escape(ART) + r"\)\n\n\*\*Figure 1\.\*\* ([^\n]+)\n"
    figure = re.search(pattern, article, flags=re.MULTILINE)
    if not figure:
        raise ValueError("The matching figure and its caption could not be found")
    article = article[:figure.start()] + FIGURE_MARKER + "\n" + article[figure.end():]

    fragments = (
        ("abstract.typ", abstract.strip(), 0),
        ("matching-caption.typ", figure[2], 0),
        ("archive.typ", archive, 0),
        ("archive-index.typ", index, 0),
    )
    for filename, text, shift in fragments:
        (staging / filename).write_text(typst_fragment(text, pandoc, shift))

    body = typst_fragment(article, pandoc, -1)
    if body.count(FIGURE_MARKER) != 1:
        raise ValueError("The renderer did not preserve the matching figure marker")
    figure_code = (
        '#figure(\n'
        f'  image("{ART}", width: 100%),\n'
        '  caption: [#include "matching-caption.typ"],\n'
        f'  alt: {dumps(figure[1], ensure_ascii=False)},\n'
        '  placement: top, scope: "parent",\n'
        ') <fig-matching>\n'
    )
    (staging / "article.typ").write_text(body.replace(FIGURE_MARKER, figure_code))
    copyfile(DIRECTORY / "pdf" / "journal.typ", staging / "journal.typ")
    (staging / "figures").mkdir()
    for asset in FIGURES:
        copyfile(DIRECTORY / asset, staging / asset)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pandoc", default="pandoc")
    parser.add_argument("--typst", default="typst")
    parser.add_argument("--source-ref", default="cosmos-refreeze-cc-20261124")
    parser.add_argument("--creation-timestamp", type=int, required=True)
    parser.add_argument("--build-directory", type=Path)
    args = parser.parse_args()

    source = normalize(MANUSCRIPT.read_text(), args.source_ref)
    output = args.output.resolve()
    with tempfile.TemporaryDirectory(prefix="cosmos-journal_", dir=args.build_directory) as path:
        staging = Path(path)
        prepare(source, staging, args.pandoc)
        subprocess.run(
            [args.typst, "compile", "--creation-timestamp", str(args.creation_timestamp),
             "journal.typ", str(output)],
            cwd=staging, check=True,
        )
        if args.build_directory is not None:
            copytree(staging, args.build_directory / "replay", dirs_exist_ok=True)


if __name__ == "__main__":
    main()
