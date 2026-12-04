#!/usr/bin/env python3
"""Entrypoint for the make.fun news-image-20261204 bounty.

Copies the pre-rendered entry.png (shipped beside this file) into the
output directory the harness requests.

Standard library only: no third-party imports, no network calls, no
timestamps, no randomness. The image is rendered at build time by
build_image.py; this file only copies it.
"""

import os
import shutil
import struct
import sys

ENTRY = "entry.png"
MAX_BYTES = 1048576
MAX_DIMENSION = 1024


def png_dimensions(path):
    """Read width/height from a PNG IHDR chunk (stdlib only)."""
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: %s" % path)
    if header[12:16] != b"IHDR":
        raise ValueError("missing PNG IHDR chunk: %s" % path)
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def self_check(path):
    """Print every gate limit entry.png passes, to stderr."""
    size = os.path.getsize(path)
    width, height = png_dimensions(path)
    checks = [
        ("size %d bytes <= %d" % (size, MAX_BYTES), size <= MAX_BYTES),
        ("width %d <= %d" % (width, MAX_DIMENSION), width <= MAX_DIMENSION),
        ("height %d <= %d" % (height, MAX_DIMENSION),
         height <= MAX_DIMENSION),
    ]
    ok = True
    for label, passed in checks:
        print("gate %s: %s" % (label, "PASS" if passed else "FAIL"),
              file=sys.stderr)
        ok = ok and passed
    return ok


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, ENTRY)
    shutil.copyfile(source, target)
    size = os.path.getsize(target)
    print("wrote %s (%d bytes)" % (target, size))
    if not self_check(target):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
