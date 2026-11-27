"""Build a CSV inventory of common raster images using their headers."""

from __future__ import annotations

import argparse
import csv
import struct
import sys
from pathlib import Path


def dimensions(path: Path) -> tuple[str, int, int] | None:
    with path.open("rb") as image:
        head = image.read(32)
        if head.startswith(b"\x89PNG\r\n\x1a\n") and len(head) >= 24:
            return "PNG", *struct.unpack(">II", head[16:24])
        if head[:6] in (b"GIF87a", b"GIF89a") and len(head) >= 10:
            return "GIF", *struct.unpack("<HH", head[6:10])
        if head[:2] == b"BM" and len(head) >= 26:
            width, height = struct.unpack("<ii", head[18:26])
            return "BMP", width, abs(height)
        if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
            chunk = head[12:16]
            if chunk == b"VP8X" and len(head) >= 30:
                width = 1 + int.from_bytes(head[24:27], "little")
                height = 1 + int.from_bytes(head[27:30], "little")
                return "WebP", width, height
            if chunk == b"VP8 " and len(head) >= 30 and head[23:26] == b"\x9d\x01\x2a":
                width, height = struct.unpack("<HH", head[26:30])
                return "WebP", width & 0x3FFF, height & 0x3FFF
            if chunk == b"VP8L" and len(head) >= 25 and head[20] == 0x2F:
                bits = int.from_bytes(head[21:25], "little")
                return "WebP", (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
            return None
        if head[:2] != b"\xff\xd8":
            return None
        image.seek(2)
        while marker := image.read(1):
            if marker != b"\xff":
                continue
            code = image.read(1)
            while code == b"\xff":
                code = image.read(1)
            if not code or code in (b"\xd8", b"\xd9"):
                continue
            length_bytes = image.read(2)
            if len(length_bytes) != 2:
                break
            length = struct.unpack(">H", length_bytes)[0]
            if code[0] in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                data = image.read(5)
                if len(data) == 5:
                    height, width = struct.unpack(">HH", data[1:5])
                    return "JPEG", width, height
                break
            image.seek(length - 2, 1)
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a CSV inventory of image files.")
    parser.add_argument("directory", type=Path, help="directory to scan")
    parser.add_argument("--recursive", action="store_true", help="include subdirectories")
    parser.add_argument("--min-width", type=int, default=0, help="keep images at least this wide")
    parser.add_argument("--min-height", type=int, default=0, help="keep images at least this tall")
    parser.add_argument("--output", type=Path, help="CSV output path, or stdout when omitted")
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error(f"not a directory: {args.directory}")
    if args.min_width < 0 or args.min_height < 0:
        parser.error("minimum dimensions cannot be negative")

    paths = args.directory.rglob("*") if args.recursive else args.directory.iterdir()
    rows = []
    for path in sorted(paths):
        if not path.is_file():
            continue
        try:
            result = dimensions(path)
            if result is None:
                continue
            image_format, width, height = result
            if width < args.min_width or height < args.min_height:
                continue
            rows.append((path.relative_to(args.directory), image_format, width, height, path.stat().st_size))
        except OSError as exc:
            print(f"warning: cannot read {path}: {exc}", file=sys.stderr)

    output = args.output.open("w", newline="", encoding="utf-8") if args.output else sys.stdout
    try:
        writer = csv.writer(output)
        writer.writerow(("path", "format", "width", "height", "bytes"))
        writer.writerows(rows)
    finally:
        if args.output:
            output.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
