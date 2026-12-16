import ctypes as ct
from ctypes import wintypes
from PySide6.QtCore import Qt, QRect, Signal, QTimer, QAbstractNativeEventFilter
from PySide6.QtWidgets import QWidget, QRubberBand


class Picker(QWidget):
    picked = Signal(object)

    def __init__(self, screen):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setGeometry(screen.geometry())
        self.setWindowOpacity(.4)
        self.setStyleSheet("background:#163752")
        self.setCursor(Qt.CrossCursor)
        self.band = QRubberBand(QRubberBand.Rectangle, self)

    def mousePressEvent(self, event):
        self.start = event.position().toPoint()
        self.band.setGeometry(QRect(self.start, self.start))
        self.band.show()

    def mouseMoveEvent(self, event):
        if self.band.isVisible():
            self.band.setGeometry(QRect(self.start, event.position().toPoint()).normalized())

    def mouseReleaseEvent(self, event):
        r = self.band.geometry().intersected(self.rect())
        self.close()
        if min(r.width(),r.height()) >= 24:
            self.picked.emit([r.x()/self.width(), r.y()/self.height(),
                              (r.right()+1)/self.width(), (r.bottom()+1)/self.height()])

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()


class Keys(QAbstractNativeEventFilter):
    def __init__(self, owner, actions, numbers):
        super().__init__()
        from PySide6.QtWidgets import QApplication
        self.app = QApplication.instance()
        self.user = ct.windll.user32
        self.actions = {}
        self.failed = []
        for number, action in zip(numbers,actions):
            if self.user.RegisterHotKey(None, number, 0x4000, 0x6f+number):
                self.actions[number] = action
            else:
                self.failed.append("F"+str(number))
        self.app.installNativeEventFilter(self)

    def nativeEventFilter(self, kind, ptr):
        msg = wintypes.MSG.from_address(int(ptr))
        if msg.message == 0x312 and msg.wParam in self.actions:
            if not self.app.activeModalWidget():
                QTimer.singleShot(0, self.actions[msg.wParam])
            return True, 0
        return False, 0

    def close(self):
        self.app.removeNativeEventFilter(self)
        for key in self.actions:
            self.user.UnregisterHotKey(None, key)
