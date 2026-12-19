from pathlib import Path
import sqlite3
import tempfile
import unittest
import zipfile
from live_log import Journal,collect
from scripts.triage import import_file,replay,parse


class Import(unittest.TestCase):
    def test_replay(self):
        with tempfile.TemporaryDirectory() as tmp, sqlite3.connect(":memory:") as db:
            log=Journal(Path(tmp),"Part II","Detailed",True)
            log.event("translation","translated",raw="أنا سعيد أن أنت هنا.",arabic="أنا سعيد أن أنت هنا.",
                      source="Glad you're here.",route="AI")
            log.finish()
            path=collect(log.path)
            self.assertEqual(import_file(db,path),1)
            import_file(db,path)
            result=list(replay(db))
            self.assertEqual(len(result),1)
            self.assertEqual(result[0]["after"],"أنا سعيد أنك هنا.")
            self.assertIn("grammar",result[0]["original_flags"])
            self.assertEqual(result[0]["flags"],[])

    def test_untrusted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"session.zip"
            for name in ("../escape","C:/private","a.exe","screenshots/fake.png","a\\b.json"):
                with zipfile.ZipFile(path,"w") as z:
                    z.writestr(name,b"invalid")
                with self.assertRaises(ValueError):
                    parse(path)
            with zipfile.ZipFile(path,"w") as z:
                z.writestr("session-summary.json",'{"text":false}')
            with self.assertRaises(ValueError):
                parse(path)
