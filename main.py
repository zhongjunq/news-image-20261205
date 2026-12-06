"""Entry program for the news-image-20261205 bounty.

Copies the finished front page (entry.png, built for this entry and shipped
in this repository) to the output directory as entry.png.

Run it:
    python3 main.py
which writes /output/entry.png (set MAKEFUN_OUTPUT_DIR to write elsewhere).

Standard library only; no network. The copy is byte-for-byte, so repeated
runs always produce identical output.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_dimensions(data):
    """Width and height from a PNG header, or None if not a PNG."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def jpeg_dimensions(data):
    """Width and height from a JPEG frame header, or None if not a JPEG."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        return None
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        size = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + size
    return None


def check_limits(path):
    """Return a list of gate-limit violations for the file at path."""
    problems = []
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        problems.append(f"{size} bytes exceeds the {MAX_BYTES} byte cap")
    with open(path, "rb") as handle:
        head = handle.read(1 << 20)
    dims = png_dimensions(head) or jpeg_dimensions(head)
    if dims is None:
        problems.append("not a PNG or JPEG image")
    elif dims[0] > MAX_SIDE or dims[1] > MAX_SIDE:
        problems.append(f"{dims[0]}x{dims[1]} exceeds {MAX_SIDE}x{MAX_SIDE}")
    return problems


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, target)
    problems = check_limits(target)
    size = os.path.getsize(target)
    if problems:
        for problem in problems:
            print(f"entry.png fails a gate limit: {problem}", file=sys.stderr)
        return 1
    print(f"wrote {target} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
