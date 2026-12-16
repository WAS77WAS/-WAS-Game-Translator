"""Check native desktop flags without capturing, injecting or sending input."""
import ctypes as ct
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from overlay import Overlay

app = QApplication([])
view = Overlay(app.primaryScreen(), 32, 65, 80, "#ffffff")
try:
    view.rows = [("متابعة",None,None)]
    view.update()
    app.processEvents()
    hwnd = ct.c_void_p(int(view.winId()))
    user = ct.windll.user32
    assert user.IsWindowVisible(hwnd)
    affinity = ct.c_uint()
    assert user.GetWindowDisplayAffinity(hwnd,ct.byref(affinity))
    assert affinity.value == 0x11
    style = user.GetWindowLongW(hwnd,-20)
    assert style & 0x20, "missing WS_EX_TRANSPARENT"
    assert style & 0x80000, "missing WS_EX_LAYERED"
    assert view.windowFlags() & Qt.WindowDoesNotAcceptFocus
    assert view.windowFlags() & Qt.WindowStaysOnTopHint
    view.hide()
    app.processEvents()
    assert not user.IsWindowVisible(hwnd)
finally:
    view.close()
