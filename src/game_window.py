"""Recognize visible PC game windows by title, never process memory."""
import ctypes as ct
from ctypes import wintypes
import re
from profiles import GAMES


def match_title(title):
    clean = " ".join(title.replace("™","").replace("®","").split())
    found = re.fullmatch(r"The Last of Us Part (I|II|1|2)(?: Remastered)?(?: v?[0-9.]+)?",
                         clean, re.I)
    if found:
        return list(GAMES)[int(found.group(1).upper() in ("II","2"))]
    return None


def detect(screens):
    user = ct.windll.user32
    user.SetThreadDpiAwarenessContext(ct.c_void_p(-4))
    result = []
    callback = ct.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)

    @callback
    def inspect(hwnd, data):
        if not user.IsWindowVisible(ct.c_void_p(hwnd)) or user.IsIconic(ct.c_void_p(hwnd)):
            return True
        title = ct.create_unicode_buffer(260)
        user.GetWindowTextW(ct.c_void_p(hwnd), title, 260)
        game = match_title(title.value)
        if not game:
            return True
        rect,origin = wintypes.RECT(),wintypes.POINT()
        if not user.GetClientRect(ct.c_void_p(hwnd),ct.byref(rect)):
            return True
        if not user.ClientToScreen(ct.c_void_p(hwnd),ct.byref(origin)):
            return True
        x,y,w,h = origin.x,origin.y,rect.right,rect.bottom
        for index,(l,t,r,b) in enumerate(screens):
            if w>=480 and h>=270 and l<=x and t<=y and x+w<=r and y+h<=b:
                result.append((game,index,((x-l)/(r-l),(y-t)/(b-t),
                                           (x+w-l)/(r-l),(y+h-t)/(b-t))))
                return False
        return True

    user.EnumWindows(inspect,0)
    return result[0] if result else None


def project(bounds, area):
    x,y,r,b = bounds
    a,c,d,e = area
    return (x+(r-x)*a, y+(b-y)*c, x+(r-x)*d, y+(b-y)*e)
