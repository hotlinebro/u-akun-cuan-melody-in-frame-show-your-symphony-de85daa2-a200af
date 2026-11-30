"""Entry point: write the entry image to /output/entry.png.

The image is rendered by render.py (same repository) from the entrant's
own SYMPHONY melody and shipped here as entry.png; this program only
copies it to the output path, using the standard library alone so it
runs in the grading sandbox with no dependencies and no network.
"""

import os
import shutil
import struct


def _check_png(path):
    """Gate self-check: whole PNG, at most 1024x1024 px, at most 1 MiB."""
    with open(path, "rb") as f:
        head = f.read(33)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert head[12:16] == b"IHDR", "no IHDR"
    width, height = struct.unpack(">II", head[16:24])
    assert width <= 1024 and height <= 1024, f"{width}x{height} over gate"
    size = os.path.getsize(path)
    assert size <= 1_048_576, "entry over the 1 MiB gate"
    return width, height, size


def main():
    os.makedirs("/output", exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dst = "/output/entry.png"
    shutil.copy(src, dst)
    width, height, size = _check_png(dst)
    print(f"wrote {dst}: {width}x{height}, {size} bytes")


if __name__ == "__main__":
    main()
