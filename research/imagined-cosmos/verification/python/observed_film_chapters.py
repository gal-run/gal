"""Editorial timeline shared by the 4K film, captions, audio score and screening."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Chapter:
    key: str
    time: int
    title: str
    heading: str
    source: str
    products: tuple
    cues: tuple


CHAPTERS = (
    Chapter(
        "opening",
        0,
        "One ring, two histories",
        "Which universe are we in?",
        "Native Cycles instrument · an illustration",
        (),
        (
            (0.8, "Two universes can give the same answer to a distance test."),
            (4.2, "What measurement could tell them apart?"),
        ),
    ),
    Chapter(
        "sightlines",
        8,
        "Look back",
        "Where the stars actually are",
        "Pantheon+ · Type Ia supernovae",
        ("pantheonplus",),
        (
            (
                0.6,
                "A year of Hubble exposures follows one supernova as its light fades.",
            ),
            (
                5.2,
                "Back in our catalog, SN 2013ex has its own measured direction and redshift.",
            ),
        ),
    ),
    Chapter(
        "candles",
        18,
        "Read the distance",
        "How faint did it become?",
        "Pantheon+ · DES-SN5YR · DES-Dovekie · Union3",
        ("desy5", "desdovekie", "union3"),
        (
            (0.6, "Standardized supernova brightness traces how far light travelled."),
            (
                5.0,
                "We repeat the fit with overlapping catalogs. A second catalog can change the answer.",
            ),
        ),
    ),
    Chapter(
        "bao",
        28,
        "Hear the ruler",
        "One acoustic ruler",
        "DESI DR2 · 13 correlated distance measurements",
        ("bao",),
        (
            (
                0.5,
                "A sound wave in the early plasma left a preferred separation between galaxies.",
            ),
            (
                7.0,
                "Seven redshifts carry its imprint. Hide one. Can either model predict it?",
            ),
        ),
    ),
    Chapter(
        "sky",
        42,
        "The oldest light",
        "A sky before galaxies",
        "Planck PR3 · SMICA temperature · equatorial sky",
        (),
        (
            (
                0.5,
                "Now look past every galaxy to light released when the universe first became transparent.",
            ),
            (
                5.8,
                "These colors are measured temperature differences. The blank sky is masked.",
            ),
        ),
    ),
    Chapter(
        "spectra",
        53,
        "Read the overtones",
        "The pattern inside the sky",
        "Planck PR4 CamSpec · low-ℓ temperature and polarization",
        (
            "cam143x143",
            "cam217x217",
            "cam143x217",
            "camTE",
            "camEE",
            "lowT",
            "lowE",
            "cmbprior",
        ),
        (
            (
                0.5,
                "Count fluctuations by angular scale. Acoustic peaks remember the early plasma.",
            ),
            (
                5.0,
                "Temperature and polarization constrain the ruler we use at late times.",
            ),
        ),
    ),
    Chapter(
        "lensing",
        63,
        "Bending light",
        "What bent the light?",
        "DES Year 1 cosmic shear · Planck PR3 and PR4 lensing",
        ("shear", "lens4", "lens3"),
        (
            (
                0.5,
                "Gravity bends light on its journey. Galaxy shapes and the microwave sky both record the deflection.",
            ),
            (6.0, "The signal accumulates along the path."),
        ),
    ),
    Chapter(
        "growth",
        74,
        "Matter in motion",
        "Watch gravity at work",
        "SDSS LRG and QSO · 6dFGS peculiar velocities",
        ("rsdLRG", "rsdQSO", "6df"),
        (
            (0.5, "Galaxies move as structure grows."),
            (
                4.9,
                "Velocities offer a second test. How fast did matter gather into structure?",
            ),
        ),
    ),
    Chapter(
        "constraints",
        84,
        "The fit changes",
        "Change the evidence",
        "SH0ES · Planck · DESI · weak-lensing surveys",
        ("hubble", "s8", "legacy", "posteriors"),
        (
            (0.5, "Swap the supernova sample. Watch the inferred history shift."),
            (
                5.3,
                "These are correlated fits with shared inputs. Each colored contour uses one combination.",
            ),
        ),
    ),
    Chapter(
        "prediction",
        94,
        "Two futures",
        "Here the curves divide",
        "Matched two-volume calculation · conditional forecasts",
        ("growthModel",),
        (
            (
                0.5,
                "We give two simulated universes the same starting pattern. Their distance predictions nearly coincide.",
            ),
            (
                6.5,
                "At redshift two their normalized growth differs. This is a forecast we can try to falsify.",
            ),
        ),
    ),
    Chapter(
        "coda",
        106,
        "The open test",
        "What would decide it?",
        "Imagined Cosmos · independent high-redshift growth test",
        (),
        (
            (
                0.5,
                "Measure growth where the two forecasts separate. Carry the uncertainties through.",
            ),
            (5.1, "“I want to solve dark energy from a software perspective.” — Shay"),
        ),
    ),
)
SECONDS = 116
FPS = 24
SIZE = (3840, 2160)


def bounds(index):
    end = CHAPTERS[index + 1].time if index + 1 < len(CHAPTERS) else SECONDS
    return CHAPTERS[index].time, end
