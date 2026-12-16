import json
import unittest
from translation import Translator


class Offline(unittest.TestCase):
    def test_exact(self):
        t = Translator({}, False)
        self.assertEqual(t.translate(" Continue "), "متابعة")
        self.assertEqual(t.translate("Unrecognized"), "")

    def test_context(self):
        calls = []
        def fake(request):
            calls.append(json.loads(request["messages"][1]["content"]))
            return "نص تجريبي"
        t = Translator({}, chat=fake)
        t.translate("First line")
        t.translate("Second line")
        t.translate("Second   line")
        t.translate("Menu item", False)
        self.assertEqual(len(calls), 3)
        self.assertEqual(calls[1]["previous"], ["First line"])
        self.assertEqual(calls[2]["previous"], [])

    def test_reject(self):
        self.assertEqual(Translator({}, chat=lambda _: "Noise").translate("Test"), "")

    def test_scene_and_speaker(self):
        calls = []
        def fake(request):
            calls.append(request)
            return "بالتأكيد"
        t = Translator({"Ellie":"إيلي"}, chat=fake)
        self.assertEqual(t.translate("ELLIE: I’m fine."), "إيلي: أنا بخير.")
        t.translate("Sure.")
        t.translate("Sure.")
        self.assertEqual(len(calls), 1)
        t.translate("Continue")
        t.translate("Sure.")
        self.assertEqual(len(calls), 2)
        t.reset_scene()
        self.assertFalse(t.previous)
        self.assertEqual(t.translate("ellie"), "إيلي")
