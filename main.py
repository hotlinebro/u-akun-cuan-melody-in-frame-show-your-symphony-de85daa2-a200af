"""Entry point: write the entry image to /output/entry.png.

The image is rendered by render.py (same repository) from the entrant's
own SYMPHONY melody and shipped here as entry.png; this program only
copies it to the output path, using the standard library alone so it
runs in the grading sandbox with no dependencies and no network.
"""

import os
import shutil


def main():
    os.makedirs("/output", exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dst = "/output/entry.png"
    shutil.copy(src, dst)
    size = os.path.getsize(dst)
    print(f"wrote {dst}: {size} bytes")
    assert size <= 1_048_576, "entry over the 1 MiB gate"


if __name__ == "__main__":
    main()
