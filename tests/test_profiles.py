import unittest
from profiles import GAMES, Settings


class Isolation(unittest.TestCase):
    def test_separate(self):
        db = Settings(":memory:")
        self.addCleanup(db.db.close)
        a,b = GAMES
        first = db.load(a)
        first.update(size=55,region=[.1,.2,.9,.6])
        db.save(a,first)
        self.assertEqual(db.load(a), first)
        self.assertIsNone(db.load(b)["region"])
        self.assertIn("Abby", db.load(b)["terms"])
        self.assertNotIn("Abby", db.load(a)["terms"])

    def test_dictionary_and_history(self):
        from profiles import parse_terms
        self.assertEqual(parse_terms("Door = باب"),{"Door":"باب"})
        with self.assertRaises(ValueError):
            parse_terms("Door = باب\ndoor = بوابة")
        db = Settings(":memory:")
        self.addCleanup(db.db.close)
        for n in range(110):
            db.record("a",str(n))
        self.assertEqual(len(db.history("a")),100)
        self.assertEqual(db.history("a")[0],"109")
        self.assertFalse(db.history("b"))
        db.clear("a")
        self.assertFalse(db.history("a"))

    def test_profile_data_and_upgrade(self):
        from profiles import PROFILES
        self.assertEqual(len(PROFILES),2)
        one,two = PROFILES
        self.assertNotIn("Abby",PROFILES[one]["context"]["female"])
        self.assertNotIn("Tess",PROFILES[two]["dictionary"])
        db = Settings(":memory:")
        self.addCleanup(db.db.close)
        settings = db.load(one)
        settings["terms"]["Joel"] = "جول"
        del settings["terms"]["Bill"]
        db.save(one,settings)
        self.assertEqual(db.load(one)["terms"],settings["terms"])
        self.assertEqual(db.load(two)["terms"]["Joel"],"جويل")
