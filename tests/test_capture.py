import unittest
from capture import crop


class Bounds(unittest.TestCase):
    def test_resolutions(self):
        for w, h in [(1920,1080), (2560,1440), (3840,2160)]:
            self.assertEqual(crop((-w,0,0,h), (0,.5,1,1)), (-w,h//2,0,h))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            crop((0,0,100,100), (0,0,1.1,1))

    def test_static_dxcam(self):
        from capture import Capture
        from unittest.mock import Mock
        engine = Capture((0,0,100,100), accelerated=False)
        engine.camera = Mock()
        engine.camera.grab.return_value = None
        marker = object()
        engine.last = (engine.screen,marker)
        self.assertIs(engine.grab((0,0,1,1)),marker)
