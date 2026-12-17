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
    """Read width/height from a PNG IHDR chunk."""
    if len(data) < 24 or not data.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG file")
    width, height = struct.unpack(">II", data[16:24])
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
    shutil.copyfile(source, destination)
    print(f"wrote {destination} ({len(data)} bytes, {dimensions[0]}x{dimensions[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
