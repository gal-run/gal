"""Editorial timeline and the scientific contract of The Unstruck Bell, in screen seconds."""

from dataclasses import dataclass
from pathlib import Path
import hashlib
import json

CATALOG_SHA = "2abc0dd9e497ba440e15907382ee1b16183cea954f64b7bd5b68b51d050099d1"

TITLE = "The Unstruck Bell"
FPS = 24
END = 140
CHOICE = (55.0, 116.0)
BAO_STRIKES = (31.050, 32.375, 33.700, 35.025, 36.350, 37.675, 39.000)
GROWTH_NOTES = (101.0, 102.55, 104.10, 105.65, 107.20, 108.75)


@dataclass(frozen=True)
class Scene:
    key: str
    time: int
    title: str
    cues: tuple


SCENES = (
    Scene(
        "metal",
        0,
        "The first strike",
        (
            (0, "[A distant room. A single bronze bell, struck once.]"),
            (3, "“I want to solve dark energy from a software perspective.”"),
        ),
    ),
    Scene(
        "title",
        7,
        "The Unstruck Bell",
        (
            (0, "[The note continues under a close view of its rim.]"),
            (2.9, "What if two universes rang almost exactly alike?"),
        ),
    ),
    Scene(
        "star",
        13,
        "A star fades",
        (
            (
                0,
                "Watch the supernova in NGC 2525 fade. Hubble followed SN 2018gv from February 2018 to February 2019.",
            ),
            (
                4.5,
                "How bright a standardized supernova appears helps us infer a distance.",
            ),
        ),
    ),
    Scene(
        "negatives",
        21,
        "The sky as a distance record",
        (
            (
                0,
                "Recorded sky directions and redshifts for 1,590 Pantheon+ supernova entries surround us.",
            ),
            (
                4.7,
                "Other reductions give alternative distance records. Several use overlapping supernovae.",
            ),
        ),
    ),
    Scene(
        "shells",
        30,
        "A wave leaves a ruler",
        (
            (
                0,
                "Before atoms formed, pressure waves travelled through the plasma. Their characteristic scale survives in galaxy separations.",
            ),
            (
                4.4,
                "[Seven struck pitches.] The expanding shells are a diagram. Seven effective redshifts and thirteen distance measurements come from DESI DR2.",
            ),
        ),
    ),
    Scene(
        "gauge",
        40,
        "Two needles, one reading",
        (
            (
                0,
                "A withheld transverse distance at redshift 0.706 measures 17.351 sound horizons, with a standard error of 0.180.",
            ),
            (
                5,
                "Universe A predicts 17.479. B predicts 17.467. Their separation is about 0.07 of one observational standard error.",
            ),
        ),
    ),
    Scene(
        "choose",
        49,
        "First choice",
        (
            (
                0,
                "If this distance were all you knew, which universe would you pick? A, B, or too close to tell?",
            ),
            (4.5, "[The ringing dies away. Both needles are inside the error band.]"),
        ),
    ),
    Scene(
        "sky",
        58,
        "Light older than stars",
        (
            (
                0,
                "The microwave sky is the oldest light we can map. Colour is a measured temperature difference.",
            ),
            (
                4.8,
                "The grey mask marks excluded pixels. A marked direction is 156 microkelvin colder than the mean.",
            ),
        ),
    ),
    Scene(
        "reeds",
        67,
        "The sky has overtones",
        (
            (
                0,
                "Temperature and polarization carry acoustic peaks. The angular scale gives the early ruler a place on the sky.",
            ),
            (
                4.0,
                "[Glass reeds sound.] A large-angle likelihood, the acoustic summary, and the spectra are different uses of the same sky.",
            ),
        ),
    ),
    Scene(
        "glass",
        75,
        "Gravity bends the light",
        (
            (
                0,
                "These arcs are real. The Webb image shows the galaxy cluster SMACS 0723.",
            ),
            (
                4.0,
                "Across many galaxies, coherent distortions and microwave lensing trace intervening matter.",
            ),
        ),
    ),
    Scene(
        "motions",
        83,
        "Gravity moves the galaxies",
        (
            (
                0,
                "Galaxy and quasar velocities constrain growth through distortions in redshift space.",
            ),
            (
                4.2,
                "At redshift 1.48, SDSS measures an absolute growth amplitude of 0.462, with an uncertainty of 0.045.",
            ),
        ),
    ),
    Scene(
        "weave",
        91,
        "The same seed twice",
        (
            (
                0,
                "Two simulated universes start with the same phases. Follow the same patch forward from redshift 2 to 0.10.",
            ),
            (
                5,
                "The light records simulated density. Matching the camera and exposure leaves physical differences intact.",
            ),
        ),
    ),
    Scene(
        "fork",
        100,
        "The note divides",
        (
            (
                0,
                "Compare the growth amplitude at each redshift with its value at 0.10. We tune the model means to agree at 0.35.",
            ),
            (
                5,
                "[Two metal tones drift apart.] At redshift 2 the forecast means are 0.750 and 0.713. The bands show uncertainty within each model.",
            ),
            (
                10,
                "The ear can separate the notes. The data still have to separate the universes.",
            ),
        ),
    ),
    Scene(
        "names",
        113,
        "Choose again",
        (
            (0, "Would you keep your first answer? Which measurement could change it?"),
            (
                6,
                "A is the Octic expansion hypothesis under general relativity. B has constant dark density and a phenomenological change in clustering.",
            ),
        ),
    ),
    Scene(
        "rest",
        124,
        "The missing strike",
        (
            (
                0,
                "[The original bell returns. The anticipated strike falls silent.] We still do not know what drives cosmic acceleration.",
            ),
            (
                5,
                "Measure growth at redshifts 2 and 0.10 independently of the distance fit. Propagate the shared calibration and covariance.",
            ),
            (
                10.1,
                "For example, a repeated independent ratio of 0.690 plus or minus 0.010 would challenge this Octic fit. B could survive. Other results could challenge both.",
            ),
        ),
    ),
)


def stop(i):
    return SCENES[i + 1].time if i + 1 < len(SCENES) else END


class Evidence:
    def __init__(self, root):
        root = Path(root)
        catalog = root / "public/observational-data.json"
        if hashlib.sha256(catalog.read_bytes()).hexdigest() != CATALOG_SHA:
            raise ValueError("Unexpected archived survey catalog")
        records = json.loads(catalog.read_text())
        self.groups = {g["key"]: g for g in records["groups"]}
        self.ruler = next(
            r
            for r in self.rows("bao")
            if r["z"] == 0.706 and r["label"].startswith("D_M")
        )
        self.anchor = self.ruler["v"]
        self.error = self.ruler["e"]
        self.means = [self.ruler["models"][k][0] for k in ("octic", "constant")]
        self.gap = abs(self.means[0] - self.means[1]) / self.error
        self.redshifts = sorted({r["z"] for r in self.rows("bao")})
        self.bands = json.loads(
            (root / "verification/results/unstruck-intervals.json").read_text()
        )
        self.growth = {k: self.bands[k] for k in "AB"}

    def rows(self, k):
        return self.groups[k]["rows"]
