#!/usr/bin/env python3
"""Write the sleepy owl barista picture to /output/entry.png.
Revision: the lopsided heart is the joke, kept tilted.

The frozen moment: a tiny owl in a cafe apron, one eye half-shut,
pouring steamed milk with total concentration into a big ceramic
mug, while the latte heart comes out hilariously crooked -- tilted,
one lobe huge, the other squashed, tip bent sideways. Earnest
effort, lopsided payoff, readable at thumbnail size.

The artwork ships beside this file as entry.jpg (1024x1024 JPEG,
under 1 MiB). The gate accepts a whole PNG or JPEG at
/output/entry.png, so the program validates the bytes and copies
them there unchanged. No network, no dependencies.
"""

import os
from pathlib import Path

MAX_BYTES = 1_048_576  # 1 MiB gate cap
SOURCE = Path(__file__).resolve().parent / "entry.jpg"


def validate(data: bytes) -> bytes:
    """Return the image bytes, or raise if they break the gate."""
    if not data:
        raise ValueError("image is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, limit is {MAX_BYTES}")
    is_jpeg = data[:3] == b"\xff\xd8\xff" and data[-2:] == b"\xff\xd9"
    is_png = data[:8] == b"\x89PNG\r\n\x1a\n"
    if not (is_jpeg or is_png):
        raise ValueError("image must be a whole PNG or JPEG")
    return data


def output_dir() -> Path:
    """Resolve where entry.png should be written.

    An explicit MAKEFUN_OUTPUT_DIR wins, then the harness /output
    directory when it exists and is writable, and finally an output
    folder beside this file for local runs.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured)
    harness_dir = Path("/output")
    if harness_dir.is_dir() and os.access(harness_dir, os.W_OK):
        return harness_dir
    return Path(__file__).resolve().parent / "output"


def main() -> None:
    """Validate the bundled picture and write it to entry.png."""
    data = validate(SOURCE.read_bytes())
    destination = output_dir()
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / "entry.png"
    # Re-validate right before writing so nothing unchecked reaches
    # disk, and pin the file mode so the grader can read it back.
    target.write_bytes(validate(data))
    try:
        target.chmod(0o644)
    except OSError:
        pass  # Some mounted filesystems refuse chmod; do not fail.
    print(f"wrote {target} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
