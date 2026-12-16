import unittest
from unittest.mock import patch
from translation import Translator,clean_output


class Emotion(unittest.TestCase):
    def test_polarity(self):
        t = Translator({},False)
        for s,a in [("I wish we hadn't waited.","ليتنا لم ننتظر."),
                    ("I wish I'd kept quiet.","ليتني لزمت الصمت."),
                    ("We couldn't save her.","لم نستطع أن ننقذها."),
                    ("I didn't hear them.","لم أسمعهم."),
                    ("I was scared for you.","كنت أخاف عليك."),
                    ("I was scared of you.","كنت أخاف منك."),
                    ("Sure, because it worked great before.","أجل، وكأنّ الأمر نجح في المرة الماضية!")]:
            self.assertEqual(t.translate(s),a)
        self.assertFalse(t.translate("We couldn't save her money."))

    def test_languages(self):
        for text in ["لا go","لا Ω","هل ok؟","سلمى さ","حسنا Ж","عربي 한국"]:
            self.assertFalse(clean_output("go ok",text))
        self.assertEqual(clean_output("Press F2","اضغط F2"),"اضغط F2")

    def test_context_timeout_before_duplicate(self):
        t = Translator({},False)
        with patch("translation.time.monotonic",side_effect=[1,2,40]):
            t.translate("The window is closed.")
            self.assertEqual(t.translate("Can you open it?"),"هل يمكنك فتحها؟")
            self.assertFalse(t.translate("Can you open it?"))
