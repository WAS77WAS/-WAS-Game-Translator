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

    def test_detached_subjects_in_emotional_clauses(self):
        for source, raw, expected in [
            ("I am glad you are here.", "أنا سعيد أن أنت هنا.", "أنا سعيد أنك هنا."),
            ("I'm scared she won't return.", "أنا خائفة أن هي لن تعود.", "أنا خائفة أنها لن تعود."),
            ("Sorry we left.", "آسف لأن نحن غادرنا.", "آسف لأننا غادرنا."),
            ("Glad you made it.", "سعيدة بأن أنتِ وصلتِ.", "سعيدة بأنكِ وصلتِ."),
            ("I regret that I lied.", "نادم أن أنا كذبت.", "نادم أنني كذبت."),
        ]:
            self.assertEqual(clean_output(source, raw), expected)
            self.assertEqual(clean_output(source, expected), expected)
        for text in ("أنا سعيد أن أنتظر.", "خائف أن أنتمِي إليهم.", "قال «أنت هنا».",
                     "سعيد أن أنت؟", "أنا سعيد أن\nأنت هنا.", "أنت هنا."):
            self.assertEqual(clean_output("A longer unrelated sentence.", text), text)
