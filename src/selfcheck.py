"""Exercise bundled OCR and Qt rendering without desktop capture."""
from types import SimpleNamespace
from PIL import Image, ImageDraw, ImageFont
from PySide6.QtGui import QImage, QPainter
from overlay import Overlay
from recognition import Reader
from translation import Translator


def verify():
    card = Image.new("RGB", (680,160), "black")
    ImageDraw.Draw(card).text((40,30), "Continue", font=ImageFont.truetype("arial.ttf",48))
    reader = Reader()
    try:
        result = Translator({}, False).translate(reader.read(card)[0]["text"])
        assert result == "متابعة"
    finally:
        reader.close()
    frame = QImage(960,540,QImage.Format_ARGB32)
    frame.fill(0)
    settings = SimpleNamespace(font_size=40, alpha=70, y=75, color="#ffffff",
                               width=frame.width, height=frame.height,
                               rows=[(result,None,None),("الإعدادات",.1,.1)])
    painter = QPainter(frame)
    try:
        Overlay.draw_rows(settings,painter)
    finally:
        painter.end()
    for top in (54,405):
        assert any(frame.pixelColor(x,y).red()>200
                   for y in range(top,top+70,2) for x in range(0,960,2))
    assert frame.pixelColor(0,0).alpha()==0
