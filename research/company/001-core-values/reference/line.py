"""The line between open and secret, as code (study 001, formal/Line.lean).

An item is described only by its own properties. `classify` takes nothing else: no date, product, price, vendor, law or
headcount. Open is the default; a secret verdict names exactly one reason, and that reason is a property the item has.
"""

PROPERTIES = ("published", "credential", "personal", "customer", "attack", "third_party", "designated")

# Checked in this order, so an item with several reasons still gets exactly one verdict.
REASONS = (
    ("credential", "credential"),     # keys, tokens, passwords
    ("personal", "personal"),         # personal or health data its subject has not chosen to publish
    ("customer", "customer"),         # customer data and what customers told us in confidence
    ("attack", "attack"),             # detail that would help an attacker: addresses, topology, an unfixed weakness
    ("third_party", "third_party"),   # material we have no right to redistribute
    ("designated", "trade_secret"),   # an entry on the trade-secret register
)


def classify(item):
    """Return "open" or "secret:<reason>" for a mapping of the seven properties to booleans."""
    missing = [p for p in PROPERTIES if p not in item]
    if missing:
        raise ValueError(f"missing properties: {', '.join(missing)}")
    if item["published"]:
        return "open"
    for prop, reason in REASONS:
        if item[prop]:
            return "secret:" + reason
    return "open"


def holds(item, verdict):
    """The property a secret verdict stands for."""
    reason = verdict.split(":", 1)[1]
    return any(item[prop] for prop, r in REASONS if r == reason)


def replay(decisions, coding=None):
    """Compare classify with each recorded founder verdict. coding="registered" uses the registered codebook where it differs."""
    out = []
    for d in decisions:
        c = d.get("registered_coding") if coding == "registered" else None
        props, want = (c["properties"], c["founder_verdict"]) if c else (d["properties"], d["founder_verdict"])
        out.append((d["item"], want, classify(props)))
    return out
