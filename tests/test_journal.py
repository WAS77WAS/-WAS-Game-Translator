import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from live_log import Journal,collect,sessions


class Logs(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_privacy(self):
        log = Journal(self.root,"Part I","Developer",False,True)
        log.event("ocr","read",text="private",lines=["private"])
        log.mark("general")
        log.finish()
        with zipfile.ZipFile(collect(log.path)) as z:
            self.assertEqual(len(z.namelist()),18)
            self.assertNotIn(b"private",b"".join(z.read(n) for n in z.namelist()))
            self.assertIsNone(z.testzip())

    def test_marker(self):
        log = Journal(self.root,"Part II","Detailed",True)
        log.event("translation","ready",text="test@example.org",arabic="مرحبا",route="Cache")
        log.mark("translation_error")
        log.event("overlay","shown")
        log.finish()
        with zipfile.ZipFile(collect(log.path)) as z:
            issue = json.loads(z.read("marked-issues.json"))[0]
            self.assertEqual(issue["snapshot"]["translation"]["text"],"[redacted]")
            self.assertEqual(issue["after"][0]["event"],"shown")

    def test_process_loss(self):
        subprocess.run([sys.executable,"-c",'''
import time,sys,os
from live_log import Journal
from pathlib import Path
j=Journal(Path(sys.argv[1]),"Part I")
j.mark("general")
for _ in range(100):
    if (j.path/"events.jsonl").exists() and "general" in (j.path/"events.jsonl").read_text():
        os._exit(19)
    time.sleep(.02)
''',str(self.root)],check=False)
        with zipfile.ZipFile(collect(sessions(self.root)[0])) as z:
            self.assertIn(b"incomplete_session",z.read("errors.log"))
            self.assertIn(b"general",z.read("marked-issues.json"))

    def test_rotation(self):
        log = Journal(self.root,"Part I")
        log.LIMIT = 1024
        for i in range(80):
            log.event("ocr","read",index=i)
        log.finish()
        self.assertEqual(len(list(log.path.glob("*.jsonl"))),2)

    def test_photo_and_fps(self):
        from PIL import Image
        log = Journal(self.root,"Part II","Developer",True,True)
        log.picture = Image.new("RGB",(40,10))
        log.mark("general")
        log.finish()
        with zipfile.ZipFile(collect(log.path,dict(source="manual",before=100,during=75))) as z:
            self.assertEqual(len([n for n in z.namelist() if n.startswith("screenshots/")]),1)
            self.assertIn(b"manual_fps_drop",z.read("errors.log"))
