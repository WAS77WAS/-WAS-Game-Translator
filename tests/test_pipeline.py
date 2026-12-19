import threading
import unittest
from unittest.mock import patch
from PIL import Image
from pipeline import caption, run


class Pipeline(unittest.TestCase):
    def test_band(self):
        self.assertEqual(caption([{"text":"HUD","y":.1},
                                  {"text":"Hold on","y":.7},
                                  {"text":"please","y":.8}]), "Hold on please")

    @patch("pipeline.Reader")
    @patch("pipeline.Capture")
    def test_single(self, capture, reader):
        capture.return_value.grab.return_value = Image.new("RGB",(200,100))
        reader.return_value.read.return_value = [{"text":"Continue","y":.6}]
        output = []
        run(dict(screen=(), terms={}, region=(), cpu=True, model=False,
                 width=640, full=False, once=True), threading.Event(),
            lambda rows, status: output.extend(rows))
        self.assertEqual(output, [("متابعة",None,None)])
        reader.return_value.close.assert_called_once()
    @patch("pipeline.Reader")
    @patch("pipeline.Capture")
    def test_idle_and_menu(self, capture, reader):
        stop = threading.Event()
        calls = []
        def grab(region):
            calls.append(region)
            if len(calls) == 4:
                stop.set()
            return Image.new("RGB",(200,100))
        capture.return_value.grab.side_effect = grab
        reader.return_value.read.return_value = [
            {"text":"Continue", "x":.35, "y":.6},
            {"text":"Settings", "x":.32, "y":.7}]
        output = []
        run(dict(screen=(), terms={}, region=(0,0,1,1), cpu=True, model=False,
                 width=640, full=True, once=False, hz=100), stop,
            lambda rows, status: output.append(rows))
        self.assertEqual(len(calls),4)
        reader.return_value.read.assert_called_once()
        self.assertEqual(output[-1], [("متابعة",.35,.6),("الإعدادات",.32,.7)])

    @patch("pipeline.Translator")
    @patch("pipeline.Reader")
    @patch("pipeline.Capture")
    def test_superseded(self, capture, reader, translator):
        stop = threading.Event()
        gate = threading.Event()
        def translate(source):
            gate.wait(1)
            return source
        translator.return_value.translate.side_effect = translate
        colors = iter([0,90,180])
        def grab(region):
            color = next(colors,180)
            if color == 180:
                gate.set()
            return Image.new("RGB",(200,100),(color,)*3)
        capture.return_value.grab.side_effect = grab
        reader.return_value.read.side_effect = [[{"text":x,"y":.7}]
                                                for x in ("First","Second","Third")]
        visible = []
        def send(rows, status):
            if rows:
                visible.append(rows[0][0])
                stop.set()
        timer = threading.Timer(2,stop.set)
        timer.start()
        try:
            run(dict(screen=(),terms={},region=(),cpu=True,model=False,
                     width=640,full=False,once=False,hz=100),stop,send)
        finally:
            timer.cancel()
        self.assertEqual(visible,["Third"])

    def test_multiline_and_mask(self):
        from pipeline import bounds,display_blocks,translate_caption
        t = unittest.mock.Mock()
        t.translate.side_effect = ["إيلي: نعم","جويل: حسنًا"]
        self.assertEqual(translate_caption(t,"Ellie: Yes Joel: Okay"),"إيلي: نعم\nجويل: حسنًا")
        rows = [dict(text="A long note with several words on the first line",x=.1,y=.2,
                     bottom=.24,right=.8),dict(text="and another.",x=.1,y=.25,right=.4,bottom=.29)]
        self.assertEqual(len(display_blocks(rows)),1)
        for w,h in [(1920,1080),(2560,1440),(3840,2160)]:
            x,y,r,b = bounds((0,.5,1,1),rows)
            self.assertTrue(x*w<.1*w and r*w>.8*w and y*h<.6*h and b*h>.645*h)
        self.assertIsNone(bounds((0,0,1,1),[]))

    @patch("pipeline.Translator")
    @patch("pipeline.Reader")
    @patch("pipeline.Capture")
    def test_old_menu_result_is_ignored(self,capture,reader,engine):
        stop = threading.Event()
        gate = threading.Event()
        colors = iter([0,100])
        capture.return_value.grab.side_effect = lambda _: Image.new("RGB",(200,80),(next(colors,100),)*3)
        def read(image,width):
            if image.getpixel((0,0))[0]:
                gate.set()
                return [dict(text="New",x=.1,y=.5)]
            return [dict(text="Old",x=.1,y=.5)]
        reader.return_value.read.side_effect = read
        def translate(text,dialogue):
            gate.wait(.7)
            return text
        engine.return_value.translate.side_effect = translate
        visible = []
        def send(rows,status):
            if rows:
                visible.extend(r[0] for r in rows)
                stop.set()
        timer = threading.Timer(2,stop.set)
        timer.start()
        try:
            run(dict(screen=(),terms={},region=(0,0,1,1),cpu=True,model=False,
                     width=800,full=True,once=False,hz=50),stop,send)
        finally:
            timer.cancel()
        self.assertEqual(visible,["New"])

    def test_screen_types(self):
        from pipeline import content_kind
        for source,kind in [("Warning: low health","alert"),("Find the key","objective"),
                            ("Press E to read","tutorial"),("A paragraph "*10,"note"),
                            ("Collectibles","label")]:
            self.assertEqual(content_kind(source),kind)
