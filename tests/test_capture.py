import unittest
from capture import crop


class Bounds(unittest.TestCase):
    def test_resolutions(self):
        for w, h in [(1920,1080), (2560,1440), (3840,2160)]:
            self.assertEqual(crop((-w,0,0,h), (0,.5,1,1)), (-w,h//2,0,h))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            crop((0,0,100,100), (0,0,1.1,1))
