"""Copy and verify the bundled competition entry."""

import hashlib
from pathlib import Path
import shutil
import struct
import sys
import zlib


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576


def verify_png(data):
    if len(data) > MAX_BYTES:
        raise ValueError("PNG exceeds 1 MiB")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("invalid PNG signature")

    offset = len(PNG_SIGNATURE)
    saw_image_data = False
    while offset + 12 <= len(data):
        length, kind = struct.unpack_from(">I4s", data, offset)
        payload_end = offset + 8 + length
        if payload_end + 4 > len(data):
            raise ValueError("truncated PNG chunk")
        expected_crc, = struct.unpack_from(">I", data, payload_end)
        if zlib.crc32(data[offset + 4:payload_end]) != expected_crc:
            raise ValueError(f"invalid CRC in {kind!r} chunk")

        if offset == len(PNG_SIGNATURE):
            if kind != b"IHDR" or length != 13:
                raise ValueError("invalid PNG header chunk")
            width, height, depth, color, compression, filters, interlace = (
                struct.unpack_from(">IIBBBBB", data, offset + 8)
            )
            if (width, height) != (1024, 1024):
                raise ValueError(f"expected 1024x1024 PNG, got {width}x{height}")
            valid_depths = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8),
                            4: (8, 16), 6: (8, 16)}
            if (depth not in valid_depths.get(color, ()) or compression != 0
                    or filters != 0 or interlace not in (0, 1)):
                raise ValueError("invalid PNG header fields")
        elif kind == b"IHDR":
            raise ValueError("duplicate PNG header chunk")

        offset = payload_end + 4
        if kind == b"IDAT":
            saw_image_data = True
        if kind == b"IEND":
            if length or offset != len(data) or not saw_image_data:
                raise ValueError("invalid PNG ending")
            return

    raise ValueError("missing PNG ending")


def main():
    destination = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/output/entry.png")
    source = Path(__file__).resolve().with_name("image.png")
    try:
        shutil.copyfile(source, destination)
        data = destination.read_bytes()
        verify_png(data)
    except (OSError, ValueError) as error:
        print(f"Entry error for {destination}: {error}", file=sys.stderr)
        return 1

    digest = hashlib.sha256(data).hexdigest()
    print(f"{destination} | {len(data)} bytes | 1024x1024 | SHA-256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
