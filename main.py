#!/usr/bin/env python3
"""Write the sleepy owl barista entry image to $OUTPUT_DIR/entry.png.

The bundled entry-art.png (1024x1024, at most 1 MiB) is validated for its
PNG signature and IHDR dimensions, then copied atomically with mode 0644.
The output directory defaults to /output and can be overridden with the
OUTPUT_DIR environment variable for local testing. No network, no base64,
no randomness: every run writes the identical file.
"""
import os
import struct
import sys
import tempfile

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
EXPECTED_SIZE = (1024, 1024)


def validate(data: bytes) -> None:
    """Raise ValueError unless data is a 1024x1024 PNG within the cap."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry art too large: {len(data)} bytes")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry art is not a PNG")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("entry art is missing its IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(
            f"entry art is {width}x{height}, expected 1024x1024"
        )


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry-art.png"), "rb") as handle:
        data = handle.read()
    validate(data)

    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(
        dir=out_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, os.path.join(out_dir, "entry.png"))
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise
    return 0


if __name__ == "__main__":
    sys.exit(main())
