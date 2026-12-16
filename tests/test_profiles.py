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
