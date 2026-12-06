"""Copy the bundled entry and verify the resulting file."""

import hashlib
from pathlib import Path
import shutil
import struct
import sys
import zlib


def png_dimensions(data):
    if not data.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR") or len(data) < 33:
        raise ValueError("output has an invalid PNG header")
    offset = 8
    has_image_data = False
    while offset + 12 <= len(data):
        length, kind = struct.unpack_from(">I4s", data, offset)
        end = offset + 8 + length
        if end + 4 > len(data):
            break
        checksum, = struct.unpack_from(">I", data, end)
        if zlib.crc32(data[offset + 4:end]) != checksum:
            raise ValueError("output has a corrupt PNG chunk")
        if kind == b"IDAT":
            has_image_data = True
        if kind == b"IEND" and length == 0 and end + 4 == len(data) and has_image_data:
            return struct.unpack_from(">II", data, 16)
        offset = end + 4
    raise ValueError("output has incomplete PNG data")


def main():
    source = Path(__file__).resolve().with_name("image.png")
    destination = Path(sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png")
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
    except OSError:
        destination = Path.cwd() / "output" / "entry.png"
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)

    data = destination.read_bytes()
    if len(data) > 1_048_576:
        raise ValueError("output exceeds 1 MiB")
    width, height = png_dimensions(data)
    if (width, height) != (1024, 1024):
        raise ValueError(f"expected 1024x1024, got {width}x{height}")
    print(f"{destination} | {len(data)} bytes | {width}x{height} | SHA-256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Entry error: {error}")
