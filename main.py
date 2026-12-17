#!/usr/bin/env python3
"""Entry for make.fun: "One Image: A Friendly Robot Trying to Bake Bread".

Copies the bundled entry.png (1024x1024) to the output directory:
$MAKEFUN_OUTPUT_DIR when set, otherwise /output.
Standard library only.
"""

import os
import shutil
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # 1 MiB gate limit
EXPECTED_SIZE = (1024, 1024)


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from a PNG IHDR chunk, checking its shape first."""
    if len(data) < 33 or not data.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG file")
    ihdr_length, ihdr_type = struct.unpack(">I4s", data[8:16])
    if ihdr_type != b"IHDR" or ihdr_length != 13:
        raise ValueError("entry.png has no well-formed IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width == 0 or height == 0:
        raise ValueError("entry.png declares a zero dimension")
    return width, height


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    destination = os.path.join(output_dir, "entry.png")

    with open(source, "rb") as fh:
        data = fh.read()

    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    dimensions = png_dimensions(data)
    if dimensions != EXPECTED_SIZE:
        raise ValueError(f"entry.png is {dimensions}, expected {EXPECTED_SIZE}")

    os.makedirs(output_dir, exist_ok=True)
    # Write via a sibling temp file, then rename, so a reader never sees a
    # half-copied picture; verify the landed size before reporting success.
    staging = destination + ".tmp"
    shutil.copyfile(source, staging)
    if os.path.getsize(staging) != len(data):
        os.unlink(staging)
        raise IOError("copied entry.png changed size in transit")
    os.replace(staging, destination)
    print(f"wrote {destination} ({len(data)} bytes, {dimensions[0]}x{dimensions[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
