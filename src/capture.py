"""Physical desktop pixels. Only return in-memory crops."""
import ctypes as ct
from ctypes import wintypes
from PIL import ImageGrab, Image


def monitors():
    user = ct.windll.user32
    user.SetThreadDpiAwarenessContext(ct.c_void_p(-4))
    items = []
    callback = ct.WINFUNCTYPE(ct.c_bool, wintypes.HANDLE, wintypes.HDC,
                              ct.POINTER(wintypes.RECT), wintypes.LPARAM)

    @callback
    def collect(handle, dc, rect, data):
        r = rect.contents
        items.append((r.left, r.top, r.right, r.bottom))
        return True

    if not user.EnumDisplayMonitors(None, None, collect, 0):
        raise ct.WinError()
    return sorted(items, key=lambda r: r[:2] != (0, 0))


def crop(screen, fraction):
    x, y, right, bottom = screen
    a, b, c, d = fraction
    if not (0 <= a < c <= 1 and 0 <= b < d <= 1):
        raise ValueError("Invalid capture bounds")
    return (x + round(a*(right-x)), y + round(b*(bottom-y)),
            x + round(c*(right-x)), y + round(d*(bottom-y)))


def region_pixels(rect):
    """Copy only the requested rectangle, without layered windows."""
    x,y,r,b = rect
    w,h = r-x,b-y
    user, gdi = ct.windll.user32, ct.windll.gdi32
    user.GetDC.restype = ct.c_void_p
    for fn in (gdi.CreateCompatibleDC, gdi.CreateDIBSection, gdi.SelectObject):
        fn.restype = ct.c_void_p
    desktop = ct.c_void_p(user.GetDC(None))
    dc = ct.c_void_p(gdi.CreateCompatibleDC(desktop))
    bits = ct.c_void_p()
    # BITMAPINFOHEADER, 32-bit top-down uncompressed BGRA.
    header = (ct.c_int32*10)(40,w,-h,(32<<16)|1)
    bitmap = ct.c_void_p(gdi.CreateDIBSection(desktop,ct.byref(header),0,
                                             ct.byref(bits),None,0))
    old = None
    try:
        if not (desktop and dc and bitmap and bits):
            raise ct.WinError()
        old = ct.c_void_p(gdi.SelectObject(dc,bitmap))
        if not old or not gdi.BitBlt(dc,0,0,w,h,desktop,x,y,0x00CC0020):
            raise ct.WinError()
        gdi.GdiFlush()
        return Image.frombytes("RGB",(w,h),ct.string_at(bits,w*h*4),"raw","BGRX")
    finally:
        if old:
            gdi.SelectObject(dc,old)
        if bitmap:
            gdi.DeleteObject(bitmap)
        if dc:
            gdi.DeleteDC(dc)
        if desktop:
            user.ReleaseDC(None,desktop)


class Capture:
    def __init__(self, screen, accelerated=True):
        self.screen = screen
        self.backend = "initializing"
        self.last = None
        self.camera = None
        # Do not guess the mapping of DXGI outputs on multi-monitor setups.
        if accelerated and len(monitors()) == 1:
            try:
                import dxcam
                self.camera = dxcam.create(output_color="RGB")
            except Exception:
                self.camera = None

    def grab(self, fraction):
        rect = crop(self.screen, fraction)
        if self.camera is not None:
            try:
                data = self.camera.grab(region=rect)
                if data is not None:
                    self.backend = "DXcam"
                    self.last = (rect, Image.fromarray(data))
                if self.last and self.last[0] == rect:
                    return self.last[1]
            except Exception:
                self.camera = None
        try:
            self.backend = "GDI"
            return region_pixels(rect)
        except OSError:
            self.backend = "Pillow"
            return ImageGrab.grab(rect, all_screens=True)

    def close(self):
        if self.camera and self.camera.is_capturing:
            self.camera.stop()


if __name__ == "__main__":
    import time
    screen = monitors()[0]
    camera = Capture(screen)
    region = (0.12, 0.66, 0.88, 0.96)
    start = time.perf_counter()
    for _ in range(10):
        image = camera.grab(region)
    print(screen, image.size, camera.backend,
          round((time.perf_counter()-start)*100, 2), "ms/grab")
    camera.close()
