"""The cut, spoken text, captions and blind decision points for The Same Note."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Scene:
    start: int
    title: str
    lines: tuple


SCENES = (
    Scene(
        0,
        "The point between the marks",
        (
            (
                1.4,
                "Watch the point between the marks. A star in another galaxy is fading.",
            ),
            (
                7.0,
                "The fade helps calibrate the explosion. Its peak brightness then gives a distance.",
            ),
        ),
    ),
    Scene(
        13,
        "The Same Note",
        (
            (0.6, "I want to solve dark energy from a software perspective."),
            (
                5.0,
                "Suppose the instrument is right. What if the answer still has two names?",
            ),
        ),
    ),
    Scene(
        25,
        "What a sound leaves behind",
        (
            (0.3, "Before there were stars, sound crossed the hot plasma."),
            (
                5.1,
                "Its reach left an excess of galaxy pairs at one separation. Count the pairs, and you have a ruler.",
            ),
        ),
    ),
    Scene(
        38,
        "Lay the ruler down",
        (
            (
                0.5,
                "Across the sky, this distance measures seventeen point three five sound horizons.",
            ),
            (
                5.8,
                "Two universes land inside the same error bar. Their tips are barely apart.",
            ),
        ),
    ),
    Scene(
        51,
        "Commit a first choice",
        (
            (
                0.35,
                "Which universe would you pick? Universe A. Universe B. Or too close to tell?",
            ),
        ),
    ),
    Scene(
        60,
        "Develop the microwave plate",
        (
            (
                0.4,
                "These are measured temperature differences in the oldest light we can map.",
            ),
            (
                6.2,
                "The angle of its acoustic pattern helps calibrate the ruler. It cannot choose between these two histories by itself.",
            ),
        ),
    ),
    Scene(
        75,
        "Weigh the pairs",
        (
            (0.3, "Now listen to motion. Gravity changes how quickly galaxies gather."),
            (
                5.7,
                "The galaxies and quasars span broad slices of time. We count their pairs where the survey actually saw them.",
            ),
        ),
    ),
    Scene(
        89,
        "One tuning",
        (
            (
                0.35,
                "Give both universes the same pattern of matter. Follow the same patch.",
            ),
            (
                5.8,
                "Match their growth at one redshift. At redshift two, the predictions split. Those two notes are forecasts.",
            ),
        ),
    ),
    Scene(
        104,
        "A second adjustment",
        (
            (
                0.4,
                "Let the rival tune gravity a second way. The gap shrinks and switches sides.",
            ),
            (
                6.8,
                "There is a price. The fitted strength reaches one point three three times normal, above our tighter allowance.",
            ),
        ),
    ),
    Scene(
        119,
        "The note returns",
        (
            (
                0.3,
                "For some histories, another gravity law can reproduce every note of growth.",
            ),
            (
                6.3,
                "Hear the opening sound again. Was that one instrument, or two? Keep your choice, or change it.",
            ),
        ),
    ),
    Scene(
        134,
        "Open both envelopes",
        (
            (
                0.5,
                "Universe A follows Octic. Universe B keeps dark density constant and changes gravity.",
            ),
            (
                6.2,
                "Compare growth at redshift two with zero point one. A ratio of point six nine, plus or minus point zero one, would challenge Octic.",
            ),
        ),
    ),
    Scene(
        151,
        "One empty mark",
        (
            (
                0.4,
                "Measure how far the ruler reaches across the sky and along our line of sight. Gravity cannot retune that shape here.",
            ),
            (
                8.4,
                "And what sets the size of cosmic acceleration? We still put that number in.",
            ),
        ),
    ),
)
END = 167
FPS = 24
MASTER = "same-note.mp4"
SMALL = "same-note-720p.mp4"


def end(i):
    return SCENES[i + 1].start if i + 1 < len(SCENES) else END


def clock(t):
    ms = round(t * 1000)
    s, ms = divmod(ms, 1000)
    m, s = divmod(s, 60)
    return f"00:{m:02}:{s:02}.{ms:03}"


def tracks(pub, out):
    lines = ["WEBVTT", ""]
    meta = [
        ";FFMETADATA1",
        "title=The Unstruck Bell · The Same Note",
        "artist=Imagined Cosmos",
    ]
    for i, c in enumerate(SCENES):
        for j, (t, words) in enumerate(c.lines):
            stop = (
                c.start + c.lines[j + 1][0] - 0.1
                if j + 1 < len(c.lines)
                else end(i) - 0.1
            )
            lines.extend((f"{clock(c.start + t)} --> {clock(stop)}", words, ""))
        meta.extend(
            (
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={c.start * 1000}",
                f"END={end(i) * 1000}",
                "title=" + c.title,
            )
        )
    (pub / "same-note.vtt").write_text("\n".join(lines).rstrip() + "\n")
    (out / "same-note.ffmeta").write_text("\n".join(meta) + "\n")
