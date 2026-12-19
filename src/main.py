import sys
import os
import threading
from PySide6.QtCore import QSettings, QLocale
from PySide6.QtWidgets import QHBoxLayout, QScrollArea
from bootstrap import gpu, tags
from private_engine import runtime
from model_manager import MODELS,DIRECT
from diagnostics import Metrics, export
from report_ui import Reports
from live_log import write_json
from PySide6.QtWidgets import QFileDialog, QMessageBox
from wizard import Wizard, Maintenance, check_updates
from preferences import edit
from version import VERSION
from pathlib import Path
from PySide6.QtCore import Signal, Qt, QTimer
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel,
    QComboBox, QSpinBox, QFormLayout, QCheckBox, QPushButton, QColorDialog)
from capture import monitors
from game_window import detect, project
from controls import Keys, Picker
from overlay import Overlay
from pipeline import run
from profiles import PROFILES, GAMES, MODES, Settings


class Panel(QWidget):
    result = Signal(object, str)
    finished = Signal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("WAS Game Translator   "+VERSION)
        self.prefs = QSettings("WAS77WAS","Translator")
        self.ar = self.prefs.value("language","ar") == "ar"
        self.device, self.use_cpu = gpu()
        self.updater = None
        self.new_tag = None
        folder = Path(os.getenv("LOCALAPPDATA", Path.home()))/"WAS-Game-Translator"
        folder.mkdir(parents=True, exist_ok=True)
        self.folder = folder
        self.journal = None
        self.store = Settings(folder/"settings.sqlite")
        self.game = self.layer = self.worker = None
        self.stop = threading.Event()
        self.scan=threading.Event()
        self.screens = monitors()
        outer = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        scroll.setWidget(body)
        outer.addWidget(scroll)
        self.resize(510,min(820,QApplication.primaryScreen().availableGeometry().height()-60))
        layout = QVBoxLayout(body)
        layout.setSpacing(12)
        head = QHBoxLayout()
        head.addWidget(QLabel("<h2>WAS · Game Translator</h2>"+self.device))
        self.language = QPushButton()
        self.language.clicked.connect(self.switch_language)
        head.addWidget(self.language)
        layout.addLayout(head)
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

        self.games = QComboBox()
        self.games.addItems(list(GAMES))
        layout.insertWidget(1,self.games)
        self.monitor = combo("Display", [f"{i+1} · {r-l} × {b-t}"
                                        for i,(l,t,r,b) in enumerate(self.screens)])
        self.mode = combo("Performance", MODES)
        self.size = spin("Font size", 14, 100)
        self.opacity = spin("Background %", 0, 100)
        self.position = spin("Top offset %", 0, 96)
        self.model = QCheckBox("Ollama · Qwen3")
        self.cpu = QCheckBox("CPU · 1.7B")
        self.subtitles = QCheckBox("Subtitle mode · F10")
        form.addRow(self.model, self.cpu)
        form.addRow(self.subtitles)
        self.mask = QCheckBox()
        form.addRow(self.mask)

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
        self.reset_area = form.itemAt(form.rowCount()-1,QFormLayout.SpanningRole).widget()
        self.form = form
        self.setup_button = button("Set up", self.configure, form)
        self.auto = QCheckBox()
        self.auto.setChecked(self.prefs.value("auto",False,type=bool))
        self.auto.toggled.connect(lambda value:self.prefs.setValue("auto",value))
        form.addRow(self.auto)
        self.advanced = button("Preferences",lambda: edit(self),form)
        self.numbers = list(map(int,self.prefs.value("keys","6,7,8,9,10").split(",")))
        self.live = button("Start · F6", self.toggle)
        self.live.setObjectName("start")
        self.single = button("Translate screen once · F7", self.snapshot)
        self.hide_button = button("Show / hide overlay · F8", self.visibility)
        self.last_report = None
        for key in [11,12,*range(1,13)]:
            if len(self.numbers)<7 and key not in self.numbers:
                self.numbers.append(key)
        self.reports = button("Reports",lambda:Reports(self).exec())
        self.diagnostics = QCheckBox()
        form.addRow(self.diagnostics)
        self.fps_before = spin("FPS · Off",0,999)
        self.fps_after = spin("FPS · On",0,999)
        for box in (self.fps_before,self.fps_after):
            box.setSpecialValueText("—")
        self.export_button = button("Export",self.save_report,form)
        self.export_button.setEnabled(False)
        self.diagnostics.toggled.connect(self.diagnostic_fields)
        self.diagnostic_fields(False)
        self.easy = button("Prepare",lambda:self.configure(True))
        self.record = button("Record",self.quick_record)
        self.pack = button("Collect",self.quick_collect)
        self.more = button("Advanced",self.show_more)
        self.more.setCheckable(True)
        self.update_button = button("Update",lambda:self.maintain(False))
        self.repair_button = button("Repair",lambda:self.maintain(True))
        self.show_more(False)
        self.status = QLabel(self.pick("Ready","جاهز"))
        self.status.setTextFormat(Qt.PlainText)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.load()
        self.matched = None
        self.detector = QTimer(self)
        self.detector.timeout.connect(self.find_game)
        self.detector.start(3500)
        self.labels()
        self.games.currentIndexChanged.connect(self.load)
        self.result.connect(self.display)
        self.finished.connect(self.done)
        self.actions = [self.toggle,self.snapshot,self.visibility,self.select,self.switch_mode,lambda:self.mark("translation_error"),lambda:self.mark("general")]
        self.keys = Keys(self,self.actions,self.numbers)
        if self.keys.failed:
            self.status.setText("Shortcut conflict: "+", ".join(self.keys.failed))

    def maintain(self,repair):
        if self.worker or self.journal:
            self.status.setText(self.pick("Stop the session first","أوقف الجلسة أولًا"))
            return
        if not repair and not self.new_tag:
            return check_updates(self)
        if QMessageBox.question(self,"WAS",self.pick(
                "Check GitHub, download changed files and restart if needed? Your settings and models stay in place.",
                "هل توافق على فحص الملفات عبر GitHub وتنزيل المتغيّر وإعادة التشغيل عند الحاجة؟ ستبقى الإعدادات والنماذج."))!=QMessageBox.Yes:
            return
        dialog=Maintenance(self,"v"+VERSION if repair else self.new_tag)
        ok=dialog.exec()
        if ok and dialog.target:
            from maintenance import launch
            runtime.stop()
            try:
                launch(runtime.base,Path(dialog.target))
            except OSError:
                self.status.setText(self.pick("Restart failed","تعذّرت إعادة التشغيل"))
                return
            self.close()
        elif repair:
            self.configure(True,True)

    def show_more(self,enabled):
        self.update_button.setVisible(enabled or bool(self.new_tag))
        for item in (self.fields,self.single,self.hide_button,self.reports,self.repair_button):
            item.setVisible(enabled)

    def quick_collect(self):
        dialog=Reports(self)
        if self.journal or self.worker or not dialog.files.count():
            dialog.exec()
        else:
            dialog.safe(dialog.pack)
            self.status.setText(dialog.notice.text())

    def quick_record(self):
        if self.journal:
            if self.worker:
                self.stop.set()
            else:
                self.end_log()
        elif not self.worker:
            dialog=Reports(self)
            if self.prefs.value("autoLog",False,type=bool):
                dialog.restore()
            dialog.safe(dialog.begin)
        self.labels()

    def mark(self,kind):
        if self.journal and self.journal.mark(kind):
            message = self.pick("Issue marked","تم تسجيل المشكلة")
            self.status.setText(message)
            if self.layer and self.layer.isVisible():
                self.layer.toast = message
                self.layer.update()
                QTimer.singleShot(1400,self.clear_toast)

    def clear_toast(self):
        if self.layer:
            self.layer.toast = ""
            self.layer.update()

    def end_log(self):
        if self.journal:
            log,self.journal = self.journal,None
            log.finish()
            self.games.setEnabled(True)
            self.status.setText(self.pick("Logging stopped","توقف التسجيل") if not log.failed else "Log write error")

    def diagnostic_fields(self, enabled):
        for widget in (self.fps_before,self.fps_after,self.export_button):
            self.form.setRowVisible(widget,enabled)

    def save_report(self):
        path,_ = QFileDialog.getSaveFileName(self,"WAS","WAS-Diagnostics.json","JSON (*.json)")
        if path and self.last_report:
            try:
                export(self.last_report,path,self.fps_before.value(),self.fps_after.value())
                self.status.setText(self.pick("Saved locally","حُفظ محليًا"))
            except OSError as error:
                QMessageBox.warning(self,"WAS",str(error))

    def find_game(self):
        if self.worker or self.journal or QApplication.activeModalWidget():
            return
        hit = detect(self.screens)
        if hit and hit != self.matched:
            self.games.setCurrentText(hit[0])
            self.monitor.setCurrentIndex(hit[1])
            self.status.setText(self.pick("Detected · ","تم اكتشاف ")+hit[0])
            if self.auto.isChecked() and self.isVisible():
                if self.model.isChecked():
                    try:
                        if self.selected_model() not in (tags() or set()):
                            self.status.setText(self.pick("Set up the model first","أعدّ النموذج أولًا"))
                            self.matched = hit
                            return
                    except Exception:
                        return
                if self.prefs.value("autoLog",False,type=bool):
                    dialog=Reports(self)
                    dialog.restore()
                    dialog.safe(dialog.begin)
                self.start(False)
        self.matched = hit

    def pick(self,en,ar):
        return ar if self.ar else en

    def switch_language(self):
        self.ar = not self.ar
        self.prefs.setValue("language","ar" if self.ar else "en")
        self.labels()

    def labels(self):
        self.setLayoutDirection(Qt.RightToLeft if self.ar else Qt.LeftToRight)
        self.language.setText(self.pick("العربية","English"))
        for widget,en,ar in [(self.monitor,"Display","الشاشة"),
                             (self.mode,"Performance","الأداء"),(self.size,"Font size","حجم الخط"),
                             (self.opacity,"Background %","عتامة الخلفية %"),
                             (self.position,"Top offset %","الموضع الرأسي %")]:
            self.form.labelForField(widget).setText(self.pick(en,ar))
        for widget,en,ar in [(self.subtitles,"Subtitle mode · F10","الحوار · F10"),
            (self.live,"Start translation · F6","ابدأ الترجمة · F6"),
            (self.tint,"Text color","لون النص"),
            (self.single,"Scan screen · F7","ترجمة الشاشة · F7"),
            (self.hide_button,"Show / hide subtitles · F8","إظهار أو إخفاء الترجمة · F8"),
            (self.reset_area,"Automatic region","تحديد تلقائي للمنطقة"),
            (self.setup_button,"Set up offline translation","إعداد الترجمة المحلية"),
            (self.update_button,"Check for updates","التحقق من التحديثات")]:
            widget.setText(self.pick(en,ar))
        self.mask.setText(self.pick("Cover detected English captions","تغطية الحوار الإنجليزي المكتشف"))
        self.more.setText(self.pick("Advanced settings","الإعدادات المتقدمة"))
        self.easy.setText(self.pick("Prepare translation","تجهيز الترجمة"))
        self.easy.setVisible(not self.model.isChecked())
        self.record.setText(self.pick("Stop logging","إيقاف التسجيل") if self.journal else self.pick("Record issues","تسجيل الأخطاء"))
        self.pack.setText(self.pick("Collect all logs","جمع كل السجلات"))
        self.repair_button.setText(self.pick("Repair","إصلاح تلقائي"))
        self.reports.setText(self.pick("Diagnostics & Bug Reports","التشخيص وبلاغات الأخطاء"))
        self.diagnostics.setText(self.pick("Measure next session · optional FPS","قياس الجلسة التالية · الإطارات اختياريًا"))
        self.export_button.setText(self.pick("Save diagnostic report","حفظ تقرير التشخيص"))
        self.form.labelForField(self.fps_before).setText(self.pick("Manual FPS before","الإطارات قبل · يدوي"))
        self.form.labelForField(self.fps_after).setText(self.pick("Manual FPS during","الإطارات أثناء · يدوي"))
        if self.new_tag:
            self.update_button.setText(self.pick("Install update ","تثبيت تحديث ")+self.new_tag)
        self.auto.setText(self.pick("Auto start on detection","تشغيل تلقائي عند اكتشاف اللعبة"))
        self.setup_button.setText(self.pick("AI Model Manager","إدارة نماذج الذكاء الاصطناعي"))
        self.model.setText("Ollama · "+("TranslateGemma" if self.direct else "Qwen3"))
        self.advanced.setText(self.pick("Glossary, shortcuts and history","القاموس والاختصارات والسجل"))
        for widget,index in ((self.live,0),(self.single,1),(self.hide_button,2),(self.subtitles,4)):
            widget.setText(widget.text().split(" · F")[0]+f" · F{self.numbers[index]}")
        self.set_region(self.region)

    def selected_model(self):
        return DIRECT if self.direct and not self.cpu.isChecked() else MODELS[self.cpu.isChecked()][0]

    def configure(self,simple=False,repair=False):
        if self.worker:
            return
        self.prefs.setValue("introduced",True)
        if Wizard(self,simple,repair).exec():
            self.prefs.setValue("defaultModel","cpu" if self.cpu.isChecked() else "direct" if self.direct else "gpu")
            self.labels()
            self.status.setText(self.pick("Ready to play","جاهز للعب")+" · "+getattr(self,"compute_note",""))
            return True
        return False

    def save(self):
        self.store.save(self.game, dict(monitor=self.monitor.currentIndex(),
            size=self.size.value(), opacity=self.opacity.value(),
            position=self.position.value(), mode=self.mode.currentText(),
            model=self.model.isChecked(), direct=self.direct, cpu=self.cpu.isChecked(), color=self.color,
            subtitles=self.subtitles.isChecked(), mask=self.mask.isChecked(), region=self.region, terms=self.terms, keep=self.keep))

    def load(self):
        if self.game:
            self.save()
        self.game = self.games.currentText()
        data = self.store.load(self.game)
        if not self.store.exists(self.game):
            selected = self.prefs.value("defaultModel","")
            data.update(direct=selected=="direct",cpu=selected=="cpu" if selected else self.use_cpu, model=bool(selected))
        self.monitor.setCurrentIndex(min(data["monitor"],len(self.screens)-1))
        self.mode.setCurrentText(data["mode"])
        for key in ("size","opacity","position"):
            getattr(self,key).setValue(data[key])
        for key in ("model","cpu","subtitles","mask"):
            getattr(self,key).setChecked(data[key])
        self.direct = data.get("direct",False)
        self.model.setText("Ollama · "+("TranslateGemma" if self.direct else "Qwen3"))
        self.terms = data["terms"]
        self.keep = data.get("keep",False)
        self.color = data["color"]
        self.tint.setStyleSheet("color:"+self.color)
        self.set_region(data["region"])
        self.easy.setVisible(not self.model.isChecked())

    def choose_color(self):
        value = QColorDialog.getColor(parent=self)
        if value.isValid():
            self.color = value.name()
            self.tint.setStyleSheet("color:"+self.color)

    def set_region(self, region):
        self.region = region
        self.area.setText((self.pick("Change region","تغيير المنطقة") if region else self.pick("Select region","تحديد المنطقة"))+f" · F{self.numbers[3]}")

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
            if self.journal:
                self.journal.event("overlay","visibility",visible=self.layer.isVisible())

    def toggle(self):
        if self.worker:
            self.stop.set()
            self.status.setText(self.pick("Stopping…","جارٍ الإيقاف…"))
        else:
            self.start(False)

    def snapshot(self):
        if self.worker:
            self.scan.set()
        else:
            self.start(True)

    def start(self, once):
        if QApplication.activeModalWidget():
            return
        from weights import location
        if runtime.private and (not self.model.isChecked() or
                not location(runtime.models,self.selected_model()).is_file()):
            if not self.configure(True):
                return
        low_memory = not self.cpu.isChecked() and gpu()[1]
        self.save()
        if self.layer:
            self.layer.close()
            self.layer.deleteLater()
            self.layer = None
        try:
            self.layer = Overlay(self.screen(), self.size.value(), self.opacity.value(),
                                 self.position.value(), self.color,self.mask.isChecked())
        except RuntimeError as exc:
            if self.journal:
                self.journal.error("overlay_setup",exc)
            self.status.setText(str(exc))
            return
        full = once or not self.subtitles.isChecked()
        hz,width = MODES[self.mode.currentText()]
        hit = detect(self.screens)
        window = (hit[2] if hit and hit[:2] == (self.game,self.monitor.currentIndex())
                  else (0,0,1,1))
        self.layer.viewport = window
        band = self.region or project(window, GAMES[self.game][0])
        config = dict(model_name=self.selected_model(),hints=PROFILES[self.game]["context"],screen=self.screens[self.monitor.currentIndex()],
                      terms=self.store.load(self.game)["terms"], full=full, once=once,
                      hz=hz, width=width, model=self.model.isChecked(), cpu=self.cpu.isChecked() or low_memory,
                      region=window if full else band, auto=not self.region and not full)
        if not hit or hit[:2]!=(self.game,self.monitor.currentIndex()):
            self.status.setText(self.pick("Select a detected game window","افتح اللعبة واختر نافذتها المكتشفة"))
            self.layer.close()
            return
        config["guard"] = (self.screens,hit)
        self.scan.clear()
        config.update(scan=self.scan,band=GAMES[self.game][0],manual=self.region)
        if self.journal:
            config["journal"] = self.layer.journal = self.journal
            self.journal.event("app","settings",region=config["region"],window=window,
                full=full,font=self.size.value(),opacity=self.opacity.value(),position=self.position.value(),
                resolution=[config["screen"][2]-config["screen"][0],config["screen"][3]-config["screen"][1]])
            from hardware import inspect
            self.journal.event("model","hardware",**inspect())
            self.journal.event("model","selection",name=config["model_name"] if config["model"] else None,
                               request="cpu" if config["cpu"] else "auto")
        if self.diagnostics.isChecked() or self.journal:
            config["metrics"] = Metrics(self.game,config)
            self.last_report = None
            self.export_button.setEnabled(False)
        self.stop.clear()
        self.fields.setEnabled(False)
        self.games.setEnabled(False)
        self.more.setEnabled(False)
        self.repair_button.setEnabled(False)
        self.record.setEnabled(bool(self.journal))
        self.single.setEnabled(False)
        self.live.setText(self.pick("Stop","إيقاف")+f" · F{self.numbers[0]}")
        self.language.setEnabled(False)
        self.status.setText(self.pick("Translation active","الترجمة نشطة")+
                            (self.pick(" · Diagnostics active"," · التشخيص نشط") if self.journal else ""))
        self.update_button.setEnabled(False)
        self.showMinimized()
        self.worker = threading.Thread(target=self.process, args=(config,), daemon=True)
        QTimer.singleShot(350, self.worker.start)

    def process(self, config):
        stats = config.get("metrics")
        try:
            if stats:
                stats.thread.start()
            run(config,self.stop,self.result.emit)
            status = "Snapshot" if config["once"] else "Stopped"
        except Exception as exc:
            if self.journal:
                self.journal.error("pipeline",exc)
            status = "Error: "+str(exc)
        finally:
            if stats:
                self.last_report = stats.finish()
        if self.journal and self.last_report:
            try:
                write_json(self.journal.path/"metrics.json",self.last_report)
            except OSError as exc:
                self.journal.error("save_metrics",exc)
        runtime.stop()
        self.finished.emit(status)

    def display(self, rows, status):
        if not self.stop.is_set() and self.layer:
            if self.journal:
                self.journal.event("overlay","submitted" if rows else "cleared",
                    ids=[i for group in getattr(rows,"links",[]) for i in group],
                    visible=self.layer.isVisible(),bounds=getattr(rows,"source_rect",None),count=len(rows),
                    source=getattr(rows,"original",""),arabic=[row[0] for row in rows][-10:])
            if self.keep and rows and status != "Scanning" and (self.layer.rows != rows or status == "Scan complete"):
                self.store.record(self.game,"\n".join(r[0] for r in rows))
            if not rows:
                self.layer.page = 0
            self.layer.rows = rows
            self.layer.update()
            self.status.setText(status if rows else "No match · "+status)

    def done(self, status):
        failed_log = self.journal
        if self.journal:
            self.journal.event("overlay","session_end")
            self.end_log()
        self.worker = None
        self.export_button.setEnabled(bool(self.last_report))
        self.fields.setEnabled(True)
        self.games.setEnabled(True)
        self.update_button.setEnabled(True)
        self.more.setEnabled(True)
        self.repair_button.setEnabled(True)
        self.record.setEnabled(True)
        self.single.setEnabled(True)
        self.language.setEnabled(True)
        self.labels()
        if self.last_report and status=="Stopped":
            metrics = self.last_report["metrics"]
            timing = metrics.get("end_to_end_ms") or metrics.get("block_ms")
            if timing:
                status = self.pick("Median delay","وسيط التأخير")+f" {timing['median']} ms"
                status += self.pick(" · Stale "," · استُبعدت ")+str(self.last_report["stale_results"])
                if "model_vram_MiB" in metrics:
                    status += f" · VRAM {metrics['model_vram_MiB']['peak']:.0f} MiB"
        self.status.setText(status)
        if failed_log and failed_log.failed:
            self.status.setText(self.pick("Log write error","تعذّر حفظ السجلات"))
        if status != "Snapshot" or self.stop.is_set():
            self.layer.hide()
            self.layer.rows = []
            self.showNormal()

    def closeEvent(self, event):
        if self.updater and self.updater.isRunning():
            event.ignore()
            self.updater.finished.connect(self.close)
            return
        if self.worker:
            self.stop.set()
            event.ignore()
            self.finished.connect(lambda _: QTimer.singleShot(0,self.close))
            return
        self.save()
        self.end_log()
        runtime.stop()
        self.store.db.close()
        self.keys.close()
        if self.layer:
            self.layer.close()
        event.accept()


if __name__ == "__main__":
    if "--apply-was" in sys.argv and getattr(sys,"frozen",False):
        from maintenance import complete
        sys.exit(complete())
    if "--private-check" in sys.argv:
        from embedded_check import verify_engine
        verify_engine()
        sys.exit(0)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet("""
        QWidget {background:#10161f;color:#e4edf7;font:10pt 'Segoe UI'}
        QPushButton,QComboBox,QSpinBox {background:#202e41;padding:7px;
            border:1px solid #385269;border-radius:5px}
        QPushButton:hover {background:#235451}
        QPushButton:disabled {color:#788494}
        QLabel {color:#9fe6d6}
        QScrollArea {border:none}
        QPushButton#start {background:#54e6bf;color:#09241f;font-weight:bold;padding:12px}
        QPushButton#start:hover {background:#85f8da}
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
    def on_error(kind,value,tb):
        if window.journal:
            window.journal.error("unhandled",value,"CRITICAL")
        sys.__excepthook__(kind,value,tb)
    sys.excepthook = on_error
    threading.excepthook = lambda args:on_error(args.exc_type,args.exc_value,args.exc_traceback)
    window.show()
    if "--startup-check" in sys.argv:
        wizard = Wizard(window)
        wizard.show()
        QTimer.singleShot(350,wizard.reject)
        QTimer.singleShot(550,window.close)
    else:
        QTimer.singleShot(2500,lambda:check_updates(window,True))
        if not window.prefs.value("introduced",False,type=bool):
            QTimer.singleShot(150,lambda:window.configure(True))
    sys.exit(app.exec())
