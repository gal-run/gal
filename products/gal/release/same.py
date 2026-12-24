"""Gives a program for a Mac the same label (its UUID) each time. The linker makes it from names of temporary files, and everything else in the program is the
same already. The label comes from the content here. If the program is signed, the sums in its signature are made anew, because they cover the label."""
import hashlib
import pathlib
import struct
import sys

file = pathlib.Path(sys.argv[1])
data = bytearray(file.read_bytes())
at, label, signature = 32, 0, 0
for _ in range(struct.unpack_from("<I", data, 16)[0]):
    command, size = struct.unpack_from("<II", data, at)
    if command == 0x1B:
        label = at + 8
    elif command == 0x1D:
        signature = struct.unpack_from("<I", data, at + 8)[0]
    at += size
assert label, "there is no label"


def sums():
    """Where the sum of each page stands, and what it has to be."""
    if not signature:
        return
    magic, _, parts = struct.unpack_from(">III", data, signature)
    assert magic == 0xFADE0CC0
    directory = signature + next(o for t, o in (struct.unpack_from(">II", data, signature + 12 + 8 * n) for n in range(parts)) if t == 0)
    magic, _, _, _, first, _, _, pages, limit = struct.unpack_from(">9I", data, directory)
    length, kind, _, page = struct.unpack_from("4B", data, directory + 36)
    assert magic == 0xFADE0C02 and (length, kind) == (32, 2)
    for n in range(pages):
        start = n << page
        yield directory + first + 32 * n, hashlib.sha256(data[start:min(start + (1 << page), limit)]).digest()


assert all(data[place:place + 32] == right for place, right in sums()), "the signature wasn't right before"
data[label:label + 16] = bytes(16)
new = bytearray(hashlib.sha256(data[:signature or len(data)]).digest()[:16])
# A label that is made from a sum says so itself.
new[6], new[8] = new[6] & 0x0F | 0x80, new[8] & 0x3F | 0x80
data[label:label + 16] = new
for place, right in sums():
    data[place:place + 32] = right
file.write_bytes(data)
