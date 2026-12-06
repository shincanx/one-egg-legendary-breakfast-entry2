"""Entry point: copy the rendered plate into the official output folder.

Reads jewel-nest.png shipped beside this file, validates it as a real
1024x1024 PNG, and writes it to $MAKEFUN_OUTPUT_DIR/entry.png, then
reads the copy back and checks the bytes match. Writes nowhere else.
Standard library only.
"""
import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

IMAGE_NAME = "jewel-nest.png"
OUTPUT_NAME = "entry.png"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 8 * 1024 * 1024

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_png(path):
    try:
        data = path.read_bytes()
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        fail(f"{path} is not a PNG file")
    if len(data) > MAX_BYTES:
        fail(f"{path} is {len(data)} bytes, over the {MAX_BYTES} limit")
    # First chunk must be IHDR; check its length, type, dims and CRC.
    if len(data) < 33:
        fail(f"{path} is too short for a PNG header")
    length = struct.unpack(">I", data[8:12])[0]
    if length != 13 or data[12:16] != b"IHDR":
        fail(f"{path} has no IHDR chunk first")
    width, height = struct.unpack(">II", data[16:24])
    stored_crc = struct.unpack(">I", data[29:33])[0]
    actual_crc = zlib.crc32(data[12:29]) & 0xFFFFFFFF
    if stored_crc != actual_crc:
        fail(f"{path} IHDR CRC mismatch")
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail(f"{path} is {width}x{height}, expected "
             f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")
    return data


def main():
    here = Path(__file__).resolve().parent
    source = here / IMAGE_NAME
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    data = read_png(source)
    target = os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], OUTPUT_NAME)
    with open(target, "wb") as handle:
        handle.write(data)
    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        fail(f"read-back check failed for {target}")
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {target} ({len(data)} bytes, sha256 {digest})")


if __name__ == "__main__":
    main()
