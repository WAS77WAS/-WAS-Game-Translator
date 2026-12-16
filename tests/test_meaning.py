import unittest
from translation import Translator, clean_output
from profiles import PROFILES


class Meaning(unittest.TestCase):
    def test_scene(self):
        t = Translator({},False)
        for noun,answer in [("letter","أخفيتها خلف الباب."),("flashlight","أخفيته خلف الباب.")]:
            t.dialogue.remember("Where is the "+noun+"?","أين؟")
            t.last = None
            self.assertEqual(t.translate("I hid it behind the door."),answer)
            self.assertFalse(t.translate("I hid it behind the door.",False))
            t.reset_scene()
            self.assertFalse(t.translate("I hid it behind the door."))

    def test_emotion(self):
        for p in PROFILES.values():
            t = Translator(p["dictionary"],False,hints=p["context"])
            self.assertEqual(t.translate("Ellie: I wasn't worried about them."),"إيلي: لم أكن قلقة عليهم.")
            self.assertEqual(t.translate("I thought we'd lost her!"),"ظننت أننا فقدناها!")
            self.assertEqual(t.translate("I'm not leaving without him."),"لن أغادر من دونه.")
            self.assertFalse(t.translate("I'm not leaving without him unless you insist."))

    def test_mixed_output(self):
        self.assertFalse(clean_output("Go back","ارجع назад"))
        self.assertFalse(clean_output("More","أكثر من than"))
        self.assertEqual(clean_output("Press TAB","اضغط TAB"),"اضغط TAB")

    def test_named_listener(self):
        t = Translator({"Joel":"جويل","Ellie":"إيلي"},False)
        self.assertEqual(t.translate("Joel, I was so worried about her!"),"جويل، ساورني قلق شديد عليها!")
        self.assertEqual(t.translate("Ellie, I wasn't worried about you."),"إيلي، لم يساورني القلق عليك.")
        self.assertFalse(t.translate("Joel, I was worried about her until yesterday."))
