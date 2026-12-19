import unittest
import sys
from PIL import Image, ImageDraw, ImageFont
from recognition import Reader


@unittest.skipUnless(sys.platform == "win32", "Windows OCR")
class English(unittest.TestCase):
    def test_fixture(self):
        frame = Image.new("RGB", (700,160), "black")
        ImageDraw.Draw(frame).text((45,48), "Stay close to me",
                                   font=ImageFont.truetype("arial.ttf", 42))
        reader = Reader()
        self.addCleanup(reader.close)
        row = reader.read(frame)[0]
        self.assertTrue(row["right"] > .42 and row["bottom"] > row["y"],row)
        self.assertEqual(row["text"], "Stay close to me")
        self.assertTrue(0.04 < row["x"] < .12 and .2 < row["y"] < .6, row)
        self.assertEqual(reader.read(Image.new("RGB", frame.size)), [])
