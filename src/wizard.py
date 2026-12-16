import threading
import webbrowser
from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtWidgets import (QDialog,QLabel,QProgressBar,QPushButton,
                               QVBoxLayout,QMessageBox)
import bootstrap


class Task(QThread):
    progress = Signal(str,int)
    failed = Signal(str)
    result = Signal(str)

    def __init__(self, parent, job):
        super().__init__(parent)
        self.job = job
        self.stop = threading.Event()

    def run(self):
        try:
            value = self.job(self.progress.emit,self.stop)
            self.result.emit(value or "")
        except Exception as error:
            parent = self.parent()
            panel = getattr(parent,"panel",parent)
            if getattr(panel,"journal",None):
                panel.journal.error("setup_or_network",error)
            self.failed.emit(type(error).__name__+" "+str(error)[:130])


class Wizard(QDialog):
    def __init__(self,panel):
        super().__init__(panel)
        from PySide6.QtWidgets import QComboBox,QGridLayout
        from model_manager import CATALOG,MODELS
        self.panel = panel
        self.task = None
        self.ar = panel.ar
        self.tr2 = panel.pick
        self.setWindowTitle(self.tr2("AI Model Manager","إدارة نماذج الذكاء الاصطناعي"))
        layout = QVBoxLayout(self)
        gpu,total,free = bootstrap.adapter()
        self.best = MODELS[bootstrap.prefer_cpu(total,free)][0]
        self.combo = QComboBox()
        for name,size in CATALOG.items():
            self.combo.addItem(f"{name} · {size}",name)
        self.combo.setCurrentIndex(self.combo.findData(panel.selected_model()))
        self.info = QLabel()
        self.info.setWordWrap(True)
        self.status = QLabel()
        self.status.setTextFormat(Qt.PlainText)
        self.status.setWordWrap(True)
        self.bar = QProgressBar()
        self.rate = QLabel()
        layout.addWidget(QLabel(self.tr2("Recommended · ","الموصى به · ")+self.best))
        layout.addWidget(QLabel(gpu+(f" · VRAM {free}/{total} MiB "+self.tr2("free","متاحة") if total else "")))
        for w in (self.combo,self.info,self.status,self.bar,self.rate):
            layout.addWidget(w)
        self.setMinimumWidth(470)
        grid = QGridLayout()
        layout.addLayout(grid)
        self.buttons = {}
        for i,(action,en,ar) in enumerate([
                ("best","Download recommended model","تنزيل النموذج الموصى به"),
                ("download","Download model","تنزيل النموذج"),
                ("activate","Activate model","تفعيل النموذج"),
                ("test","Test model","اختبار النموذج"),
                ("pause","Pause download","إيقاف التنزيل مؤقتًا"),
                ("resume","Resume download","استكمال التنزيل"),
                ("retry","Retry download","إعادة محاولة التنزيل"),
                ("repair","Repair model","إصلاح النموذج"),
                ("remove","Remove model","حذف النموذج"),
                ("close","Close","إغلاق")]):
            b = QPushButton(self.tr2(en,ar))
            b.clicked.connect(lambda checked=False,a=action:self.start(a))
            self.buttons[action] = b
            grid.addWidget(b,i//2,i%2)
        self.buttons["pause"].setEnabled(False)
        self.combo.currentIndexChanged.connect(self.refresh)
        self.refresh()

    def refresh(self):
        from model_manager import CATALOG,DIRECT,MODELS
        name = self.combo.currentData()
        size = CATALOG[name]
        try:
            present = name in (bootstrap.tags() or set())
        except Exception:
            present = False
        active = name==self.panel.selected_model() and self.panel.model.isChecked() and present
        self.status.setText(self.tr2("Active","مفعّل") if active else
            self.tr2("Installed","مثبّت") if present else self.tr2("Not installed or engine offline","غير مثبّت أو المحرك غير متاح"))
        route = "CPU" if name==MODELS[True][0] else "GPU / CPU"
        self.info.setText(f"{route} · "+self.tr2(
            f"Download and estimated weight storage {size}. Allow extra disk and runtime memory for Ollama and context. Actual memory varies.",
            f"التنزيل ومساحة الأوزان التقديرية {size}. يلزم حيز إضافي للمحرك والسياق. تختلف الذاكرة الفعلية.")+
            (self.tr2(" Experimental. Single line only, no previous turns."," تجريبي. يترجم الجملة دون الحوار السابق.") if name==DIRECT else ""))

    def start(self,action):
        if action=="close":
            return self.reject()
        if action=="pause":
            if self.task:
                self.task.stop.set()
                self.status.setText(self.tr2("Stopping after current step","بانتظار انتهاء الخطوة الحالية"))
            return
        if action=="best":
            self.combo.setCurrentIndex(self.combo.findData(self.best))
            action="download"
        if action in ("retry","resume"):
            action="download"
        self.name = self.combo.currentData()
        if action in ("download","repair","remove"):
            ask = self.tr2("Remove shared local weights?","حذف أوزان النموذج المشتركة محليًا؟") if action=="remove" else self.tr2(
                "Allow downloading the selected model and opening the official Ollama installer if needed? Old models will be kept.",
                "هل توافق على تنزيل النموذج وفتح مثبّت Ollama الرسمي عند الحاجة؟ ستبقى النماذج السابقة.")
            if QMessageBox.question(self,"WAS",self.combo.currentText()+"\n"+ask)!=QMessageBox.Yes:
                return
        self.action = action
        self.combo.setEnabled(False)
        for key,b in self.buttons.items():
            b.setEnabled(key=="pause" and action in ("download","repair"))
        self.rate.clear()
        self.update_status("preparing",-1)
        self.task = Task(self,lambda report,stop: bootstrap.remove_model(self.name)
            if action=="remove" else bootstrap.prepare(self.panel.folder,self.name,report,stop,action))
        self.task.progress.connect(self.update_status)
        self.task.result.connect(self.success)
        self.task.failed.connect(self.failure)
        self.task.finished.connect(self.done_task)
        self.task.start()

    def update_status(self,phase,value):
        if phase=="speed":
            self.rate.setText(f"{value/1024:.2f} MiB/s")
            return
        labels = {"preparing":("Preparing model","تجهيز النموذج"),
                  "download":("Downloading Ollama","تنزيل Ollama"),
                  "install":("Finish Ollama installation","أكمل تثبيت Ollama"),
                  "layer":("Downloading model · current layer","تنزيل النموذج · الجزء الحالي"),
                  "testing":("Testing model","اختبار النموذج"),
                  "tested":("Test completed","اكتمل الاختبار")}
        self.bar.setRange(0,100 if value>=0 else 0)
        self.bar.setValue(max(0,value))
        self.status.setText(self.tr2(*labels[phase]))

    def failure(self,message):
        self.bar.setRange(0,100)
        self.status.setText(self.tr2("Paused or failed · ","توقف أو فشل · ")+message[:120])

    def success(self,value):
        from model_manager import MODELS,DIRECT
        self.bar.setRange(0,100)
        if self.action=="remove":
            if self.panel.selected_model()==self.name:
                self.panel.model.setChecked(False)
                self.panel.save()
            self.refresh()
        elif self.action=="test":
            self.status.setText(self.tr2("Sample · ","عينة · ")+value)
        elif not self.task.stop.is_set():
            self.panel.cpu.setChecked(self.name==MODELS[True][0])
            self.panel.direct = self.name==DIRECT
            self.panel.model.setChecked(True)
            self.panel.save()
            self.panel.labels()
            self.activated = True

    def done_task(self):
        if getattr(self,"activated",False):
            self.accept()
            return
        self.combo.setEnabled(True)
        for key,b in self.buttons.items():
            b.setEnabled(key!="pause")

    def reject(self):
        if self.task and self.task.isRunning():
            self.task.stop.set()
            return
        super().reject()


def check_updates(panel):
    panel.update_button.setEnabled(False)
    panel.updater = Task(panel,lambda report,stop: bootstrap.updates())
    def result(tag):
        if tag:
            if QMessageBox.question(panel,"WAS",tag+" · "+panel.pick(
                    "Open download page?","فتح صفحة التنزيل؟")) == QMessageBox.Yes:
                webbrowser.open("https://github.com/"+bootstrap.REPO+"/releases/tag/"+tag)
        else:
            panel.status.setText(panel.pick("Up to date","لديك أحدث إصدار"))
    panel.updater.result.connect(result)
    panel.updater.failed.connect(lambda error: panel.status.setText(
        panel.pick("Update check unavailable","تعذّر التحقق من التحديثات")))
    panel.updater.finished.connect(lambda: panel.update_button.setEnabled(True))
    panel.updater.start()
