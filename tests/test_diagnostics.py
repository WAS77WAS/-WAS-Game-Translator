import json
from pathlib import Path
import tempfile
import time
import unittest
from diagnostics import Metrics, export
from profiles import PROFILES
from translation import Translator


class LongRun(unittest.TestCase):
    def test_bounded(self):
        for name, game in PROFILES.items():
            data = Metrics(name,dict(screen=(0,0,3840,2160),full=False,hz=4,cpu=False,
                                     model=False,source="sensitive"))
            engine = Translator(game["dictionary"],True,chat=lambda _: "نص خاص",
                                hints=game["context"])
            for i in range(2500):
                engine.translate(f"sensitive {chr(97+i%26)} {chr(97+(i//26)%26)}")
                data.observe("capture",time.monotonic())
            report = data.finish()
            self.assertEqual(len(engine.cache),512)
            self.assertEqual(len(engine.previous),3)
            self.assertEqual(report["metrics"]["capture_ms"]["samples"],1800)
            with tempfile.TemporaryDirectory() as folder:
                file = Path(folder)/"summary.json"
                export(report,file,100,94)
                saved = json.loads(file.read_text())
                self.assertEqual(saved["game_fps"]["change_percent"],-6)
                self.assertNotIn("sensitive",str(saved))
                self.assertNotIn("نص خاص",str(saved))
                export(report,file,0,0)
                self.assertIsNone(json.loads(file.read_text())["game_fps"])

    def test_sampler(self):
        m = Metrics("fixture",dict(screen=(0,0,1920,1080),full=False,hz=2,cpu=True,model=False))
        m.thread.start()
        m.stop.wait(.2)
        m.finish()
        self.assertFalse(m.thread.is_alive())
