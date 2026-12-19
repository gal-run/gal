"""Publishing without a second source, as code (study 002, formal/Publish.lean).

`places` maps each item to the list of trees where it is maintained ("closed", "public"). A move leaves one place; a copy
adds the public place and keeps the closed one, so two copies must then be maintained.
"""


def single_source(places):
    return all(len(where) <= 1 for where in places.values())


def move(places, item):
    out = dict(places)
    out[item] = ["public"]
    return out


def copy(places, item):
    out = dict(places)
    out[item] = ["public"] + list(places.get(item, []))
    return out


def publish_if_allowed(blocked, places, item):
    """Leave an item with a secrecy reason where it is; move any other item."""
    return dict(places) if blocked(item) else move(places, item)


def append_published(history, snapshot):
    """The public mirror only grows: a publication appends and never removes."""
    return list(history) + [snapshot]
