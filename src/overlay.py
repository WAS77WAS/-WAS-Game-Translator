import ctypes
from PySide6.QtCore import Qt, QRect, QTimer
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import QWidget


class Overlay(QWidget):
    def __init__(self, screen, size, opacity, y, color, mask=False):
        super().__init__(None, Qt.FramelessWindowHint | Qt.Tool |
                         Qt.WindowStaysOnTopHint | Qt.WindowTransparentForInput |
                         Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setGeometry(screen.geometry())
        self.rows = []
        self.mask = mask
        self.page = 0
        self.pages = 1
        self.timer = QTimer(self)
        self.timer.setInterval(9000)
        self.timer.timeout.connect(self.advance)
        self.font_size, self.alpha, self.y, self.color = size, opacity, y, color
        self.show()
        # WDA_EXCLUDEFROMCAPTURE is available since Windows 10 2004.
        if not ctypes.windll.user32.SetWindowDisplayAffinity(
                ctypes.c_void_p(int(self.winId())), 0x11):
            self.close()
            raise RuntimeError("Windows overlay capture exclusion failed")

    def advance(self):
        if self.isVisible() and self.pages > 1:
            self.page = (self.page+1)%self.pages
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
            painter.fillRect(self.rect(), Qt.transparent)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            try:
                self.draw_rows(painter)
            except Exception as exc:
                if getattr(self,"journal",None):
                    self.journal.error("overlay",exc)
                if getattr(self,"failure",None):
                    self.failure("overlay")
                return
            if getattr(self,"toast",""):
                painter.fillRect(QRect(18,18,260,46),QColor("#18493f"))
                painter.setPen(QColor("white"))
                painter.setFont(QFont("Segoe UI",13))
                painter.drawText(QRect(18,18,260,46),Qt.AlignCenter.value,self.toast)
            if self.pages>1 and not self.timer.isActive():
                self.timer.start()
            if self.pages<=1:
                self.timer.stop()
        finally:
            painter.end()

    def draw_rows(self, painter):
        painter.setLayoutDirection(Qt.RightToLeft)
        font = QFont("Segoe UI")
        font.setPixelSize(self.font_size)
        painter.setFont(font)
        painter.setPen(QColor(self.color))
        flags = Qt.AlignCenter.value | Qt.TextWordWrap.value
        region = getattr(self.rows,"source_rect",None)
        if region and getattr(self,"mask",False):
            x,y,r,b = region
            painter.fillRect(QRect(round(x*self.width()),round(y*self.height()),
                                   round((r-x)*self.width()),round((b-y)*self.height())),
                             QColor(0,0,0,247))
        vx,vy,vr,vb = getattr(self,"viewport",(0,0,1,1))
        xmin,ymin=round(vx*self.width())+10,round(vy*self.height())+10
        xmax,ymax=round(vr*self.width())-10,round(vb*self.height())-10
        pages = [[]]
        occupied = []
        for index,(text, x, y) in enumerate(self.rows):
            long_note = x is not None and len(text)>85
            kind = getattr(self.rows,"kinds",{}).get((x,y),"")
            if x is not None:
                font.setPixelSize(max(14,round(self.font_size*(.68 if long_note else .88 if kind=="alert" else .76))))
                painter.setFont(font)
                flags = Qt.AlignRight.value | Qt.TextWordWrap.value
            w = int(self.width() * (.76*(vr-vx) if x is None else .59 if long_note else .34))
            left = int(((vx+vr)*self.width()-w)/2) if x is None else int(self.width()*x)
            w=max(1,min(w,xmax-xmin))
            left=max(xmin,min(left,xmax-w))
            flags |= Qt.TextWrapAnywhere.value
            box = painter.boundingRect(QRect(0,0,w,self.height()), flags, text)
            while box.height() > ymax-ymin-4 and font.pixelSize()>12:
                font.setPixelSize(font.pixelSize()-2)
                painter.setFont(font)
                box = painter.boundingRect(QRect(0,0,w,self.height()),flags,text)
            top = int(self.height()*(vy+(vb-vy)*self.y/100 if y is None else y))
            if y is None:
                top = max(round(vy*self.height())+8,min(top,round(vb*self.height())-box.height()-12))
            rect = QRect(left, max(ymin,min(top,ymax-box.height()-2)),
                         w, box.height()+2)
            for other in sorted(occupied,key=lambda r:r.top()):
                if other.intersects(rect):
                    rect.moveTop(other.bottom()+14)
            if rect.bottom() >= ymax and occupied:
                pages.append([])
                occupied = []
                rect.moveTop(ymin)
            occupied.append(rect.adjusted(-8,-6,8,6))
            pages[-1].append((rect,flags,text,QFont(font),kind,index))
        self.pages = len(pages)
        self.page = getattr(self,"page",0)%self.pages
        journal = getattr(self,"journal",None)
        for rect,flags,text,selected,kind,index in pages[self.page]:
            painter.setFont(selected)
            painter.fillRect(rect.adjusted(-8,-6,8,6),QColor(0,0,0,round(self.alpha*2.55)))
            if kind in ("alert","objective","tutorial"):
                accent = {"alert":"#ffac72","objective":"#8de4bc","tutorial":"#95caff"}[kind]
                painter.fillRect(QRect(rect.right()+3,rect.top(),3,rect.height()),QColor(accent))
            painter.drawText(rect,flags,text)
        if self.pages>1:
            painter.setFont(QFont("Segoe UI",12))
            painter.fillRect(QRect(12,12,86,30),QColor(0,0,0,215))
            painter.drawText(QRect(12,12,86,30),Qt.AlignCenter.value,f"{self.page+1} / {self.pages}")

        if journal and self.rows:
            if getattr(self.rows,"detected",None) is not None:
                from time import monotonic
                journal.event("performance","capture_to_paint",
                              latency_ms=round((monotonic()-self.rows.detected)*1000,2))
                self.rows.detected = None
            boxes = [row[0] for row in pages[self.page]]
            overlap = any(a.intersects(b) for i,a in enumerate(boxes) for b in boxes[i+1:])
            clipped = any(not self.rect().contains(box) for box in boxes)
            links=getattr(self.rows,"links",[])
            journal.event("overlay","paint","WARNING" if overlap or clipped else "INFO",
                          ids=[key for row in pages[self.page] if row[-1]<len(links) for key in links[row[-1]]],
                          overlap=overlap,clipped=clipped,rtl=True,opacity=self.alpha,
                          rectangles=[box.getRect() for box in boxes],page=self.page)
