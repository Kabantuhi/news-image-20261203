#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261203 bounty.

Checks the pre-rendered entry.png (PNG magic, exactly 1024x1024, at most
1 MiB) and copies it to the harness output directory. Standard library
only, so it runs anywhere Python 3 does.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
LIMIT = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PNG_IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def fail(message):
    print(message, file=sys.stderr)
    return 1


def run():
    try:
        with open(SOURCE, "rb") as handle:
            blob = handle.read()
    except OSError as exc:
        return fail("cannot read entry.png: %s" % exc)
    if len(blob) > LIMIT:
        return fail("entry.png too large: %d bytes" % len(blob))
    if blob[:8] != PNG_MAGIC:
        return fail("entry.png is not a PNG")
    if not blob.endswith(PNG_IEND):
        return fail("entry.png is truncated: no IEND chunk at the end")
    if len(blob) < 33:
        return fail("entry.png too short to hold a header")
    if blob[12:16] != b"IHDR":
        return fail("entry.png first chunk is not IHDR")
    if blob[25] != 3:
        return fail("entry.png is not a palette PNG (color type %d)"
                    % blob[25])
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != (1024, 1024):
        return fail("entry.png is %dx%d, expected 1024x1024"
                    % (width, height))
    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(dest_dir, exist_ok=True)
    shutil.copyfile(SOURCE, os.path.join(dest_dir, "entry.png"))
    print("entry.png OK: %d bytes, 1024x1024 -> %s" % (len(blob), dest_dir))
    return 0


if __name__ == "__main__":
    sys.exit(run())
