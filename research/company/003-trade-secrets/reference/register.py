"""The trade-secret register and its checks, as code (study 003, formal/Secret.lean).

The four regimes studied share three conditions: the information is not generally known, it has value because it is secret,
and its holder takes reasonable measures to keep it secret. Nothing is a trade secret by default: an item needs an entry on
the register with an owner, a reason, a review date and a need-to-know list.
"""

ENTRY_FIELDS = ("item", "owner", "reason", "review_by", "need_to_know")


def valid_entry(entry):
    """An entry designates an item only when every field is filled and someone needs to know it."""
    return bool(entry) and all(entry.get(f) for f in ENTRY_FIELDS) and isinstance(entry["need_to_know"], (list, tuple, set))


def reasonable_measures(readers, entry):
    """Everyone who can read the item is on its need-to-know list."""
    return set(readers) <= set(entry["need_to_know"])


def is_trade_secret(info, readers, entry):
    return (not info["generally_known"]) and info["value_from_secrecy"] and valid_entry(entry) and reasonable_measures(readers, entry)


def publish(info):
    return {**info, "generally_known": True}


def batch_review(info, entry, released):
    """Each merge batch: an item with a valid, unreleased entry stays closed; any other item is published."""
    if valid_entry(entry) and not released:
        return dict(info)
    return publish(info)
