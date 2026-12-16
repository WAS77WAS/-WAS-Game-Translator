import ctypes
from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import QWidget


class Overlay(QWidget):
    def __init__(self, screen, size, opacity, y, color):
        super().__init__(None, Qt.FramelessWindowHint | Qt.Tool |
                         Qt.WindowStaysOnTopHint | Qt.WindowTransparentForInput |
                         Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setGeometry(screen.geometry())
        self.rows = []
        self.size, self.alpha, self.y, self.color = size, opacity, y, color
        self.show()
        # WDA_EXCLUDEFROMCAPTURE is available since Windows 10 2004.
        if not ctypes.windll.user32.SetWindowDisplayAffinity(
                ctypes.c_void_p(int(self.winId())), 0x11):
            self.close()
            raise RuntimeError("Windows overlay capture exclusion failed")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setLayoutDirection(Qt.RightToLeft)
        font = QFont("Segoe UI")
        font.setPixelSize(self.size)
        painter.setFont(font)
        painter.setPen(QColor(self.color))
        flags = Qt.AlignCenter | Qt.TextWordWrap
        for text, x, y in self.rows:
            w = int(self.width() * (.76 if x is None else .34))
            left = (self.width()-w)//2 if x is None else int(self.width()*x)
            left = min(left, self.width()-w-10)
            box = painter.boundingRect(QRect(0,0,w,self.height()), flags, text)
            top = int(self.height()*(self.y/100 if y is None else y))
            rect = QRect(left, max(8,min(top,self.height()-box.height()-12)),
                         w, box.height()+2)
            painter.fillRect(rect.adjusted(-8,-6,8,6),
                             QColor(0,0,0,round(self.alpha*2.55)))
            painter.drawText(rect, flags, text)
        painter.end()
