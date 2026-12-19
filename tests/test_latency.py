import json
import threading
import unittest
from unittest.mock import patch
from PIL import Image
from pipeline import run, immediate
from translation import Translator


class Latency(unittest.TestCase):
    def test_discarded_turn_is_not_context(self):
        engine = Translator({},True,chat=lambda p:"قديم")
        engine.translate("Continue")
        discarded = engine.fork()
        discarded.translate("Old sentence")
        quick, text = immediate(engine,"Settings",False)
        self.assertNotIn("Old sentence",quick.previous)
        self.assertEqual(text,"الإعدادات")
        self.assertTrue(quick.model)
        self.assertIsNone(immediate(engine,"Unknown",False))

    @patch("pipeline.Reader")
    @patch("pipeline.Capture")
    def test_ready_phrase_overtakes_pending_model(self,camera,reader):
        gate,started,stop = threading.Event(),threading.Event(),threading.Event()
        def slow(payload):
            started.set()
            gate.wait(2)
            return "قديم"
        engine = Translator({},True,chat=slow)
        def grab(area):
            level = 255 if started.is_set() else 0
            return Image.new("RGB",(160,80),(level,)*3)
        camera.return_value.grab.side_effect = grab
        reader.return_value.read.side_effect = lambda image,width:[
            {"text":"Continue" if image.getpixel((0,0))[0] else "Long reply","y":.6}]
        results = []
        def emit(rows,status):
            if rows:
                results.append(rows[0][0])
                stop.set()
        timer = threading.Timer(1,stop.set)
        timer.start()
        try:
            with patch("pipeline.Translator",return_value=engine):
                run(dict(screen=(),terms={},region=(),cpu=True,model=True,width=500,
                         full=False,once=False,hz=20),stop,emit)
            self.assertEqual(results,["متابعة"])
        finally:
            gate.set()
            timer.cancel()
