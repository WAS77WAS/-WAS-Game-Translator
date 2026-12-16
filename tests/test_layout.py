import unittest
from pipeline import caption, display_blocks, same_screen


class Layout(unittest.TestCase):
    def test_hud(self):
        rows = [dict(x=.34,right=.66,y=.43,text="Are you there?"),
                dict(x=.92,right=.99,y=.88,text="Inventory"),
                dict(x=.47,right=.53,y=.95,text="121 FPS")]
        self.assertEqual(caption(rows),"Are you there?")
        self.assertEqual(caption(rows[1:]),"Inventory")
        self.assertEqual(caption(rows[2:]),"")

    def test_columns(self):
        rows = [dict(x=.1,y=.1,bottom=.14,text="I left the spare blankets"),
                dict(x=.7,y=.11,bottom=.14,text="Back"),
                dict(x=.1,y=.15,bottom=.19,text="beside the blue box."),
                dict(x=.7,y=.15,bottom=.19,text="Settings")]
        self.assertEqual([b["text"] for b in display_blocks(rows[::-1])],
                         ["I left the spare blankets beside the blue box.","Back","Settings"])

    def test_jitter(self):
        row = dict(x=.154,y=.2,text="Menu")
        self.assertTrue(same_screen([row],[dict(row,x=.156)]))
        self.assertFalse(same_screen([row],[dict(row,text="Notes")]))
        self.assertFalse(same_screen([row],[dict(row,y=.25)]))
