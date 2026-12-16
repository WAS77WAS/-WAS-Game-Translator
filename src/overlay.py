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
        self.font_size, self.alpha, self.y, self.color = size, opacity, y, color
        self.show()
        # WDA_EXCLUDEFROMCAPTURE is available since Windows 10 2004.
        if not ctypes.windll.user32.SetWindowDisplayAffinity(
                ctypes.c_void_p(int(self.winId())), 0x11):
            self.close()
            raise RuntimeError("Windows overlay capture exclusion failed")

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            self.draw_rows(painter)
        finally:
            painter.end()

    def draw_rows(self, painter):
        painter.setLayoutDirection(Qt.RightToLeft)
        font = QFont("Segoe UI")
        font.setPixelSize(self.font_size)
        painter.setFont(font)
        painter.setPen(QColor(self.color))
        flags = Qt.AlignCenter.value | Qt.TextWordWrap.value
        occupied = []
        for text, x, y in self.rows:
            w = int(self.width() * (.76 if x is None else .34))
            left = (self.width()-w)//2 if x is None else int(self.width()*x)
            left = min(left, self.width()-w-10)
            box = painter.boundingRect(QRect(0,0,w,self.height()), flags, text)
            top = int(self.height()*(self.y/100 if y is None else y))
            rect = QRect(left, max(8,min(top,self.height()-box.height()-12)),
                         w, box.height()+2)
            for other in occupied:
                if other.intersects(rect):
                    rect.moveTop(other.bottom()+15)
            if rect.bottom() >= self.height()-5:
                continue
            occupied.append(rect.adjusted(-8,-6,8,6))
            painter.fillRect(rect.adjusted(-8,-6,8,6),
                             QColor(0,0,0,round(self.alpha*2.55)))
            painter.drawText(rect, flags, text)
