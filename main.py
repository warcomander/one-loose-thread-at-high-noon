#!/usr/bin/env python3
"""One loose thread, held taut between brush and sock, at high noon.

Running this file hands the entered picture to the grader. The
picture itself lives beside the script as entry.jpg: a flat disc
robot vacuum in a tiny cowboy hat, sweating, facing one furious
striped sock across a living-room rug, a red thread snagged from
the sock's unravelling toe into the vacuum's side brush, and a
gunslinger shadow thrown across the wall behind the sock.

Nothing is drawn or fetched here. The script only proves the
picture is whole -- a complete 1024x1024 JPEG under the one
mebibyte cap -- and then places those exact bytes at
/output/entry.png. Every run therefore delivers the identical
image, offline, with the standard library alone.
"""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(ROOT, "entry.jpg")
TARGET = "/output/entry.png"
CAP = 1024 * 1024
EDGE = 1024


def jpeg_dimensions(blob):
    """Walk JPEG segments until the start-of-frame gives the size."""
    if blob[:2] != b"\xff\xd8":
        raise ValueError("missing JPEG opening marker")
    pos = 2
    while pos + 4 <= len(blob):
        if blob[pos] != 0xFF:
            raise ValueError("segment does not start with a marker")
        kind = blob[pos + 1]
        if kind == 0xDA:  # scan data begins; no frame header found
            break
        span = (blob[pos + 2] << 8) | blob[pos + 3]
        if kind in (0xC0, 0xC1, 0xC2):
            height = (blob[pos + 5] << 8) | blob[pos + 6]
            width = (blob[pos + 7] << 8) | blob[pos + 8]
            return width, height
        pos += 2 + span
    raise ValueError("no start-of-frame segment in picture")


def guard(blob):
    """Refuse anything that is not the whole entered picture."""
    if len(blob) == 0:
        raise ValueError("picture file is empty")
    if len(blob) > CAP:
        raise ValueError("picture file is over the size cap")
    if blob[-2:] != b"\xff\xd9":
        raise ValueError("picture file is truncated")
    if jpeg_dimensions(blob) != (EDGE, EDGE):
        raise ValueError("picture is not square 1024 by 1024")


def place(blob):
    """Write via a staging file so the target is never half-written.

    The rename at the end is atomic on the same filesystem, so a
    reader of the target sees either the previous picture or this
    one complete, never a torn mixture of the two.
    """
    folder = os.path.dirname(TARGET)
    os.makedirs(folder, exist_ok=True)
    staging = TARGET + ".part"
    with open(staging, "wb") as handle:
        handle.write(blob)
    os.replace(staging, TARGET)


def run():
    try:
        with open(PICTURE, "rb") as handle:
            blob = handle.read()
        guard(blob)
    except (OSError, ValueError) as trouble:
        print("not delivering: %s" % trouble, file=sys.stderr)
        return 1
    place(blob)
    print("placed %d bytes at %s" % (len(blob), TARGET))
    return 0


if __name__ == "__main__":
    sys.exit(run())
