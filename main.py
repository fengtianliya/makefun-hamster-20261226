"""The whole croissant has to come home. Render the offline master."""
import os
from pathlib import Path
from struct import unpack_from
from zlib import crc32, decompress

MASTER = Path(__file__).with_name("art.png")


def illustration(path):
    png = path.read_bytes()
    if len(png) > 1 << 20 or not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Expected a PNG of at most one MiB")
    offset = 8
    compressed = bytearray()
    palette = False
    while offset + 12 <= len(png):
        size, name = unpack_from(">I4s", png, offset)
        stop = offset + 8 + size
        if stop + 4 > len(png) or crc32(png[offset+4:stop]) != unpack_from(">I", png, stop)[0]:
            raise ValueError("Damaged illustration")
        if offset == 8 and (name != b"IHDR" or size != 13 or
                            unpack_from(">II", png, 16) != (1024, 1024)):
            raise ValueError("Expected a 1024 by 1024 master")
        if name == b"IHDR" and png[offset+16:stop] != bytes((8, 3, 0, 0, 0)):
            raise ValueError("Expected an indexed kitchen scene")
        if name == b"PLTE":
            palette = 0 < size <= 768 and size % 3 == 0
        if name == b"IDAT":
            compressed.extend(png[offset+8:stop])
        offset = stop + 4
        if name == b"IEND" and not size and offset == len(png):
            if not palette or not compressed or len(decompress(compressed)) != 1024 * 1025:
                raise ValueError("Missing palette or incomplete scanlines")
            return png
    raise ValueError("Incomplete picture")


def main():
    image = illustration(MASTER)
    output = Path(os.getenv("MAKEFUN_OUTPUT_DIR") or "/output")
    output.mkdir(parents=True, exist_ok=True)
    (output / "entry.png").write_bytes(image)


if __name__ == "__main__":
    main()
