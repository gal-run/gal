"""C1, C3 and C4: contrast (WCAG 2.2) and difference (CIEDE2000) of the product's colours, for normal eyes and three kinds of colour blindness.

    python3 study/colours.py [--write]     compares with data/colours.json, or writes it"""
import itertools, json, math, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent.parent
CSS = HERE.parent.parent.parent / "products/gal/web/app/globals.css"
# Machado, Oliveira and Fernandes 2009, severity 1.0, for linear RGB
EYES = {"normal": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
        "protanopia": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
        "deuteranopia": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
        "tritanopia": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]}

def linear(colour):
    h = colour.lstrip("#"); h = "".join(c * 2 for c in h) if len(h) == 3 else h
    return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]

def contrast(a, b):
    light, dark = sorted((sum(w * c for w, c in zip((.2126, .7152, .0722), linear(x))) for x in (a, b)), reverse=True)
    return (light + .05) / (dark + .05)

def lab(rgb):
    xyz = [sum(m * c for m, c in zip(row, rgb)) for row in ((.4124564, .3575761, .1804375), (.2126729, .7151522, .0721750), (.0193339, .1191920, .9503041))]
    f = [t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29 for t in (v / w for v, w in zip(xyz, (.95047, 1, 1.08883)))]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])

def ciede2000(one, two):
    (l1, a1, b1), (l2, a2, b2) = one, two
    c = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2; g = .5 * (1 - math.sqrt(c ** 7 / (c ** 7 + 25 ** 7)))
    a1, a2 = a1 * (1 + g), a2 * (1 + g); c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    h1, h2 = (math.degrees(math.atan2(b, a)) % 360 if (a or b) else 0 for a, b in ((a1, b1), (a2, b2)))
    dh = 0 if c1 * c2 == 0 else (h2 - h1 + 180) % 360 - 180
    if c1 * c2 and h2 - h1 == 180: dh = 180
    dl, dc, dH = l2 - l1, c2 - c1, 2 * math.sqrt(c1 * c2) * math.sin(math.radians(dh / 2))
    lm, cm = (l1 + l2) / 2, (c1 + c2) / 2
    hm = h1 + h2 if c1 * c2 == 0 else (h1 + h2) / 2 if abs(h1 - h2) <= 180 else ((h1 + h2 + 360) / 2 if h1 + h2 < 360 else (h1 + h2 - 360) / 2)
    cos = lambda d: math.cos(math.radians(d))
    t = 1 - .17 * cos(hm - 30) + .24 * cos(2 * hm) + .32 * cos(3 * hm + 6) - .2 * cos(4 * hm - 63)
    sl, sc, sh = 1 + .015 * (lm - 50) ** 2 / math.sqrt(20 + (lm - 50) ** 2), 1 + .045 * cm, 1 + .015 * cm * t
    rt = -2 * math.sqrt(cm ** 7 / (cm ** 7 + 25 ** 7)) * math.sin(math.radians(60 * math.exp(-((hm - 275) / 25) ** 2)))
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dH / sh) ** 2 + rt * dc / sc * dH / sh)

def seen(colour, eye): return lab([min(1, max(0, sum(m * c for m, c in zip(row, linear(colour))))) for row in EYES[eye]])
def apart(colours):
    """The smallest difference between two of the answers, for each kind of eye."""
    pairs = list(itertools.combinations(colours, 2))
    return {eye: min((round(ciede2000(seen(colours[a], eye), seen(colours[b], eye)), 1), f"{a} and {b}") for a, b in pairs) for eye in EYES}

def web():
    out = {}
    for theme, block in zip(("light", "dark"), re.findall(r":root \{([^}]*)\}", CSS.read_text())):
        c = dict(re.findall(r"--([a-z-]+): (#[0-9a-f]+)", block))
        text = {f"{k} on {b}": round(contrast(c[k], c[b]), 2) for k in ("ink", "muted", "link", "yes", "partly", "no") for b in ("paper", "raised")}
        text["on-accent on accent"] = round(contrast(c["on-accent"], c["accent"]), 2)
        out[theme] = {"contrast": text, "apart": apart({k: c[k] for k in ("yes", "partly", "no")})}
    return out

def terminals():
    out = []
    for t in json.loads((HERE / "data/terminals.json").read_text())["terminals"]:
        row = {"name": t["name"]}
        for kind in ("plain", "bright"):
            if t[kind]:
                no, yes, partly, command = t[kind]
                row[kind] = {"contrast": {k: round(contrast(v, t["bg"]), 2) for k, v in (("yes", yes), ("partly", partly), ("no", no), ("command", command))}, "apart": apart({"yes": yes, "partly": partly, "no": no})}
        row["foreground"] = round(contrast(t["fg"], t["bg"]), 2); out.append(row)
    return out

def choices():
    """C4: three ways to write an answer. In how many terminals are all its words readable (4.5), and its dots visible (3)?"""
    T = json.loads((HERE / "data/terminals.json").read_text())["terminals"]; low = lambda t, kind: min(contrast(c, t["bg"]) for c in t[kind])
    readable = lambda kind: [t["name"] for t in T if t[kind] and low(t, kind) >= 4.5]
    return {"terminals": len(T), "words in the plain colours": readable("plain"), "words in the bright colours": readable("bright"), "words in the terminal's own text colour": [t["name"] for t in T if contrast(t["fg"], t["bg"]) >= 4.5],
            "dots in the plain colours that can be seen": [t["name"] for t in T if min(contrast(c, t["bg"]) for c in t["plain"][:3]) >= 3]}

def no_fixed_colour():
    """One colour that we choose ourselves can't be readable on white and on the Mac's dark window: the two contrasts multiplied are always the contrast of the two windows."""
    windows = contrast("#ffffff", "#1d1d1d"); assert windows < 4.5 ** 2; return round(windows, 2)

def self_test():
    # Pairs of Sharma, Wu and Dalal 2005, table 1, and the two ends of the contrast scale
    for one, two, want in (((50, 2.6772, -79.7751), (50, 0, -82.7485), 2.0425), ((50, 2.5, 0), (50, 0, -2.5), 4.3065), ((50, 2.5, 0), (73, 25, -18), 27.1492), ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644), ((2.0776, .0795, -1.135), (.9033, -.0636, -.5514), .9082), ((50, 2.49, -.001), (50, -2.49, .0011), 7.2195)):
        assert abs(ciede2000(one, two) - want) < 1e-4, (one, two, ciede2000(one, two), want)
    assert contrast("#000", "#fff") == 21 and contrast("#777777", "#ffffff") < 4.5 < contrast("#767676", "#ffffff")

if __name__ == "__main__":
    self_test(); now = json.loads(json.dumps({"web": web(), "terminals": terminals(), "choices": choices(), "white against the darkest window": no_fixed_colour()})); file = HERE / "data/colours.json"
    if "--write" in sys.argv: file.write_text(json.dumps(now, indent=1) + "\n")
    assert json.loads(file.read_text()) == now, "data/colours.json is not what the colours give today"
    for theme in now["web"].values(): assert min(theme["contrast"].values()) >= 4.5 and min(x[0] for x in theme["apart"].values()) >= 10, theme
    print("colours: the data is what the product's colours give")
