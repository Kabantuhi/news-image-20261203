#!/usr/bin/env python3
"""Validate entry.png and copy it to the output directory.

Usage: python3 main.py [output-dir]   (default output dir: /output)
Checks, in order: file size, PNG magic, minimum length, dimensions.
Exits non-zero with a message on any failed check.
"""

import os
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PNG_IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"
MAX_BYTES = 1048576


def abort(message):
    print("main.py: rejected: %s" % message, file=sys.stderr)
    sys.exit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/output"
    try:
        with open(src, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        abort("cannot read entry.png: %s" % exc)
    if len(raw) == 0 or len(raw) > MAX_BYTES:
        abort("size %d outside 1..1048576 bytes" % len(raw))
    if raw[:8] != PNG_MAGIC:
        abort("bad PNG magic")
    if len(raw) < 33:
        abort("file shorter than 33 bytes")
    if raw[-12:] != PNG_IEND:
        abort("missing IEND chunk (truncated PNG)")
    if raw[12:16] != b"IHDR":
        abort("first chunk is not IHDR")
    if raw[25] != 3:
        abort("color type %d, expected 3 (palette)" % raw[25])
    width, height = struct.unpack(">II", raw[16:24])
    if (width, height) != (1024, 1024):
        abort("dimensions %dx%d, expected 1024x1024" % (width, height))
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(raw)
    print("main.py: wrote %s (%d bytes)" % (dest, len(raw)))


if __name__ == "__main__":
    main()
