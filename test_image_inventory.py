import struct
import tempfile
import unittest
from pathlib import Path

from image_inventory import dimensions


class ImageInventoryTests(unittest.TestCase):
    def test_reads_png_dimensions_from_header(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.png"
            path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", 640, 480))
            self.assertEqual(dimensions(path), ("PNG", 640, 480))

    def test_reads_gif_dimensions(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.gif"
            path.write_bytes(b"GIF89a" + struct.pack("<HH", 320, 200))
            self.assertEqual(dimensions(path), ("GIF", 320, 200))

    def test_skips_unrecognized_files(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "notes.txt"
            path.write_text("hello")
            self.assertIsNone(dimensions(path))


if __name__ == "__main__":
    unittest.main()
