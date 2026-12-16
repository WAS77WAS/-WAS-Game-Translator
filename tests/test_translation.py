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
