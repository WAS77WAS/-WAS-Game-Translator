import sys
import os
import threading
from pathlib import Path
from PySide6.QtCore import Signal, Qt, QTimer
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel,
    QComboBox, QSpinBox, QFormLayout, QCheckBox, QPushButton, QColorDialog)
from capture import monitors
from controls import Keys, Picker
from overlay import Overlay
from pipeline import run
from profiles import GAMES, MODES, Settings


class Panel(QWidget):
    result = Signal(object, str)
    finished = Signal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("WAS Game Translator")
        folder = Path(os.getenv("LOCALAPPDATA", Path.home()))/"WAS-Game-Translator"
        folder.mkdir(parents=True, exist_ok=True)
        self.store = Settings(folder/"settings.sqlite")
        self.game = self.layer = self.worker = None
        self.stop = threading.Event()
        self.screens = monitors()
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.addWidget(QLabel("<h2>WAS &nbsp; / &nbsp; Game Translator</h2>ENGLISH   →   العربية"))
        self.fields = QWidget()
        form = QFormLayout(self.fields)
        layout.addWidget(self.fields)

        def combo(label, choices):
            widget = QComboBox()
            widget.addItems(list(choices))
            form.addRow(label, widget)
            return widget

        def spin(label, low, high):
            widget = QSpinBox()
            widget.setRange(low,high)
            form.addRow(label, widget)
            return widget

        self.games = combo("Game", GAMES)
        self.monitor = combo("Display", [f"{i+1} · {r-l} × {b-t}"
                                        for i,(l,t,r,b) in enumerate(self.screens)])
        self.mode = combo("Performance", MODES)
        self.size = spin("Font size", 14, 100)
        self.opacity = spin("Background %", 0, 100)
        self.position = spin("Top offset %", 0, 96)
        self.model = QCheckBox("Ollama · Qwen3 4B")
        self.cpu = QCheckBox("CPU only")
        self.subtitles = QCheckBox("Subtitle mode · F10")
        form.addRow(self.model, self.cpu)
        form.addRow(self.subtitles)

        def button(title, callback, parent=layout):
            widget = QPushButton(title)
            widget.clicked.connect(callback)
            if parent == form:
                parent.addRow(widget)
            else:
                parent.addWidget(widget)
            return widget

        self.tint = button("Text color", self.choose_color, form)
        self.area = button("Select region · F9", self.select, form)
        button("Reset to automatic band", lambda: self.set_region(None), form)
        self.live = button("Start · F6", self.toggle)
        self.single = button("Translate screen once · F7", self.snapshot)
        button("Show / hide overlay · F8", self.visibility)
        self.status = QLabel("Ready")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.load()
        self.games.currentIndexChanged.connect(self.load)
        self.result.connect(self.display)
        self.finished.connect(self.done)
        self.keys = Keys(self, [self.toggle, self.snapshot, self.visibility,
                                self.select, self.switch_mode])
        if self.keys.failed:
            self.status.setText("Shortcut conflict: "+", ".join(self.keys.failed))

    def save(self):
        self.store.save(self.game, dict(monitor=self.monitor.currentIndex(),
            size=self.size.value(), opacity=self.opacity.value(),
            position=self.position.value(), mode=self.mode.currentText(),
            model=self.model.isChecked(), cpu=self.cpu.isChecked(), color=self.color,
            subtitles=self.subtitles.isChecked(), region=self.region))

    def load(self):
        if self.game:
            self.save()
        self.game = self.games.currentText()
        data = self.store.load(self.game)
        self.monitor.setCurrentIndex(min(data["monitor"],len(self.screens)-1))
        self.mode.setCurrentText(data["mode"])
        for key in ("size","opacity","position"):
            getattr(self,key).setValue(data[key])
        for key in ("model","cpu","subtitles"):
            getattr(self,key).setChecked(data[key])
        self.color = data["color"]
        self.tint.setStyleSheet("color:"+self.color)
        self.set_region(data["region"])

    def choose_color(self):
        value = QColorDialog.getColor(parent=self)
        if value.isValid():
            self.color = value.name()
            self.tint.setStyleSheet("color:"+self.color)

    def set_region(self, region):
        self.region = region
        self.area.setText(("Change custom region" if region else "Select region")+" · F9")

    def screen(self):
        l,t,r,b = self.screens[self.monitor.currentIndex()]
        for screen in QApplication.screens():
            point = screen.geometry().topLeft()
            if (point.x(),point.y()) == (l,t):
                return screen
        raise RuntimeError("Display changed. Restart WAS.")

    def select(self):
        if not self.worker:
            self.picker = Picker(self.screen())
            self.picker.picked.connect(self.set_region)
            self.picker.show()
            self.picker.activateWindow()

    def switch_mode(self):
        if not self.worker:
            self.subtitles.toggle()

    def visibility(self):
        if self.layer:
            self.layer.setVisible(not self.layer.isVisible())

    def toggle(self):
        if self.worker:
            self.stop.set()
            self.status.setText("Stopping…")
        else:
            self.start(False)

    def snapshot(self):
        if not self.worker:
            self.start(True)

    def start(self, once):
        self.save()
        if self.layer:
            self.layer.close()
            self.layer.deleteLater()
            self.layer = None
        try:
            self.layer = Overlay(self.screen(), self.size.value(), self.opacity.value(),
                                 self.position.value(), self.color)
        except RuntimeError as exc:
            self.status.setText(str(exc))
            return
        full = once or not self.subtitles.isChecked()
        hz,width = MODES[self.mode.currentText()]
        config = dict(screen=self.screens[self.monitor.currentIndex()],
                      terms=self.store.load(self.game)["terms"], full=full, once=once,
                      hz=hz, width=width, model=self.model.isChecked(), cpu=self.cpu.isChecked(),
                      region=(0,0,1,1) if full else self.region or GAMES[self.game][0])
        self.stop.clear()
        self.fields.setEnabled(False)
        self.single.setEnabled(False)
        self.live.setText("Stop · F6")
        self.status.setText("Running")
        self.showMinimized()
        self.worker = threading.Thread(target=self.process, args=(config,), daemon=True)
        QTimer.singleShot(350, self.worker.start)

    def process(self, config):
        try:
            run(config, self.stop, self.result.emit)
            self.finished.emit("Snapshot" if config["once"] else "Stopped")
        except Exception as exc:
            self.finished.emit("Error: "+str(exc))

    def display(self, rows, status):
        if not self.stop.is_set() and self.layer:
            self.layer.rows = rows
            self.layer.update()
            self.status.setText(status if rows else "No match · "+status)

    def done(self, status):
        self.worker = None
        self.fields.setEnabled(True)
        self.single.setEnabled(True)
        self.live.setText("Start · F6")
        self.status.setText(status)
        if status != "Snapshot" or self.stop.is_set():
            self.layer.hide()
            self.layer.rows = []
            self.showNormal()

    def closeEvent(self, event):
        if self.worker:
            self.stop.set()
            event.ignore()
            self.finished.connect(lambda _: QTimer.singleShot(0,self.close))
            return
        self.save()
        self.store.db.close()
        self.keys.close()
        if self.layer:
            self.layer.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet("""
        QWidget {background:#10161f;color:#e4edf7;font:10pt 'Segoe UI'}
        QPushButton,QComboBox,QSpinBox {background:#202e41;padding:7px;
            border:1px solid #385269;border-radius:5px}
        QPushButton:hover {background:#235451}
        QPushButton:disabled {color:#788494}
        QLabel {color:#9fe6d6}
    """)
    if "--self-test" in sys.argv:
        from selfcheck import verify
        try:
            verify()
        except Exception:
            import traceback
            traceback.print_exc()
            sys.exit(1)
        sys.exit(0)
    window = Panel()
    window.show()
    sys.exit(app.exec())
