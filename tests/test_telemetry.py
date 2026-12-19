import unittest
from unittest.mock import Mock,patch
from telemetry import guarded_grab
from translation import Translator


class Trace(unittest.TestCase):
    def test_route(self):
        t = Translator({},chat=lambda p:"العربية")
        t.journal = Mock()
        for source,route in [("Continue","Dictionary"),("Continue","Cache"),("First unknown","AI")]:
            t.translate(source)
            self.assertEqual(t.journal.event.call_args.kwargs["route"],route)
        self.assertEqual(t.journal.event.call_args.kwargs["context"],[("Continue","متابعة")])

    @patch("telemetry.foreground_matches",return_value=False)
    def test_guard(self,match):
        cam = Mock()
        cfg = {"guard":([],("game",0,(0,0,.8,1)))}
        with self.assertRaises(ValueError):
            guarded_grab(cfg,cam,(0,0,1,1),None)
        with self.assertRaises(RuntimeError):
            guarded_grab(cfg,cam,(0,0,.8,1),None)
        cam.grab.assert_not_called()

    def test_ocr_spacing(self):
        from pipeline import caption
        self.assertEqual(caption([dict(text="Joel : I ’ m here.",y=.6)]),"Joel: I'm here.")

    def test_negation_spacing(self):
        from pipeline import caption
        self.assertEqual(caption([dict(text="They ’ re sure we didn ’ t.",y=.6)]),"They're sure we didn't.")
