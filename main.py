"""Validate the front-page PNG and copy it to the output directory.

Reads entry.png next to this script, checks that it is a real 1024x1024
palette PNG, then writes it to /output/entry.png (or the directory given
as the first argument). Any failed check aborts with a message instead
of writing anything.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PNG_IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def abort(message):
    print("ERROR: " + message, file=sys.stderr)
    raise SystemExit(1)


def main():
    src = os.path.join(HERE, "entry.png")
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/output"
    with open(src, "rb") as fh:
        raw = fh.read()
    if len(raw) < 33:
        abort("file too small to be a PNG (%d bytes)" % len(raw))
    if raw[:8] != PNG_MAGIC:
        abort("bad PNG magic bytes")
    if raw[-12:] != PNG_IEND:
        abort("missing IEND chunk (file is truncated)")
    if raw[12:16] != b"IHDR":
        abort("first chunk is not IHDR")
    if raw[25] != 3:
        abort("expected palette colour type 3, got %d" % raw[25])
    width = int.from_bytes(raw[16:20], "big")
    height = int.from_bytes(raw[20:24], "big")
    if width != 1024 or height != 1024:
        abort("expected 1024x1024, got %dx%d" % (width, height))
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("ok: %s (%d bytes) sha256=%s"
          % (dst, len(raw), hashlib.sha256(raw).hexdigest()))


if __name__ == "__main__":
    main()
