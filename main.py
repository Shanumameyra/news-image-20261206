#!/usr/bin/env python3
"""news-image-20261206 entry (Python 3.13, stdlib only).

Writes the front page of Sunday 6 December 2026 to /output/entry.png.
The image is drawn at build time by render.py (Pillow, fixed seed, no
network, no clock) and bundled here as entry.png; this program copies it
to the output directory, exactly the kit starter's pattern, so grading
needs no network and no third-party package.

Outside the grader, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import hashlib
import os
import shutil
import sys
from pathlib import Path

MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_size(data):
    """Width/height from a PNG IHDR, or None when the bytes are not a PNG."""
    sig = b"\x89PNG\r\n\x1a\n"
    if len(data) >= 24 and data[:8] == sig and data[12:16] == b"IHDR":
        w = int.from_bytes(data[16:20], "big")
        h = int.from_bytes(data[20:24], "big")
        return w, h
    return None


def main():
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    dst = out_dir / "entry.png"
    data = src.read_bytes()
    size = png_size(data)
    problems = []
    if len(data) > MAX_BYTES:
        problems.append(f"entry.png is {len(data)} bytes (max {MAX_BYTES})")
    if size is None:
        problems.append("entry.png is not a PNG whose size can be read")
    elif size[0] > MAX_WIDTH or size[1] > MAX_HEIGHT:
        problems.append(
            f"entry.png is {size[0]}x{size[1]} pixels "
            f"(max {MAX_WIDTH}x{MAX_HEIGHT})"
        )
    for p in problems:
        print(f"main.py: gate refuses entry.png: {p}", file=sys.stderr)
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    except OSError as exc:
        # Read-only mount: never crash, report and exit non-zero instead.
        print(f"main.py: cannot write {dst}: {exc}", file=sys.stderr)
        return 1
    # Verify the copy byte-for-byte; a partial write must not pass silently.
    try:
        written = dst.read_bytes()
    except OSError as exc:
        print(f"main.py: cannot read back {dst}: {exc}", file=sys.stderr)
        return 1
    if written != data:
        print("main.py: copied entry.png does not match the bundled file",
              file=sys.stderr)
        return 1
    print(
        f"wrote {dst} ({len(data)} bytes, "
        f"{size[0]}x{size[1]}, sha256 "
        f"{hashlib.sha256(data).hexdigest()})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
