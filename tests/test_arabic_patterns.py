import unittest
from profiles import PROFILES
from translation import Translator


class NaturalLanguage(unittest.TestCase):
    def test_titles(self):
        for profile in PROFILES.values():
            t = Translator(profile["dictionary"],False,hints=profile["context"])
            self.assertEqual(t.translate("Ellie, please stay with me."),"إيلي، أرجوك، ابقي معي.")
            self.assertEqual(t.translate("Joel, come back!"),"جويل، عُد!")
            self.assertEqual(t.translate("I was terrified, Joel."),"شعرت برعب شديد يا جويل.")
            self.assertEqual(t.translate("The key is under the stairs."),"المفتاح تحت الدرج.")
            self.assertEqual(t.translate("The letter is next to the desk."),"الرسالة بجوار المكتب.")
            self.assertIn("[E]",t.translate("Press [E] to read",False))
            self.assertFalse(t.translate("The key is not under the stairs."))
            self.assertFalse(t.translate("Hold E to read or close",False))
