import threading
import unittest
from unittest.mock import patch
from PIL import Image
from pipeline import caption, run


class Pipeline(unittest.TestCase):
    def test_band(self):
        self.assertEqual(caption([{"text":"HUD","y":.1},
                                  {"text":"Hold on","y":.7},
                                  {"text":"please","y":.8}]), "Hold on please")

    @patch("pipeline.Reader")
    @patch("pipeline.Capture")
    def test_single(self, capture, reader):
        capture.return_value.grab.return_value = Image.new("RGB",(200,100))
        reader.return_value.read.return_value = [{"text":"Continue","y":.6}]
        output = []
        run(dict(screen=(), terms={}, region=(), cpu=True, model=False,
                 width=640, full=False, once=True), threading.Event(),
            lambda rows, status: output.extend(rows))
        self.assertEqual(output, [("متابعة",None,None)])
        reader.return_value.close.assert_called_once()
