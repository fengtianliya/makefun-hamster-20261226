"""Emit a single square illustration of the croissant heist."""
import os
from pathlib import Path
from struct import unpack_from
from zlib import crc32

SIDE = 1024
MAX_SIZE = 1 << 20


def picture():
    data = Path(__file__).with_name("art.png").read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) > MAX_SIZE:
        raise ValueError("Expected a PNG within one MiB")
    if unpack_from(">II", data, 16) != (SIDE, SIDE):
        raise ValueError("Expected 1024 by 1024 pixels")
    # Check the stored illustration before emitting it, including IDAT and IEND.
    pos = 8
    saw_pixels = False
    while pos + 12 <= len(data):
        size, tag = unpack_from(">I4s", data, pos)
        end = pos + 8 + size
        if end + 4 > len(data):
            raise ValueError("Incomplete chunk")
        if crc32(data[pos + 4:end]) != unpack_from(">I", data, end)[0]:
            raise ValueError("PNG checksum mismatch")
        if pos == 8 and (tag != b"IHDR" or size != 13):
            raise ValueError("Invalid picture header")
        if tag == b"IDAT" and size:
            saw_pixels = True
        pos = end + 4
        if tag == b"IEND":
            if size or pos != len(data) or not saw_pixels:
                raise ValueError("Unexpected end of picture")
            return data
    raise ValueError("Missing end of picture")


def main():
    target = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    target.mkdir(parents=True, exist_ok=True)
    (target / "entry.png").write_bytes(picture())


if __name__ == "__main__":
    main()
