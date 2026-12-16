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


class Capture:
    def __init__(self, screen, accelerated=True):
        self.screen = screen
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
                    return Image.fromarray(data)
            except Exception:
                self.camera = None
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
    print(screen, image.size, "DXcam" if camera.camera else "Pillow",
          round((time.perf_counter()-start)*100, 2), "ms/grab")
    camera.close()
