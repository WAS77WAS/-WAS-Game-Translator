"""Player controls. Engine settings live in the expandable section."""
from pathlib import Path
import time
import os
from PySide6.QtCore import Qt,QStandardPaths
from PySide6.QtWidgets import (QApplication,QLabel,QPushButton,QFileDialog,
                               QMessageBox,QHBoxLayout)
from health import deliver,MESSAGES
from live_log import Journal,sessions,write_json
from wizard import Task

STYLE="""
QWidget { background:#0b0b0e; color:#fafafa; font:11pt 'Segoe UI'; }
QScrollArea {border:none}
QScrollBar:vertical {width:10px;background:#141418}
QScrollBar::handle:vertical {background:#52525d;border-radius:4px;min-height:30px}
QLabel#brand {font:900 20pt 'Segoe UI';color:white;}
QLabel#badge {background:#cb102b;color:white;font:900 13pt 'Segoe UI';padding:9px;border-radius:6px}
QLabel#foot {font:10pt 'Segoe UI';color:#aaaab4;padding:10px}
QLabel#state {background:#18181d;border-right:4px solid #ef2442;padding:14px;border-radius:6px}
QLabel#recording {color:#ff6376;font-weight:600;padding:7px}
QPushButton,QComboBox,QSpinBox,QLineEdit,QTextEdit {background:#212127;border:1px solid #393940;
 padding:9px;border-radius:7px;min-height:20px}
QPushButton {font-weight:600}
QPushButton:hover {background:#32323b;border-color:#ed344c}
QPushButton#start {background:#c40c2b;border:1px solid #ed3048;font:bold 14pt 'Segoe UI';padding:15px}
QPushButton#start:hover {background:#e21b39}
QPushButton#record {border:1px solid #c7253e;padding:13px}
QPushButton:disabled,QPushButton#start:disabled {color:#96969f;background:#19191c;border-color:#27272d}
QPushButton:checked {background:#600f20}
QProgressBar {border:1px solid #47474f;text-align:center}
QProgressBar::chunk {background:#bc0d29}
"""


class Dashboard:
    def home(self,layout,head,form):
        self.language.setParent(self.fields)
        form.insertRow(0,self.language)
        head.setDirection(QHBoxLayout.LeftToRight)
        for title,key in (("WAS77WAS","badge"),("WAS Game Translator","brand")):
            label=QLabel(title)
            label.setObjectName(key)
            head.addWidget(label)
        head.addStretch()
        self.status.setObjectName("state")
        layout.insertWidget(1,self.status)
        self.detected=QLabel()
        self.detected.setWordWrap(True)
        self.detected.setAlignment(Qt.AlignCenter)
        layout.insertWidget(2,self.detected)
        form.insertRow(1,self.games)
        self.details=QLabel(self.device)
        self.details.setWordWrap(True)
        form.insertRow(2,self.details)
        self.halt=QPushButton()
        self.halt.clicked.connect(self.cancel)
        self.live.clicked.disconnect()
        self.live.clicked.connect(lambda:self.start(False))
        self.record.setObjectName("record")
        self.counter=QLabel()
        self.counter.setObjectName("recording")
        self.counter.setWordWrap(True)
        self.counter.hide()
        self.path_button=QPushButton()
        self.path_button.clicked.connect(self.choose_folder)
        form.addRow(self.path_button)
        self.check_button=QPushButton()
        self.check_button.clicked.connect(self.check_system)
        form.addRow(self.check_button)
        for index,w in enumerate((self.live,self.halt,self.record,self.counter,self.pack,self.more),3):
            layout.insertWidget(index,w)
        self.foot=QLabel("Developed by WAS77WAS")
        self.foot.setObjectName("foot")
        self.foot.setAlignment(Qt.AlignCenter)
        layout.addStretch()
        layout.addWidget(self.foot)
        self.export_task=None
        self.check_task=None
        self.waiting=False
        self.once_requested=False
        self.snapshot_open=False
        self.last_config=None
        self.show_more(False)

    def home_text(self):
        tr=self.pick
        self.live.setText(tr("Start translation","تشغيل الترجمة"))
        self.halt.setText(tr("Stop translation","إيقاف الترجمة"))
        self.record.setText(tr("● Recording","● جارٍ التسجيل") if self.journal else tr("Start logging","بدء تسجيل الأخطاء"))
        self.pack.setText(tr("Finish and collect logs","إنهاء التسجيل وجمع اللوقز"))
        self.more.setText(tr("Back","العودة") if self.more.isChecked() else tr("Settings","الإعدادات"))
        self.path_button.setText(tr("Log destination","اختيار مجلد حفظ اللوقز"))
        self.check_button.setText(tr("Check and repair","فحص البرنامج وإصلاح المشكلات"))
        self.cpu.setText(tr("Prefer small model · CPU","تفضيل النموذج الأصغر · CPU"))
        self.model.setText(self.selected_model())
        self.easy.setVisible(self.more.isChecked())
        self.live.setEnabled(not (self.worker or self.waiting))
        self.halt.setEnabled(bool(self.worker or self.waiting or self.snapshot_open))
        self.record.setEnabled(not self.journal)
        self.counter.setVisible(bool(self.journal))

    def cancel(self):
        self.waiting=False
        self.once_requested=False
        self.snapshot_open=False
        self.stop.set()
        if self.layer:
            self.layer.hide()
        self.status.setText(self.pick("Stopping…","جارٍ الإيقاف…") if self.worker else self.pick("Stopped","متوقف"))
        self.home_text()

    def reason(self,code):
        if self.worker and not self.stop.is_set():
            self.status.setText(MESSAGES.get(code,code) if self.ar else code.replace("_"," "))

    def measurement(self,name,values):
        if not self.worker:
            return
        used=values.get("model_vram_MiB")
        free=values.get("system_vram_free_MiB")
        state=self.pick("Awaiting model measurement","بانتظار قياس النموذج")
        if used is not None:
            state=f"VRAM {used:.0f} MiB" if used else "CPU · VRAM 0 MiB"
        if free is not None:
            state+=" · "+self.pick("Free","متاح")+f" {free:.0f} MiB"
        self.details.setText(f"Ollama · {self.device} · {name} · {state}")

    def log_tick(self):
        log=self.journal
        if log:
            elapsed=int(time.monotonic()-log.started)
            c=log.counts
            self.counter.setText(self.pick("Write failed","تعذّرت كتابة السجل") if log.failed else
                f"● {elapsed//60:02}:{elapsed%60:02}   "+self.pick("OCR","نصوص")+f" {c['text']}   "+
                self.pick("Translated","نجحت")+f" {c['success']}   "+self.pick("Failed","فشلت")+f" {c['failed']}   "+
                self.pick("Alerts","تنبيهات")+f" {c['issues']}")
        if self.layer and self.worker and not self.layer.isVisible() and not self.stop.is_set():
            self.reason("hidden")

    def log_folder(self):
        desktop=QStandardPaths.writableLocation(QStandardPaths.DesktopLocation)
        return self.prefs.value("logFolder",str(Path(desktop or self.folder)/"WAS Logs"))

    def choose_folder(self):
        path=QFileDialog.getExistingDirectory(self,"WAS Logs",self.log_folder())
        if path:
            self.prefs.setValue("logFolder",path)

    def quick_record(self):
        if self.journal:
            return
        if QMessageBox.question(self,"WAS",self.pick(
            "Save recognized text, dialogue context and Arabic translations locally for this session? No pictures or automatic uploads.",
            "هل توافق على حفظ النصوص المقروءة وسياق الحوار والترجمة محليًا لهذه الجلسة؟ لا تُحفظ صور ولا يُرسل شيء تلقائيًا."))!=QMessageBox.Yes:
            return
        try:
            self.journal=Journal(self.folder/"Logs",self.game,"Detailed",True)
        except OSError:
            self.status.setText(self.pick("Check storage and permissions","تحقق من مساحة التخزين وصلاحيات الكتابة"))
            return
        if self.worker and self.last_config:
            self.session_info(self.last_config)
        elif not self.matched:
            self.journal.event("session","waiting")
        self.labels()
        self.log_tick()
        self.status.setText(self.pick("Logging active","بدأ التسجيل التفصيلي محليًا"))

    def quick_collect(self):
        if self.export_task and self.export_task.isRunning():
            return
        log=self.journal
        if log:
            log.event("overlay","session_end")
            self.journal=None
            self.home_text()
        choices=sessions(self.folder/"Logs")
        if not log and not choices:
            self.status.setText(self.pick("Start logging first","ابدأ تسجيل الأخطاء أولًا"))
            return
        folder=log.path if log else choices[0]
        destination=self.log_folder()
        def job(report,stop):
            if log:
                log.finish()
                if log.failed:
                    raise OSError("incomplete recording")
            return deliver(folder,destination)
        self.pack.setEnabled(False)
        self.record.setEnabled(False)
        self.status.setText(self.pick("Preparing ZIP…","جارٍ إعداد ملف السجلات…"))
        self.export_task=Task(self,job)
        self.export_task.result.connect(self.saved)
        self.export_task.failed.connect(lambda _:self.status.setText(self.pick(
            "Export failed. Check storage and select a different folder.",
            "تعذّر التصدير. تحقق من المساحة واختر مجلدًا آخر في الإعدادات.")))
        self.export_task.finished.connect(lambda:self.pack.setEnabled(True))
        self.export_task.finished.connect(self.home_text)
        self.export_task.start()

    def saved(self,path):
        self.status.setText(path)
        box=QMessageBox(self)
        box.setWindowTitle("WAS Logs")
        box.setText(self.pick("Saved locally. Review before sharing.","حُفظ الملف محليًا. راجعه قبل مشاركته."))
        box.setInformativeText(path)
        show=box.addButton(self.pick("Open folder","فتح مجلد الملف"),QMessageBox.ActionRole)
        copy=box.addButton(self.pick("Copy path","نسخ مسار الملف"),QMessageBox.ActionRole)
        box.addButton(self.pick("Close","إغلاق"),QMessageBox.RejectRole)
        box.exec()
        if box.clickedButton()==show:
            os.startfile(str(Path(path).parent))
        elif box.clickedButton()==copy:
            QApplication.clipboard().setText(path)
