import unittest
from game_window import match_title, project
from pipeline import focus_region
from profiles import GAMES


class Window(unittest.TestCase):
    def test_titles(self):
        one,two = GAMES
        self.assertEqual(match_title("The Last of Us™ Part I"), one)
        self.assertEqual(match_title("The Last of Us Part II Remastered"), two)
        self.assertIsNone(match_title("The Last of Us Part I - Browser"))

    def test_subtitles(self):
        base = (.1,.5,.9,1)
        self.assertEqual(focus_region(base,[]),base)
        area = focus_region(base,[{"y":.7,"text":"Hello"}])
        self.assertTrue(.5 < area[1] < .85 < area[3] < 1)
        self.assertEqual(project((.25,0,.75,1),(0,.5,1,1)),(.25,.5,.75,1))
