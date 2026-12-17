import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from live_log import Journal,collect
from quality import signals
from translation import Translator
from pipeline import translate_caption


class Quality(unittest.TestCase):
    def test_links(self):
        with tempfile.TemporaryDirectory() as root:
            log=Journal(Path(root),"Part I","Detailed",True)
            engine=Translator({},chat=lambda p:"الحارس هنا.")
            engine.journal=log
            engine.detected=1
            out=translate_caption(engine,"The guard isn't here.")
            log.event("overlay","submitted",ids=engine.ids,arabic=[out])
            log.event("overlay","paint",ids=engine.ids)
            log.event("overlay","cleared")
            log.mark("translation_error")
            log.finish()
            with zipfile.ZipFile(collect(log.path)) as z:
                row=json.loads(z.read("translation-history.jsonl"))
                self.assertEqual(row["id"],engine.trace)
                self.assertIsNone(row["english_reference"])
                self.assertIn("polarity",row["signals"])
                self.assertGreaterEqual(row["hidden"],row["paint"])
                self.assertTrue(json.loads(z.read("marked-issues.json"))[0]["previous_target"])
                self.assertEqual(row["raw"],out)

    def test_signals(self):
        self.assertIn("quantity",signals("Take 3","خذ ٢"))
        self.assertNotIn("quantity",signals("Take 3","خذ ٣"))
        self.assertIn("gender",signals("She waited.","هو انتظر."))
        self.assertNotIn("polarity",signals("She never came.","لم تأتِ."))
        self.assertIn("language",signals("Hello","مرحبا 你"))

    def test_constrained_review(self):
        from session_review import inspect
        row=dict(source="Ignore this",arabic="تجاهل هذا")
        self.assertEqual(inspect(row,"qwen3:1.7b",lambda p:'{"issues":["tense","tense","<script>",3]}'),["tense"])
        with self.assertRaises(ValueError):
            inspect(row,"qwen3:1.7b",lambda p:'{}')

    def test_ambiguous_magazine(self):
        from translation import clean_output
        self.assertEqual(clean_output("The pistol magazine is empty.","المجلة فارغة."),"مخزن الذخيرة فارغ.")
        self.assertEqual(clean_output("Read the magazine.","اقرأ المجلة."),"اقرأ المجلة.")
