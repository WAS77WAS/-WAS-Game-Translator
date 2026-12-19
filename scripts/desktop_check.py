"""Opt-in desktop check. Show a temporary test card. Never save pixels."""
import ctypes as ct
import threading
import time
from capture import monitors
from pipeline import run

screen = monitors()[0]
user = ct.windll.user32
user.CreateWindowExW.restype = ct.c_void_p
handle = ct.c_void_p(user.CreateWindowExW(8, "STATIC", "Continue",
    0x90000201, 80,80,680,160,None,None,None,None))
if not handle:
    raise ct.WinError()
gdi = ct.windll.gdi32
gdi.CreateFontW.restype = ct.c_void_p
font = ct.c_void_p(gdi.CreateFontW(52,0,0,0,400,0,0,0,1,0,0,0,0,"Arial"))
try:
    user.SendMessageW(handle, 0x30, font, 1)
    user.UpdateWindow(handle)
    time.sleep(.4)
    w,h = screen[2:]
    config = dict(screen=screen, region=(80/w,80/h,760/w,240/h), terms={},
                  model=False, cpu=True, full=False, once=True, width=1100)
    output = []
    run(config, threading.Event(), lambda rows,status: output.extend(rows))
    assert output == [("متابعة",None,None)], "Test card mismatch"
    print("PASS desktop -> English OCR -> Arabic dictionary")
finally:
    user.DestroyWindow(handle)
    gdi.DeleteObject(font)
